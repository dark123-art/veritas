"""Tests a suspected cause before it is named. Everything here is code; no model takes part.

Input is the evidence every run collects: what changed (audit, commits, settings) and how the failing component compares
with its own past and with related jobs (``probes.related``). From that:
  * onset: the first run or measurement that shows the problem, which is often earlier than the alert;
  * candidates: every recorded change, and everything upstream that measures unusually, up to the end of the first bad run;
  * for each candidate, the tests below. One failed test rules it out.

    timing           it came before the onset, and right before it: no healthy run in between
    reach            something recorded connects it to the failing component
    version_in_use   a commit was part of what the failing run used
    related_jobs     jobs with the same change or input show the same problem, and jobs without it do not
    seen_before      the same deviation did not already happen before the change
    path             a measurement of the changed component itself moved between the change and the onset

A candidate that no test rules out is not proven by that. ``supported`` needs one of the tests that could have failed.
"""
from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from ..models import (Candidate, Claim, ClaimType, Evidence, EvidenceKind, Observability, Onset, SuspectReport,
                      SuspectTest, SuspectVerdict)
from ..tools.adapters._base import canonical, iso, parse_ts
from ..validator import SKEW, cited_lines, closure_of
from .benign import runs_of
from .common import untrusted
from .link import _Record, _names, _strings, _tied

PROBE = "related_components"
MAX_CANDIDATES = 14
MAX_WHAT = 260
SAMPLED = timedelta(minutes=30)  # a measurement is taken some time after what it measures
MIN_RECURRENCES = 2  # earlier identical deviations that show a change is not needed for them
_REF = re.compile(r"(?<![0-9A-Za-z])[0-9a-f]{7,40}(?![0-9A-Za-z])")
_VERSIONED = re.compile(r"image|version|revision|release|build|tag|digest|package|artifact|commit|sha", re.I)
_NOT_RUN = re.compile(r"(?:^|/)(?:docs?|tests?|dashboards?|examples?)/|\.(?:md|rst)$", re.I)
_OUTPUT = re.compile(r"row|record|count|age|fresh|stale|null|duplicate|partition|file", re.I)  # says something about the data
_SEVERITY = {"step": 0, "repeats_previous": 1, "gradual": 2}


# ----------------------------------------------------------------------------- reading the evidence
@dataclass
class _Facts:
    entity: str
    alert_at: datetime
    job: str
    roles: dict[str, dict] = field(default_factory=dict)
    measures: dict[str, list[dict]] = field(default_factory=dict)  # component -> records, each with "_ev"
    settings: dict[str, dict] = field(default_factory=dict)
    changes: list[dict] = field(default_factory=list)
    commits: list[dict] = field(default_factory=list)  # all of them, also old ones
    records: list[_Record] = field(default_factory=list)
    unreadable: list[str] = field(default_factory=list)
    window_start: datetime | None = None

    @property
    def peers(self) -> list[str]:
        return [n for n, r in self.roles.items() if r.get("role") == "related job"]

    def outputs(self, job: str) -> list[str]:
        return [n for n, r in self.roles.items() if r.get("role") == "output" and r.get("of") == job]

    def upstream(self) -> list[str]:
        return [n for n, r in self.roles.items() if r.get("role") == "upstream"]

    def of(self, job: str) -> list[dict]:
        """Everything measured about a job and what it writes."""
        return [m for n in [job, *self.outputs(job)] for m in self.measures.get(n, [])]


