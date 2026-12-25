"""related_components: how the failing component compares with its own past and with the components around it.

Collected in every run: which jobs share something with the failing one, how all of them are set up now, and for every
number recorded about them whether, and since when, it is unusual. The later tests of a suspected cause
(``reasoning.suspects``) read these records.
"""
from __future__ import annotations

import dataclasses
import statistics
from datetime import datetime, timedelta
from typing import Any

from pydantic import Field

from ..models import EvidenceDraft, EvidenceKind, FailureClass, Observability
from ..reasoning.shape import GRADUAL, NORMAL, STEP, TOO_FEW, Shape, shape_of
from ..tools.adapters._base import Fetched, canonical, iso, parse_ts
from ..tools.readonly import ReadOnlyTools
from .base import ProbeParams, draft_from, merge_fetched, register

LOOKBACK = timedelta(days=30)
MAX_RUNS = 500
MAX_PEERS = 8
MAX_COMPONENTS = 30
RECENT = 6  # newest values shown for an unusual measurement
_RUN_META = {"pipeline", "run_id", "start_ts", "status", "error"}
AFTER_UPSTREAM = "seconds_after_upstream_finished"
SINCE_LAST = "hours_since_the_run_before"
MIN_GAPS = 5  # runs or readings needed to say how often they come


class RelatedParams(ProbeParams):
    """Compares ``entity`` with its own earlier runs and with related jobs (same inputs, pool or change): settings now, and since when each number is unusual."""

    depth: int = Field(default=3, ge=1, le=4)


def _num(v: object) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def _short(v: float) -> float | int:
    return int(v) if float(v).is_integer() else round(v, 3)


def _measure(component: str, measure: str, points: list[tuple[datetime, float]], s: Shape, **extra: Any) -> dict:
    out: dict[str, Any] = {"component": component, "measure": measure, **extra, "points": len(points)}
    if s.newest is not None:
        out |= {"newest": _short(s.newest), "newest_ts": iso(s.newest_at)}
    out["state"] = "unknown" if s.pattern == TOO_FEW else "usual" if s.pattern == NORMAL else "unusual"
    if s.usual is not None:
        out["usual"] = _short(s.usual)
    if s.unusual:
        out |= {"pattern": s.pattern, "first_unusual_ts": iso(s.first_at), "last_usual_ts": iso(s.last_usual_at),
                "seen_before": [iso(t) for t in s.seen_before],
                "recent": [[iso(t), _short(v)] for t, v in sorted(points)[-RECENT:]]}
        if s.direction:
            out["direction"] = s.direction
    return out


def overdue(times: list[datetime], now: datetime) -> datetime | None:
    """When the next run or reading was due, if it is missing: the silence is longer than any before it."""
    ts = sorted(set(times))
    gaps = [(b - a).total_seconds() for a, b in zip(ts, ts[1:])]
    if len(gaps) < MIN_GAPS:
        return None
    usual, silence = statistics.median(gaps), (now - ts[-1]).total_seconds()
    if silence <= max(gaps) + max(0.05 * usual, 600):
        return None
    return ts[-1] + timedelta(seconds=usual)


def _missing(name: str, measure: str, times: list[datetime], due: datetime, now: datetime) -> dict:
    return {"component": name, "measure": measure, "points": len(times), "state": "unusual", "pattern": STEP, "direction": "missing",
            "newest": None, "newest_ts": iso(now), "first_unusual_ts": iso(due), "last_usual_ts": iso(max(times)), "seen_before": []}


def _end(r: dict) -> datetime:
    return parse_ts(r["start_ts"]) + timedelta(seconds=_num(r.get("duration_s")) or 0)