def _json_lines(ev: Evidence) -> list[tuple[str, dict]]:
    out = []
    for line in ev.content.split("\n"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if isinstance(d, dict):
            out.append((line, d))
    return out


def _read(entity: str, onset: datetime, evidence: list[Evidence]) -> _Facts:
    f = _Facts(entity, onset, entity)
    seen: set[str] = set()
    # closed to us: no part of the source could be read. One missing snapshot does not close a source
    states: dict[str, set[Observability]] = {}
    for ev in evidence:
        states.setdefault(ev.tool.split(".")[0], set()).add(ev.observability)
    f.unreadable = [s for s, seen_ in states.items() if seen_ == {Observability.NOT_OBSERVABLE}]
    for ev in evidence:
        if ev.observability is not Observability.FOUND:
            continue
        ours = ev.probe.startswith(PROBE + "@")
        if ours and ev.request.get("entity") != entity:  # the planner compared another component
            continue
        for line, d in _json_lines(ev):
            if ours:
                if "role" in d and "component" in d:
                    f.roles.setdefault(d["component"], d)
                    if d["role"] == "failing job":
                        f.job = d["component"]
                elif "measure" in d:
                    known = f.measures.setdefault(d["component"], [])
                    if not any((m["measure"], m.get("upstream")) == (d["measure"], d.get("upstream")) for m in known):
                        known.append({**d, "_ev": ev.id})
                elif ev.kind is EvidenceKind.CONFIG and "name" in d:
                    f.settings.setdefault(d["name"], {**d, "_ev": ev.id})
                continue
            f.records.append(_Record(ev, line))
            if line in seen:
                continue
            if ev.tool == "git.log" and d.get("sha") and d.get("ts"):
                seen.add(line)
                f.commits.append({**d, "_ev": ev.id, "_line": line})
            elif ev.tool == "config.changes" and d.get("diff"):
                seen.add(line)
                f.changes.append({**d, "_src": "config", "_ev": ev.id, "_line": line})
            elif ev.tool == "audit.query" and d.get("ts"):
                seen.add(line)
                f.changes.append({**d, "_src": "audit", "_ev": ev.id, "_line": line})
        if ev.tool in ("git.log", "config.changes", "audit.query") and ev.window_start:
            f.window_start = min(f.window_start or ev.window_start, ev.window_start)
    return f


def _at(m: dict, key: str) -> datetime | None:
    try:
        return parse_ts(m[key]) if m.get(key) else None
    except (ValueError, TypeError):
        return None


def _day(t: datetime) -> str:
    return iso(t)


def _label(m: dict) -> str:
    """One unusual measurement in words."""
    name = f"{m['measure']} of {m['component']}"
    if m["measure"] == "status":
        return f"{m['component']} ended with {m.get('newest')}"
    if m.get("direction") == "missing":
        what = "run" if m["measure"] == "next_run" else f"reading of {m['measure'].removeprefix('next_')}"
        return f"{m['component']} has had no {what} since {m['last_usual_ts']}; the next one was due at {m['first_unusual_ts']}"
    if m["measure"].endswith("_before_the_failure"):
        return (f"{m['measure'].removesuffix('_before_the_failure')} of {m['component']} had moved gradually up to its last good run: "
                f"{m['newest']}, before that usually {m.get('usual')}")
    if m.get("upstream"):
        return f"{m['component']} started before the latest run of {m['upstream']} had finished"
    if m["pattern"] == "repeats_previous":
        return f"{name} is exactly the value of the run before ({m['newest']})"
    how = "has moved gradually" if m["pattern"] == "gradual" else "is unusual"
    return f"{name} {how}: {m['newest']}, usually {m.get('usual')}"


def _unusual(ms: Iterable[dict]) -> list[dict]:
    return [m for m in ms if m.get("state") == "unusual" and m.get("first_unusual_ts")]


# ----------------------------------------------------------------------------- onset
def _symptoms(f: _Facts) -> list[dict]:
    """What is wrong with the failing component: a failed status first, then jumps, then slow drift."""
    own = [m for m in _unusual(f.of(f.job)) if not m.get("upstream") and not m["measure"].endswith("_before_the_failure")]
    if f.entity != f.job:
        own += [m for m in _unusual(f.measures.get(f.entity, [])) if m not in own]
    failed = [m for m in own if m["measure"] == "status"]
    sharp = [m for m in own if m["pattern"] != "gradual"]
    return failed or sharp or own


def _onset(f: _Facts) -> tuple[Onset, list[dict]]:
    signs = _symptoms(f)
    if not signs:
        return Onset(known=False), []
    first = min(_at(m, "first_unusual_ts") for m in signs)
    ends = []
    for m in signs:
        start = _at(m, "first_unusual_ts")
        run = next((r for r in runs_of(m["component"], [r.ev for r in f.records]) if parse_ts(r["start_ts"]) == start), None)
        took = run.get("duration_s") if run else None
        ends.append(start + timedelta(seconds=took) if isinstance(took, (int, float)) else
                    _at(m, "newest_end_ts") if m.get("newest_ts") == m.get("first_unusual_ts") and m.get("newest_end_ts") else start)
    good = [t for m in signs if (t := _at(m, "last_usual_ts")) and t <= first]
    before = [{parse_ts(t) for t in m.get("seen_before", [])} for m in signs if m["measure"] != "status"]
    return Onset(known=True, first_bad=first, first_bad_end=max(ends), last_good=max(good) if good else None,
                 signs=[_label(m) for m in signs][:6],
                 output_signs=[_label(m) for m in signs if _OUTPUT.search(m["measure"]) and m["pattern"] != "gradual"][:4],
                 seen_before=sorted(max(before, key=len)) if before else [],
                 before_alert_h=round((f.alert_at - first).total_seconds() / 3600, 1),
                 evidence_ids=sorted({m["_ev"] for m in signs})), signs


# ----------------------------------------------------------------------------- related jobs
def _job_state(f: _Facts, job: str, signs: list[dict], onset: Onset) -> str:
    """affected | healthy | unknown: does this job show one of the same signs, in a run since the last good one?"""
    ms = f.of(job)
    newest = max((t for m in ms if (t := _at(m, "newest_ts"))), default=None)
    if not ms or newest is None or (onset.last_good and newest <= onset.last_good):
        return "unknown"
    compared = False
    for s in signs:
        for m in ms:
            if m["measure"] == "status" and m["state"] == "unusual":
                return "affected"  # a job that fails outright has no output that could look normal
            if m["measure"] != s["measure"] or m.get("upstream"):
                continue
            compared = compared or m["state"] != "unknown"
            if m["state"] == "unusual" and m.get("direction") == s.get("direction") and m["pattern"] == s["pattern"]:
                return "affected"
    return "healthy" if compared else "unknown"


def _compare(exposed: list[str], others: list[str], states: dict[str, str], what: str, evidence_ids: list[str]) -> SuspectTest:
    """Exposed: related jobs that have the change or use the input. Others: related jobs that do not."""
    def pick(names: list[str], state: str) -> list[str]:
        return [n for n in names if states[n] == state]
    sick, well = pick(exposed, "affected"), pick(exposed, "healthy")
    sick_without, well_without = pick(others, "affected"), pick(others, "healthy")
    parts = [f"{', '.join(names)} {text}" for names, text in (
        (sick, f"also {what} and shows the same problem"), (well, f"also {what} and stayed healthy"),
        (sick_without, "does not, and shows the same problem"), (well_without, "does not, and stayed healthy")) if names]
    if not parts:
        return SuspectTest(test="related_jobs", result="not_testable",
                           detail="no related job with runs since the onset is recorded, so there is nothing to compare with")
    if sick_without and not sick:
        result = "fail"
    elif sick and not sick_without:
        result = "pass"
    else:
        result = "unclear"
    return SuspectTest(test="related_jobs", result=result, detail="; ".join(parts), evidence_ids=evidence_ids)


# ----------------------------------------------------------------------------- changes
@dataclass
class _Change:
    at: datetime
    component: str
    what: str
    lines: list[dict]  # the raw records, with "_ev" and "_line"
    commit: dict | None = None
    diff: list[dict] = field(default_factory=list)


def _component(name: str) -> str:
    """``datasets/x`` and ``projects/p`` name x and p."""
    return name.rsplit("/", 1)[-1] if re.match(r"(?:projects|datasets|tables|jobs|pools|buckets|topics|instances)/", name) else name


def _describe_diff(diff: list[dict]) -> str:
    return "; ".join(f"{d.get('path')} {json.dumps(d.get('before'), ensure_ascii=False)} -> {json.dumps(d.get('after'), ensure_ascii=False)}"
                     for d in diff)


def _changes(f: _Facts) -> list[_Change]:
    out: list[_Change] = []
    for c in (c for c in f.changes if c["_src"] == "config"):
        name = str(c.get("name"))
        out.append(_Change(parse_ts(c["ts"]), name, f"{c.get('kind') or 'config'} of {name}: {_describe_diff(c['diff'])}", [c], diff=c["diff"]))
    for a in (c for c in f.changes if c["_src"] == "audit"):
        name, at = _component(str(a.get("resource") or "")), parse_ts(a["ts"])
        same = next((c for c in out if c.component == name and abs(c.at - at) <= SKEW * 5), None)
        if same:  # the audit record and the new settings are the same event
            same.lines.append(a)
            continue
        delta = f": {canonical(a['delta'])}" if a.get("delta") else ""
        out.append(_Change(at, name, f"{a.get('method') or 'audit event'} on {name or 'an unnamed resource'}{delta}", [a]))
    for g in f.commits:
        paths = [str(x.get("path")) for x in g.get("files") or [] if isinstance(x, dict)]
        names = [n for n in f.roles if any(_names(n, re.sub(r"\.\w+$", "", p)) or n in p for p in paths)]
        out.append(_Change(parse_ts(g["ts"]), names[0] if names else ", ".join(paths)[:120] or "unknown files",
                           f"commit {str(g['sha'])[:12]} to {', '.join(paths)[:160] or 'unknown files'}", [g], commit=g))
    return sorted(out, key=lambda c: c.at)


def _versions(f: _Facts, job: str) -> list[str]:
    """Commits that the settings and the newest run of a job say it uses."""
    texts = [canonical(f.settings[job].get("data"))] if job in f.settings else []
    texts += [canonical(m["newest_run"]) for m in f.measures.get(job, []) if m.get("newest_run")]
    return [x for t in texts for x in _REF.findall(t)]


def _uses(f: _Facts, job: str, commit: dict) -> bool | None:
    """Does the job run a version that includes this commit? None if nothing recorded says."""
    known = [c for v in _versions(f, job) for c in f.commits if str(c["sha"]).startswith(v) or v.startswith(str(c["sha"]))]
    if not known:
        return None
    return max(parse_ts(c["ts"]) for c in known) >= parse_ts(commit["ts"])


def _carrier(c: _Change, changes: list[_Change], f: _Facts) -> _Change | None:
    """The first new version of the failing job after a commit: only that can have brought the commit into use."""
    if c.commit is None:
        return None
    return next((x for x in changes if x.commit is None and x.component == f.job and x.at >= c.at
                 and any(_VERSIONED.search(str(d.get("path"))) for d in x.diff)), None)


def _setting(f: _Facts, name: str, path: str) -> object:
    node: object = (f.settings.get(name) or {}).get("data")
    for p in path.split("."):
        if not isinstance(node, dict) or p not in node:
            return None
        node = node[p]
    return node


def _exposed(f: _Facts, c: _Change, changes: list[_Change]) -> tuple[list[str], list[str], str] | None:
    """Related jobs with and without this change. None if the records do not tell."""
    peers = f.peers
    if c.commit is not None:
        if c.component in f.roles:  # the file belongs to one component
            return [], peers, "has this change"
        uses = {p: _uses(f, p, c.commit) for p in peers}
        if any(v is not None for v in uses.values()):
            return [p for p in peers if uses[p]], [p for p in peers if uses[p] is False], "runs this version"
        by = _carrier(c, changes, f)
        return _exposed(f, by, changes) if by else None
    if c.component == f.job:
        new = {(d.get("path"), canonical(d.get("after"))) for d in c.diff}
        got = [p for p in peers if any(x.component == p and any((d.get("path"), canonical(d.get("after"))) in new for d in x.diff)
                                       for x in changes)
               or any(d.get("after") is not None and canonical(_setting(f, p, str(d.get("path")))) == canonical(d["after"]) for d in c.diff)]
        return got, [p for p in peers if p not in got], "has this change"
    uses_it = [p for p in peers if _covers(c.component, [*f.roles[p].get("shares", []), *f.roles[p].get("upstream", []), *f.outputs(p)])]
    return uses_it, [p for p in peers if p not in uses_it], f"uses {c.component}"


def _covers(changed: str, names: Iterable[str]) -> bool:
    """The changed component is one of these, or a group (such as a dataset) that holds one."""
    return bool(changed) and any(n == changed or n.startswith(changed + ".") for n in names)


# ----------------------------------------------------------------------------- the tests
def _timing(f: _Facts, at: datetime, onset: Onset, change: bool) -> SuspectTest:
    if not onset.known:
        return SuspectTest(test="timing", result="not_testable",
                           detail=f"nothing recorded about {f.job} looks unusual, so the start of the problem is not known")
    if at > onset.first_bad_end + (SKEW if change else SAMPLED):
        return SuspectTest(test="timing", result="fail", evidence_ids=onset.evidence_ids,
                           detail=f"it is dated {_day(at)}, after the problem had begun at {_day(onset.first_bad)}")
    runs = [parse_ts(r["start_ts"]) for r in runs_of(f.job, [r.ev for r in f.records])]
    healthy = [t for t in runs if at < t < onset.first_bad] or \
        ([onset.last_good] if onset.last_good and at < onset.last_good else [])
    if healthy and change:
        return SuspectTest(test="timing", result="unclear", evidence_ids=onset.evidence_ids,
                           detail=f"at least {len(healthy)} healthy run(s) of {f.job} came after it and before the problem began at "
                                  f"{_day(onset.first_bad)}, so it did not act at once")
    return SuspectTest(test="timing", result="pass", evidence_ids=onset.evidence_ids,
                       detail=f"it came before the first bad run or measurement ({_day(onset.first_bad)})"
                              + (f" and after the last good one ({_day(onset.last_good)})" if onset.last_good and at >= onset.last_good else ""))


def _reach(f: _Facts, c: _Change, by: _Change | None) -> SuspectTest:
    def out(result: str, detail: str) -> SuspectTest:
        return SuspectTest(test="reach", result=result, detail=detail)
    if c.commit is not None and c.component not in f.roles:
        paths = [str(x.get("path")) for x in c.commit.get("files") or [] if isinstance(x, dict)]
        if paths and all(_NOT_RUN.search(p) for p in paths):
            return out("fail", "it only touches documents, tests or dashboards, which no run uses")
        if by or _uses(f, f.job, c.commit):
            return out("pass", f"{f.job} got a new version after it")
        return out("unclear", f"no record shows that {f.job} uses these files")
    connected = [f.job, f.entity, *f.upstream(), *f.outputs(f.job)]
    if _covers(c.component, connected):
        return out("pass", f"{c.component} is {f.job} itself, or something it depends on or writes")
    if c.component and f.job in f.settings and _names(c.component, canonical(f.settings[f.job])):
        return out("pass", f"the settings of {f.job} name {c.component}")
    return out("unclear", f"no record connects {c.component or 'it'} to {f.job}")


def _version_test(f: _Facts, c: _Change) -> SuspectTest | None:
    if c.commit is None:
        return None
    uses = _uses(f, f.job, c.commit)
    if uses is None:
        return SuspectTest(test="version_in_use", result="not_testable",
                           detail=f"no record says which version {f.job} ran")
    shown = ", ".join(dict.fromkeys(_versions(f, f.job)))
    return SuspectTest(test="version_in_use", result="pass" if uses else "fail",
                       detail=f"{f.job} ran version {shown}, which " + ("includes this commit" if uses else "is older than this commit: it was not in use"))


def _recurrence(at: datetime, onset: Onset) -> SuspectTest | None:
    before = [t for t in onset.seen_before if t < at]
    if not before:
        return None
    return SuspectTest(test="seen_before", result="fail" if len(before) >= MIN_RECURRENCES else "unclear",
                       detail=f"the same deviation already happened before it, on {', '.join(_day(t) for t in before[-4:])}, and went away",
                       evidence_ids=onset.evidence_ids)


def _path(f: _Facts, c: _Change, onset: Onset) -> SuspectTest | None:
    """Did a measurement of the changed component, or of what lies between it and the job, move after the change?"""
    if c.component not in f.upstream() or not onset.known:
        return None
    ms = f.measures.get(c.component, [])
    moved = [m for m in _unusual(ms) if c.at - SKEW <= _at(m, "first_unusual_ts") <= onset.first_bad_end + timedelta(hours=1)
             and (_at(m, "last_usual_ts") or c.at) <= c.at + SKEW]
    if moved:
        return SuspectTest(test="path", result="pass", detail="after it, " + "; ".join(_label(m) for m in moved[:3]),
                           evidence_ids=sorted({m["_ev"] for m in moved}))
    if ms:
        return SuspectTest(test="path", result="unclear", detail=f"no measurement of {c.component} moved after it")
    return None


def _outcome(tests: list[SuspectTest], named: bool, clean_split: bool) -> str:
    by = {t.test: t.result for t in tests}
    if "fail" in by.values():
        return "ruled_out"
    if by.get("timing") == "not_testable" or by.get("reach") != "pass":
        return "open"
    if by.get("path") == "pass":
        return "supported"
    if by.get("timing") != "pass":  # healthy runs came after it: only a clean split between related jobs speaks for it
        return "supported" if clean_split else "open"
    return "supported" if named or by.get("related_jobs") == "pass" else "open"


def _test_change(f: _Facts, c: _Change, changes: list[_Change], onset: Onset, states: dict[str, str]) -> tuple[list[SuspectTest], str]:
    by = _carrier(c, changes, f)
    tests = [_timing(f, c.at, onset, True), _reach(f, c, by)]
    tests += [t for t in (_version_test(f, c), _recurrence(c.at, onset), _path(f, c, onset)) if t]
    seen = _exposed(f, c, changes)
    evs = sorted({m["_ev"] for p in f.peers for m in f.measures.get(p, [])[:1]})
    connected = tests[1].result == "pass"
    if not f.peers or (seen and connected):
        tests.append(_compare(*(seen or ([], [], ""))[:2], states, (seen or ("", "", "has this change"))[2], evs))
    else:
        tests.append(SuspectTest(test="related_jobs", result="not_testable",
                                 detail="the records do not tell which related jobs have this change"))
    named = connected and any(_tied(_Record(r.ev, l["_line"]), f.records, f.job) for l in c.lines for r in f.records
                              if r.ev.id == l["_ev"] and r.text == l["_line"])
    if c.commit is not None and c.component not in f.roles:  # shared code: only its use by the job can connect it
        named = by is not None or bool(_uses(f, f.job, c.commit))
    if named and tests[1].result == "pass":
        tests[1] = SuspectTest(test="reach", result="pass", detail=tests[1].detail + "; a record about the failure names what changed, or the change is to the job itself")
    with_it, without = (seen or ([], [], ""))[:2]
    clean = any(states[p] == "affected" for p in with_it) and any(states[p] == "healthy" for p in without) \
        and not any(states[p] == "healthy" for p in with_it)
    return tests, _outcome(tests, named, clean)


def _anomalies(f: _Facts, onset: Onset, states: dict[str, str]) -> list[Candidate]:
    """Upstream components that measure unusually, and drift of the job itself that ends in the problem."""
    out = []
    groups: list[tuple[str, list[dict]]] = [(n, _unusual(f.measures.get(n, []))) for n in f.upstream()]
    own = _unusual(f.measures.get(f.job, []))
    groups += [(m["upstream"], [m]) for m in own if m.get("upstream")]
    # slow growth of the job itself that ended in something sharper: a limit may have been reached
    if any(m["pattern"] != "gradual" for m in _symptoms(f)):
        groups.append((f.job, [m for m in own if m["pattern"] == "gradual"]))
    merged: dict[str, list[dict]] = {}
    tipped: dict[str, dict] = {}  # component -> a measurement of it that turned at the onset, not before
    for name, ms in groups:
        if ms:
            merged.setdefault(name, []).extend(ms)
    for name, ms in merged.items():
        ms = sorted(ms, key=lambda m: _SEVERITY.get(m["pattern"], 3))
        if sharp := next((m for m in ms if m["pattern"] != "gradual" and onset.last_good
                          and onset.last_good < _at(m, "first_unusual_ts") <= onset.first_bad_end), None):
            tipped[name] = sharp
        at = min(_at(m, "first_unusual_ts") for m in ms)
        tests = [_timing(f, at, onset, False)]
        using = [p for p in f.peers if name in f.roles[p].get("upstream", []) or name in f.roles[p].get("shares", [])]
        evs = sorted({m["_ev"] for m in ms})
        t = _compare(using, [p for p in f.peers if p not in using], states, f"uses {name}", evs)
        tests += [SuspectTest(test="reach", result="pass", detail=f"{f.job} depends on {name}" if name != f.job else f"it is about {name} itself"), t]
        if len(onset.seen_before) >= MIN_RECURRENCES:
            tests.append(SuspectTest(test="seen_before", result="unclear", evidence_ids=onset.evidence_ids,
                                     detail=f"the same deviation of {f.job} also happened on {', '.join(map(_day, onset.seen_before[-4:]))} and went "
                                            "away by itself: it may be a regular, expected event"))
        ruled = any(x.result == "fail" for x in tests)
        out.append(Candidate(id="S-0", kind="anomaly", component=name, at=at, evidence_ids=evs, tests=tests,
                             what="; ".join(_label(m) + f" (since {m['first_unusual_ts']})" for m in ms[:4]),
                             outcome="ruled_out" if ruled else "supported" if tests[0].result == "pass"
                             and not any(x.test == "seen_before" for x in tests) else "open"))
    # Slow growth that was there while everything still worked does not say why it broke on that day. If a measurement shows
    # what turned at the onset, the cause has to include it; without one, reaching a limit stays a fair explanation.
    for i, c in enumerate(out):
        turn = next((m for n, m in tipped.items() if n != c.component), None)
        if c.outcome == "supported" and turn and c.at < onset.last_good and all(m["pattern"] == "gradual" for m in merged[c.component]):
            why = SuspectTest(test="turning_point", result="unclear", evidence_ids=[turn["_ev"]],
                              detail=f"it was already going on while {f.job} was still fine ({_day(onset.last_good)}), so alone it does not "
                                     f"explain why the problem began then. What turned at the onset: {_label(turn)}")
            out[i] = c.model_copy(update={"outcome": "open", "tests": [*c.tests, why]})
    return out


_DATE = re.compile(r"(?<![\d-])(\d{4}-\d{2}-\d{2})(?:[T ](\d{2}:\d{2}(?::\d{2})?)(Z|[+-]\d{2}:?\d{2})?)?(?!\d)")


def _strings_at(node: object, path: str = "") -> list[tuple[str, str]]:
    if isinstance(node, dict):
        return [x for k, v in node.items() for x in _strings_at(v, f"{path}.{k}" if path else str(k))]
    if isinstance(node, list):
        return [x for v in node for x in _strings_at(v, path)]
    return [(path, node)] if isinstance(node, str) else []


def _dates(f: _Facts, onset: Onset, states: dict[str, str]) -> list[Candidate]:
    """Days and times written in the settings of connected components that fell between the last good and the first bad run:
    an expiry, a closure, a planned switch. Nothing has to change on that day for them to act."""
    if not onset.known or not onset.last_good:
        return []
    out = []
    connected = [f.job, *f.upstream(), *(n for n, r in f.roles.items() if r.get("role") == "related component")]
    for name in connected:
        rec = f.settings.get(name)
        for path, text in _strings_at((rec or {}).get("data")):
            m = _DATE.search(text)
            if not m:
                continue
            try:
                at = parse_ts(f"{m[1]}T{m[2] or '00:00'}{m[3] or ''}")
            except ValueError:
                continue
            until = at if m[2] else at + timedelta(days=1)  # a day without a time acts all day long
            if at > onset.first_bad_end or until < onset.last_good:
                continue
            tests = [SuspectTest(test="timing", result="pass", evidence_ids=onset.evidence_ids,
                                 detail=f"it falls between the last good run or measurement ({_day(onset.last_good)}) and the first bad one ({_day(onset.first_bad)})"),
                     SuspectTest(test="reach", result="pass" if name in f.roles else "unclear", detail=f"{name} is {f.job} itself or connected to it")]
            using = [p for p in f.peers if name in f.roles[p].get("upstream", []) or name in f.roles[p].get("shares", [])]
            tests.append(_compare(using, [p for p in f.peers if p not in using], states, f"uses {name}", rec_ids(rec)))
            ruled = any(t.result == "fail" for t in tests)
            out.append(Candidate(id="S-0", kind="date", component=name, at=at, evidence_ids=rec_ids(rec), tests=tests,
                                 what=f"the setting {path} of {name} names {m[0]}", outcome="ruled_out" if ruled else "supported"))
    return out


def rec_ids(rec: dict) -> list[str]:
    return [rec["_ev"]] if rec.get("_ev") else []


def examine(entity: str, onset_at: datetime, evidence: list[Evidence]) -> SuspectReport:
    f = _read(entity, onset_at, evidence)
    onset, signs = _onset(f)
    states = {p: _job_state(f, p, signs, onset) for p in f.peers}
    changes = _changes(f)
    cands = [*_anomalies(f, onset, states), *_dates(f, onset, states)]
    for c in changes:
        tests, outcome = _test_change(f, c, changes, onset, states)
        cands.append(Candidate(id="S-0", kind="change", what=c.what[:MAX_WHAT], component=c.component or "unknown", at=c.at,
                               evidence_ids=sorted({l["_ev"] for l in c.lines}), tests=tests, outcome=outcome))
    rank = {"supported": 0, "open": 1, "ruled_out": 2}

    def far(c: Candidate) -> tuple:
        unconnected = any(t.test == "reach" and t.result != "pass" for t in c.tests)
        return rank[c.outcome], unconnected, abs((c.at - (onset.first_bad or onset_at)).total_seconds())
    cands.sort(key=far)
    kept = [c.model_copy(update={"id": f"S-{n}"}) for n, c in enumerate(cands[:MAX_CANDIDATES], 1)]
    return SuspectReport(onset=onset, searched_from=f.window_start, candidates=kept, left_out=len(cands) - len(kept),
                         related_jobs=[f"{p}: {states[p]}" for p in f.peers], note=_note(f, kept, onset))


def _note(f: _Facts, cands: list[Candidate], onset: Onset) -> str | None:
    parts = []
    since = f" since {_day(f.window_start)}" if f.window_start else ""
    closed = [s for s in ("audit", "git", "config", "runs", "metrics", "lineage") if s in f.unreadable]
    if len(cands) < 2:
        found = "No recorded change or upstream anomaly" if not cands else "Only one recorded change or upstream anomaly"
        parts.append(f"{found} was found{since}, so there is no second candidate of this kind to test"
                     + ("" if closed else "; the audit log, commits, settings, runs and metrics could all be read"))
    if closed:
        parts.append(f"these sources could not be read: {', '.join(closed)}")
    if not onset.known:
        parts.append(f"no measurement of {f.job} is unusual, so the start of the problem could not be measured")
    return ". ".join(parts) or None


def section(r: SuspectReport | None) -> str:
    """The report for a prompt. It quotes names and settings from the sources, so it goes in as data."""
    return untrusted(for_prompt(r), "suspect_tests") if r else "(not available)"


def objection(r: SuspectReport, v: SuspectVerdict) -> dict:
    """What to tell the diagnoser about a cause that did not pass."""
    standing = [c for c in r.candidates if c.outcome == "supported" and c.id not in v.candidate_ids]
    return {"verdict": "the root cause did not pass the tests that code ran on the recorded data" if v.result == "failed" else
            "the root cause could not be tested against the recorded data", "reasons": v.reasons,
            "candidates_that_passed": [{"id": c.id, "what": c.what, "evidence": c.evidence_ids} for c in standing],
            "what_to_do": "Name a cause that agrees with these results and cite its records, or give no root cause."}


def for_prompt(r: SuspectReport) -> dict:
    """The report without what a model does not need."""
    return {"onset": r.onset.model_dump(mode="json", exclude_defaults=True), "related_jobs": r.related_jobs, "note": r.note,
            "candidates": [{"id": c.id, "what": c.what, "at": iso(c.at), "evidence": c.evidence_ids, "outcome": c.outcome,
                            "tests": {t.test: f"{t.result}: {t.detail}" for t in c.tests}} for c in r.candidates],
            **({"candidates_left_out": r.left_out} if r.left_out else {})}


# ----------------------------------------------------------------------------- the cause a diagnosis names
def _matches(c: Candidate, d: dict) -> bool:
    """Is this cited record the change, or a measurement of the anomaly, that the candidate stands for?"""
    if c.kind == "date":
        return d.get("name") == c.component and isinstance(d.get("data"), dict)
    if c.kind == "change":
        if d.get("sha"):
            return c.what.startswith(f"commit {str(d['sha'])[:12]}")
        name = _component(str(d.get("name") or d.get("resource") or d.get("_asked") or ""))
        if name != c.component or c.what.startswith("commit "):
            return False
        if d.get("ts"):
            return abs(parse_ts(d["ts"]) - c.at) <= SKEW * 5
        path = str(d.get("_line", "")).split(": ")[0].strip()  # one changed field in a text line, "path: before -> after"
        return bool(path) and " -> " in d["_line"] and path in c.what
    for k in ("component", "entity", "pipeline", "upstream", "resource", "resources", "_asked"):
        v = d.get(k)
        if any(isinstance(n, str) and _component(n) == c.component for n in (v if isinstance(v, list) else [v])):
            return True
    return False


def judge(report: SuspectReport, root: str, claims: list[Claim], evidence: dict[str, Evidence], entity: str,
          linked: bool) -> SuspectVerdict:
    """How the cause that a diagnosis names did in the tests. ``linked``: a cited record ties the cause to the failure."""
    by_id = {c.id: c for c in claims}
    ids = closure_of(root, claims)
    links = [by_id[i] for i in ids if i in by_id and by_id[i].type is ClaimType.CAUSAL_LINK]
    causes = {l.depends_on[0] for l in links if l.depends_on} - {l.depends_on[1] for l in links if len(l.depends_on) > 1}

    def records(claim_ids: Iterable[str]) -> list[dict]:
        out = []
        for i in claim_ids:
            for ref in by_id[i].refs if i in by_id else []:
                if ref.stance == "supports" and (ev := evidence.get(ref.evidence_id)) and ev.observability is Observability.FOUND:
                    asked = next(iter(_strings(ev.request, {"entity", "name"})), None)  # for records that do not name their component
                    for line in cited_lines(ref.quote, ev.content):
                        d = _Record(ev, line).data
                        named = any(d.get(k) for k in ("component", "entity", "pipeline", "resource", "resources", "name", "sha"))
                        out.append({**d, "_line": line, **({} if named or not asked else {"_asked": asked})})
        return out

    def found(claim_ids: Iterable[str], kind: str) -> list[Candidate]:
        ds = records(claim_ids)
        return [c for c in report.candidates if c.kind == kind and any(_matches(c, d) for d in ds)]

    # the change that the cause itself cites; then one its origin cites; only then a measurement
    hit = next((h for ids_ in ({root}, causes) if (h := found(ids_, "change") or found(ids_, "date"))), None) or \
        found(causes, "anomaly") or found({root}, "anomaly")
    names = [c.id for c in hit]
    failed = [c for c in hit if c.outcome == "ruled_out"]
    if any(c.outcome == "supported" for c in hit):
        good = [c for c in hit if c.outcome == "supported"]
        return SuspectVerdict(result="passed", candidate_ids=[c.id for c in good],
                              connected=any(t.result == "pass" and t.test in ("related_jobs", "path") for c in good for t in c.tests),
                              reasons=[f"{t.test}: {t.detail}" for c in good for t in c.tests if t.result == "pass"])
    if failed:
        return SuspectVerdict(result="failed", candidate_ids=names,
                              reasons=[f"{c.what}: {t.detail}" for c in failed for t in c.tests if t.result == "fail"],
                              gaps=["The suspected cause failed a test against the recorded data: "
                                    + "; ".join(t.detail for c in failed for t in c.tests if t.result == "fail")[:400]
                                    + ". What really changed at the onset is still to be found"])
    if not hit and linked and report.onset.known:
        times = [t for d in records(causes or {root}) for k in ("start_ts", "first_seen", "ts") if (t := _at(d, k))]
        if times and min(times) <= report.onset.first_bad_end + SKEW * 5:
            return SuspectVerdict(result="passed", reasons=["it is not one of the listed changes, but a record about the "
                                                            "failure names it, and it is dated no later than the first bad run"])
    if hit:
        why = [f"{c.component}: {t.detail}" for c in hit for t in c.tests if t.result != "pass"]
    else:
        why = ["it matches none of the recorded changes or upstream anomalies, and no cited record ties it to the failure"]
    return SuspectVerdict(result="untested", candidate_ids=names, reasons=why,
                          gaps=["The suspected cause could not be tested: " + "; ".join(why)[:400]
                                + f". A run or measurement that differs only in this point, or a record about {entity} that "
                                  "names it, would settle it"])