def run_measures(name: str, runs: list[dict], now: datetime) -> list[dict]:
    """One record per number the runs of a job carry, and one for how they ended."""
    runs = sorted(runs, key=lambda r: parse_ts(r["start_ts"]))
    last = runs[-1]
    failed = [str(r.get("status", "")).lower() != "success" for r in runs]
    status: dict[str, Any] = {"component": name, "measure": "status", "points": len(runs), "newest": last.get("status"),
                              "newest_ts": last["start_ts"], "newest_end_ts": iso(_end(last)),
                              "state": "unusual" if failed[-1] else "usual"}
    if failed[-1]:
        k = len(runs) - 1
        while k and failed[k - 1]:
            k -= 1
        status |= {"pattern": STEP, "direction": "failed", "first_unusual_ts": runs[k]["start_ts"],
                   "last_usual_ts": runs[k - 1]["start_ts"] if k else None, "seen_before": []}
    # what the run says about itself, such as the revision it used
    if says := {k: v for k, v in last.items() if isinstance(v, str) and k not in _RUN_META}:
        status["newest_run"] = says
    out = [status]
    starts = [parse_ts(r["start_ts"]) for r in runs]
    if due := overdue(starts, now):
        out.append(_missing(name, "next_run", starts, due, now))
    since = [(b, round((b - a).total_seconds() / 3600, 2)) for a, b in zip(starts, starts[1:])]
    if since:
        out.append(_measure(name, SINCE_LAST, since, shape_of(since)))
    good = [r for r, bad in zip(runs, failed) if not bad]
    for key in sorted({k for r in runs for k in r} - _RUN_META):
        pts = [(parse_ts(r["start_ts"]), v) for r in (good if not failed[-1] else [*good, last]) if (v := _num(r.get(key))) is not None]
        if pts:
            out.append(_measure(name, key, pts, shape_of(pts)))
        if failed[-1] and len(pts) > 1 and (s := shape_of(pts[:-1])).pattern == GRADUAL:  # what led up to the failure
            out.append(_measure(name, f"{key}_before_the_failure", pts[:-1], s))
    return out


def overlap_measure(name: str, runs: list[dict], upstream: str, feeding: list[dict]) -> dict | None:
    """How long after the end of the upstream job's latest run this job started. Below zero, it did not wait for it."""
    feeding = sorted(feeding, key=lambda r: parse_ts(r["start_ts"]))
    pts = []
    for r in sorted(runs, key=lambda r: parse_ts(r["start_ts"])):
        at = parse_ts(r["start_ts"])
        started = [f for f in feeding if parse_ts(f["start_ts"]) <= at]
        if started:
            pts.append((at, (at - _end(started[-1])).total_seconds()))
    if len(pts) < 2:
        return None
    s = shape_of(pts)
    below = [v < 0 for _, v in pts]
    if below[-1]:  # crossing zero matters, however small the step was
        k = len(pts) - 1
        while k and below[k - 1]:
            k -= 1
        s = dataclasses.replace(s, pattern=STEP, first_at=pts[k][0], last_usual_at=pts[k - 1][0], direction="down",
                                seen_before=[pts[i][0] for i in range(k) if below[i]]) if k else Shape(NORMAL, *reversed(pts[-1]))
    elif s.unusual:  # still finished in time
        s = Shape(NORMAL, s.newest, s.newest_at, s.usual)
    return _measure(name, AFTER_UPSTREAM, pts, s, upstream=upstream)


class RelatedComponents:
    name, version, cost = "related_components", "1", 2
    evidence_phrases = ('related jobs', 'sibling jobs', 'other consumers', 'peer jobs', 'peer pipelines')
    failure_classes = frozenset(FailureClass) - {FailureClass.UNKNOWN}
    Params = RelatedParams

    def applicable(self, ctx) -> bool:
        return True

    def run(self, params: RelatedParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        end, start = params.window_end, params.window_end - LOOKBACK
        lin: list[Fetched] = []

        def around(op: str, name: str, depth: int) -> list[dict]:
            f = tools.call("lineage", op, entity=name, depth=depth)
            lin.append(f)
            return [r for r in f.records if isinstance(r.get("entity"), str)]

        got_runs: dict[str, list[dict]] = {}
        run_parts: list[Fetched] = []

        def runs(name: str) -> list[dict]:
            if name not in got_runs:
                f = tools.call("runs", "history", pipeline=name, end=end, limit=MAX_RUNS)
                run_parts.append(f)
                got_runs[name] = [r for r in f.records if r.get("start_ts")]
            return got_runs[name]

        # the job in question: the failing component, or what writes it if that is a table
        job = params.entity
        if not runs(job):
            job = next((u["entity"] for u in around("upstream", job, 1) if runs(u["entity"])), job)
        ups = around("upstream", job, params.depth)
        role: dict[str, dict] = {job: {"component": job, "role": "failing job"}}
        for u in ups:
            role.setdefault(u["entity"], {"component": u["entity"], "role": "upstream", "direct": u.get("depth") == 1})
        for d in around("downstream", job, 1):
            role.setdefault(d["entity"], {"component": d["entity"], "role": "output", "of": job})
        # jobs that use the same direct inputs, pool or service, and jobs that got the same change
        shares: dict[str, set[str]] = {}
        for u in ups:
            for d in around("downstream", u["entity"], 1):
                if d["entity"] not in role and (u.get("depth") == 1 or runs(d["entity"])):
                    shares.setdefault(d["entity"], set()).add(u["entity"])
        changed = tools.call("config", "changes", start=start, end=end)
        mine = {(d["path"], canonical(d["after"])) for r in changed.records if r["name"] == job for d in r["diff"]}
        for r in changed.records:
            if r["name"] not in role and any((d["path"], canonical(d["after"])) in mine for d in r["diff"]):
                shares.setdefault(r["name"], set())
        near = {u["entity"] for u in ups if u.get("depth") == 1}
        for name in sorted(shares, key=lambda n: (-len(shares[n] & near), -len(shares[n]), n))[:MAX_PEERS]:
            peer_ups = [u["entity"] for u in around("upstream", name, params.depth)]
            role[name] = {"component": name, "role": "related job" if runs(name) else "related component",
                          "shares": sorted(shares[name]), "upstream": sorted(peer_ups)}
            for d in around("downstream", name, 1):
                role.setdefault(d["entity"], {"component": d["entity"], "role": "output", "of": name})
        left_out = max(0, len(shares) - MAX_PEERS)
        names = list(role)[:MAX_COMPONENTS]

        lines, metric_lines, settings = [], [], []
        metric_parts: list[Fetched] = []
        cfg_parts: list[Fetched] = []
        for n in names:
            if role[n]["role"] != "output" and runs(n):
                lines += run_measures(n, runs(n), end)
                fed_by = role[n]["upstream"] if "upstream" in role[n] else [u["entity"] for u in ups] if n == job else []
                for up in fed_by:
                    if up in names and up != n and runs(up) and (m := overlap_measure(n, runs(n), up, runs(up))):
                        lines.append(m)
            f = tools.call("metrics", "series", metric=None, entity=n, start=start, end=end, limit=5000)
            metric_parts.append(f)
            series: dict[str, list[tuple[datetime, float]]] = {}
            for r in f.records:
                if (v := _num(r.get("value"))) is not None and r.get("ts"):
                    series.setdefault(str(r.get("metric")), []).append((parse_ts(r["ts"]), v))
            for m, p in sorted(series.items()):
                metric_lines.append(_measure(n, m, p, shape_of(p)))
                if due := overdue([t for t, _ in p], end):
                    metric_lines.append(_missing(n, f"next_{m}", [t for t, _ in p], due, end))
            if role[n]["role"] != "output":
                c = tools.call("config", "get_at", name=n, at=end)
                cfg_parts.append(c)
                settings += [r for r in c.records if r.get("kind") != "schema"]

        def draft(parts: list[Fetched], what: str, records: list[dict], kind: EvidenceKind, nothing: str) -> EvidenceDraft:
            f = merge_fetched(parts, {"entity": params.entity, "compares": what}, records)
            if f.observability is not Observability.NOT_OBSERVABLE:
                f = dataclasses.replace(f, observability=Observability.FOUND if records else Observability.NOT_FOUND)
            return draft_from(self, params, f, kind, content=f.content if records else f"NOT FOUND: {nothing}"
                              if f.observability is not Observability.NOT_OBSERVABLE else f.content,
                              entities=[params.entity, *names], window=(start, end), event_times=[])

        rel = list(role.values()) + ([{"related_jobs_left_out": left_out}] if left_out else [])
        return [draft(lin, "related components", rel, EvidenceKind.SIGNAL, "no related component is recorded"),
                draft(cfg_parts, "settings now", settings, EvidenceKind.CONFIG, f"no settings of {job} or related components are recorded"),
                draft(run_parts, "runs", lines, EvidenceKind.JOB_STATE, f"no runs of {job} or related jobs are recorded"),
                draft(metric_parts, "metrics", metric_lines, EvidenceKind.METRIC, "no metrics of these components are recorded")]


register(RelatedComponents())
