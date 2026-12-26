"""Does a proposed change really undo the recorded change that it claims to undo?

A model can name the right change and still write it down the wrong way round, so that applying the text would put the fault
back in. Code compares the text with what the cited records say was there before and after: the lines of a commit, the values
of a setting, the roles of an access policy.

    restores   it leads to what the record shows as the state before
    backwards  it keeps or brings back what the record shows as the state after; the step is refused
    unclear    the records do not settle it; the step is shown with a warning for the reviewer

The comparison is about direction only. It does not say that undoing the change is the right remedy.
"""
from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Literal

from ..models import Evidence, RemediationStepDraft
from ..validator import cited_lines, normalize
from .records import _data, split_records

UNCLEAR = "DIRECTION NOT CONFIRMED"  # how the note for the reviewer starts; the package shows such notes as warnings
_SHOWN = 80

# "undo", "roll back", "restore the earlier value", "set it back to 45"
_CLAIM = re.compile(r"\b(?:revert\w*|undo(?:es|ing)?|roll(?:s|ed|ing)?[\s-]*back|rollback|restor(?:e|es|ing)|reinstat(?:e|es|ing)|re-?add\w*|"
                    r"back\s+(?:to|in)|(?:previous|earlier|original|former|prior|old)\s+(?:\w+\s+){0,3}?(?:value|setting|version|state|"
                    r"config\w*|logic|behaviou?r|type|role|limit|code|model|schema)s?)\b", re.I)
_EXPLICIT = re.compile(r"\b(?:revert\w*|undo(?:es|ing)?|roll(?:s|ed|ing)?[\s-]*back|rollback)\b", re.I)
_ARROW = re.compile(r"\s*(?:-{1,2}>|=>|→)\s*")
_GONE = re.compile(r"(?:null|none|unset|removed|absent|not\s+set|no\s+value|\(none\))(?![\w-])", re.I)
_REMOVE = re.compile(r"\b(?:remove|unset|delete|drop|clear)\s+(?:the\s+)?(?:setting\s+|key\s+|field\s+|column\s+)?[\"'`]?$", re.I)
_BOOL = {"true": True, "yes": True, "on": True, "enabled": True, "false": False, "no": False, "off": False, "disabled": False}
_UNIT = {"mb": "mb", "mib": "mb", "mi": "mb", "gi": "gb", "megabytes": "mb", "gb": "gb", "gib": "gb", "gigabytes": "gb", "kb": "kb", "kib": "kb", "tb": "tb",
         "ms": "ms", "milliseconds": "ms", "s": "s", "sec": "s", "secs": "s", "second": "s", "seconds": "s", "min": "min", "mins": "min",
         "minute": "min", "minutes": "min", "h": "h", "hour": "h", "hours": "h", "d": "d", "day": "d", "days": "d"}
_PAIR = re.compile(r"""^\s*["'`]?([A-Za-z_][\w.-]*)["'`]?\s*[:=](?!=)\s*(\S.*?)\s*,?\s*$""")
_NAMES_ONE = re.compile(r"[\w-]*[._][\w.-]*\s*[\"'`]?\s*[:=]")  # the name of a setting in front of its value
_GIVE = re.compile(r"\b(?:re-?)?(?:add|adds|adding|grant|grants|granting|give|bind|restore|restoring|reinstate|assign)\b|^\s*\+", re.I | re.M)
_TAKE = re.compile(r"\b(?:remove|removes|removing|revoke|revokes|revoking|delete|drop|take\s+away|unbind)\b|^\s*-(?!-)", re.I | re.M)

Result = Literal["restores", "backwards", "unclear"]


@dataclass(frozen=True)
class Verdict:
    result: Result
    why: str = ""


@dataclass
class _Record:
    """One recorded change."""
    evidence_id: str
    names: list[str]
    ts: str
    quoted: bool  # a claim behind the step cites it
    settings: list[tuple[str, object, object]] = field(default_factory=list)  # path, before, after; None = not there
    removed: list[str] = field(default_factory=list)  # lines of a commit
    added: list[str] = field(default_factory=list)
    roles: list[tuple[str, str, str]] = field(default_factory=list)  # ADD or REMOVE, member, role
    sha: str = ""


# ----------------------------------------------------------------------------- what the records show
def _lines(text: str) -> tuple[list[str], list[str]]:
    """The removed and the added lines of a diff, without those that stand on both sides."""
    minus, plus = [], []
    for l in text.split("\n"):
        if l.startswith(("--- ", "+++ ")) or not re.search(r"\w", l[1:]):
            continue  # a file header, or a line that says nothing by itself, such as a bracket
        if l[:1] in "+-":
            (minus if l[0] == "-" else plus).append(l[1:])
    both = set(map(_squash, minus)) & set(map(_squash, plus))
    return [l for l in minus if _squash(l) not in both], [l for l in plus if _squash(l) not in both]


def _squash(line: str) -> str:
    return " ".join(line.split())


def _bare(line: str) -> str:
    """Without white space, trailing comments and the kind of quotes: what a model may write differently."""
    return re.sub(r"\s+", "", re.sub(r"\s(?:#|--|//)\s.*$", "", line)).replace("'", '"').rstrip(",;")


def _pairs(lines: list[str]) -> dict[str, str]:
    """``name: value`` or ``name = value`` lines, for names that occur once."""
    out: dict[str, list[str]] = {}
    for l in lines:
        if m := _PAIR.match(l):
            out.setdefault(m[1], []).append(m[2])
    return {k: v[0] for k, v in out.items() if len(v) == 1}


def _arrows(text: str) -> list[tuple[str, object, object]]:
    """``path: before -> after`` in a line of text, as some checks store a difference."""
    out = []
    for l in text.split("\n"):
        m = re.match(r"\s*([\w.\[\]/-]+): (.+?) -> (.+?)(?: \((?:changed|added|removed)\))?\s*$", l)
        if m:
            out.append((m[1], *(None if _GONE.fullmatch(v) else _plain(v) for v in (m[2], m[3]))))
    return out


def _plain(text: str) -> object:
    try:
        return json.loads(text)
    except ValueError:
        return text.strip().strip("\"'`")


def _records(cited: Iterable[Evidence], quotes: dict[str, list[str]]) -> list[_Record]:
    out = []
    for e in cited:
        head = re.match(r"\w+ (\S+) \w+=", e.content)  # a comparison written as text names its component in the first line
        said = {l for q in quotes.get(e.id, []) for l in cited_lines(q, e.content)}
        for raw in split_records(e.content):
            d, quoted = _data(raw), normalize(raw) in said
            r = _Record(e.id, [], str(d.get("ts") or ""), quoted, sha=str(d.get("sha") or ""))
            r.names = [str(d[k]) for k in ("name", "resource", "entity") if isinstance(d.get(k), str)]
            r.names += [str(f.get("path") if isinstance(f, dict) else f) for f in d.get("files") or [] if f]
            diff = d.get("diff")
            if isinstance(diff, list):
                r.settings = [(str(x["path"]), x.get("before"), x.get("after")) for x in diff if isinstance(x, dict) and x.get("path")]
            elif isinstance(diff, str):
                r.settings = _arrows(diff)
            elif not d:
                r.settings, r.names = _arrows(raw), [head[1]] if head else []
            if isinstance(patch := d.get("patch"), str):
                r.removed, r.added = _lines(patch)
                old, new = _pairs(r.removed), _pairs(r.added)
                r.settings += [(k, _plain(old[k]), _plain(new[k])) for k in old if k in new]
            if isinstance(d.get("delta"), list):
                r.roles = [(str(x.get("action", "")).upper(), str(x.get("member", "")), str(x["role"])) for x in d["delta"]
                           if isinstance(x, dict) and x.get("role")]
            if r.settings or r.removed or r.added or r.roles or r.sha:
                out.append(r)
    return sorted(out, key=lambda r: r.ts, reverse=True)  # the newest change of a thing counts first


# ----------------------------------------------------------------------------- what the proposal says
def _is(text: str, value: object, path: str, fold: bool = False) -> bool:
    """Does ``text`` start with this value, and does the value end there?"""
    text = text.lstrip(" \t\"'`")
    if isinstance(value, str) and re.fullmatch(r"-?[1-9]\d*", value):
        value = int(value)
    if value is None:
        return bool(_GONE.match(text))
    if isinstance(value, bool):
        m = re.match(r"[A-Za-z]+", text)
        return bool(m) and _BOOL.get(m[0].lower()) is value
    if isinstance(value, (int, float)):
        m = re.match(r"(-?\d+(?:,\d{3})*(?:\.\d+)?)(?![\w.]*\d)\s*([A-Za-z]+)?", text)
        if not m or float(m[1].replace(",", "")) != value:
            return False
        unit = _UNIT.get((m[2] or "").lower())
        of_path = next((_UNIT[p] for p in reversed(re.split(r"[^A-Za-z]+", path.lower())) if p in _UNIT), None)
        return unit is None or of_path is None or unit == of_path
    want = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    if not want or not (text.lower().startswith(want.lower()) if fold else text.startswith(want)):
        return False
    return bool(re.match(r"[\"'`]?\s*(?:$|[,;)\n]|\.(?:\s|$)|->|=>|→|\(|#|--|(?:and|on|in|for|with|again|as|so)\b)", text[len(want):]))


def _targets(change: str, path: str) -> list[str | None]:
    """The values that the text gives to a setting: the end of the text after each mention, None where it takes it out."""
    *above, name = [re.escape(p) for p in path.split(".")]
    prefix = ""
    for p in above:  # "worker.pool.memory_mb" may also be written as "pool.memory_mb" or "memory_mb"
        prefix = f"(?:{prefix}{p}\\.)?"
    name = prefix + name
    out: list[str | None] = []
    for m in re.finditer(rf"(?<![\w.-]){name}(?![\w-]|\.\w)[\"'`\]]*", change, re.I):
        line = change[m.end():].split("\n")[0]
        line = re.split(r"[,;]\s*[\"'`]?[\w.-]+[\"'`]?\s*[:=]\s", line)[0]  # the next setting on the same line
        if arrow := _ARROW.search(line):
            out.append(line[arrow.end():])
        elif move := re.match(r"\s*(?:setting\s+|value\s+)?(?:[:=]\s*)?from\b.{1,120}?\bto\s+", line, re.I):
            out.append(line[move.end():])
        elif to := re.match(r"\s*(?:[:=]|(?:back\s+)?to\b)\s*", line, re.I):
            out.append(line[to.end():])
        elif _REMOVE.search(change[:m.start()]):
            out.append(None)
    return out


def _about_setting(change: str, r: _Record, settled: set[str]) -> tuple[list[Verdict], bool]:
    """A verdict for every recorded setting that the text sets, and whether it sets one to some third value. ``settled``: settings
    that a newer record has already answered."""
    minus, plus = _lines(change)
    if minus and not plus:  # "- name: value" may be a removed line or an item of a list: only "a -> b" and "to b" are clear
        change = "\n".join(l for l in change.split("\n") if l[:1] != "-" or _ARROW.search(l[1:]) or re.search(r"\bto\b", l))
    out, other = [], False
    for path, before, after in r.settings:
        if before == after or path in settled:
            continue
        fold = str(before).lower() != str(after).lower()
        if plus:
            found = _targets("\n".join(plus), path) or ([None] if _targets("\n".join(minus), path) else [])
        else:
            found = _targets(change, path)
        good = [t for t in found if (before is None if t is None else _is(t, before, path, fold))]
        bad = [t for t in found if (after is None if t is None else _is(t, after, path, fold))]
        if not found and len(r.settings) == 1 and (m := _ARROW.search(change)) and not _NAMES_ONE.search(change[:m.start()]):  # "2048 -> 8192"
            left, right = (change[:m.start()].split() or [""])[-1], change[m.end():]
            good = [right] if _is(left, after, path, fold) and _is(right, before, path, fold) else []
            bad = [right] if _is(left, before, path, fold) and _is(right, after, path, fold) else []
        if bad and not good:
            out.append(Verdict("backwards", f"it sets {path} to {_show(after)}, the value that the recorded change ({r.evidence_id}) put in; "
                                            f"before that change it was {_show(before)}"))
        elif good and not bad:
            out.append(Verdict("restores"))
            settled.add(path)
        elif found:
            other = True
    return out, other


def _about_code(change: str, r: _Record, settled: set[str]) -> Verdict | None:
    """Compares the lines of a diff, or of "old -> new", with the lines of the commit. ``settled``: lines that a newer commit
    has already shown to be an earlier state."""
    if not (r.removed or r.added):
        return None
    minus, plus = _lines(change)
    if not minus and not plus:
        old, new = _swap(change)
        minus, plus = [old] if old else [], [new] if new else []
    for same in (_squash, _bare):
        was, now = set(map(same, r.removed)) - {""}, set(map(same, r.added)) - {""}
        was, now = was - now, now - was
        out, into = set(map(same, minus)) - {""}, set(map(same, plus)) - settled - {""}
        if kept := into & now:
            line = next(l for l in plus if same(l) in kept)
            return Verdict("backwards", f"it puts in the line {_show(line.strip())}, which is what the recorded change ({r.evidence_id}) put in")
        if into & was:
            settled |= into & was
            return Verdict("restores")
        if not into and not settled and out & was:
            return Verdict("backwards", f"it takes out a line that the recorded change ({r.evidence_id}) had already taken out")
        if not into and not was and out & now:
            return Verdict("restores")  # the commit only added lines, and they go
    return None


def _swap(change: str) -> tuple[str, str]:
    """The old and the new text of "replace A with B" or "A -> B" on one line."""
    m = re.search(r"(?:^|\n)\s*(?:replace|change)\s+[`\"']?(.+?)[`\"']?\s+(?:with|to|by)\s+[`\"']?([^\n]+?)[`\"']?\s*(?:$|\n)", change, re.I) \
        or re.search(r"(?:^|\n)\s*([^\n]+?)\s*(?:->|=>|→)\s*([^\n]+?)\s*(?:$|\n)", change)
    return (m[1], m[2]) if m else ("", "")


def _about_role(change: str, r: _Record) -> Verdict | None:
    """Adding back what an access change took away, or taking away what it added."""
    out = None
    for action, member, role in r.roles:
        who = member.split(":")[-1]
        if action not in ("ADD", "REMOVE") or who not in change:
            continue
        for m in re.finditer(rf"(?<![\w.]){re.escape(role.rsplit('/', 1)[-1])}(?![\w.]*\w)", change):
            words = [(x.start(), "ADD") for x in _GIVE.finditer(change, 0, m.start())] + \
                    [(x.start(), "REMOVE") for x in _TAKE.finditer(change, 0, m.start())]
            if words and max(words)[1] == action:
                return Verdict("backwards", f"it would {action.lower()} {_show(role)}, which is what the recorded change ({r.evidence_id}) already did")
            out = Verdict("restores") if words else out
    return out


def _by_reference(change: str, r: _Record) -> Verdict | None:
    """"git revert 1a2b3c4": undoing a commit by its name has only one direction."""
    if len(r.sha) < 7 or _lines(change)[1]:  # a diff is judged by its lines
        return None
    for m in re.finditer(r"(?<![0-9a-z])[0-9a-f]{7,40}(?![0-9a-z])", change, re.I):
        a, b = m[0].lower(), r.sha.lower()
        if not (a.startswith(b) or b.startswith(a)):
            continue
        before = change[:m.start()][-60:]
        if re.search(r"\b(?:cherry-pick|re-?apply)\b", before, re.I):
            return Verdict("backwards", f"it applies the recorded change ({r.evidence_id}) again")
        if _EXPLICIT.search(before):
            return Verdict("restores")
    return None


def _show(value: object) -> str:
    if value is None:
        return "not set"
    text = " ".join((value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)).split())
    text = text if len(text) <= _SHOWN else text[:_SHOWN] + " ..."
    return repr(text) if isinstance(value, str) else text


def _named(component: str, names: list[str]) -> bool:
    c = component.strip().lower()
    return any(c == n or c.endswith("/" + n) or n.endswith("/" + c) for n in map(str.lower, names) if n)


# ----------------------------------------------------------------------------- the answer
def claims_to_undo(s: RemediationStepDraft, strategy: str) -> bool:
    """Does the step say that it takes a change back? Repairing data is something else."""
    text = f"{s.action}\n" + "\n".join(l for l in s.proposed_change.split("\n") if l[:1] not in ("+", "-"))
    if s.phase == "recovery":
        return bool(_EXPLICIT.search(text))
    return bool(_CLAIM.search(text)) or (strategy == "rollback" and s.phase == "immediate")


def check(s: RemediationStepDraft, strategy: str, cited: Iterable[Evidence], quotes: dict[str, list[str]]) -> Verdict | None:
    """None if the step changes nothing or does not claim to undo anything. ``quotes``: what the claims behind the step cite,
    by evidence ID."""
    if not s.mutates or (s.request or "").strip() or not claims_to_undo(s, strategy):
        return None
    change = s.proposed_change if "\n" in s.proposed_change else s.proposed_change.replace("\\n", "\n")
    records = _records(cited, quotes)
    if not records:
        return Verdict("unclear", "the cited evidence holds no recorded change to compare it with")
    text = f"{s.component}\n{s.action}\n{change}"
    of_it = [r for r in records if _named(s.component, r.names) or any(len(n) > 2 and n in text for n in r.names)]
    third = False
    # What the claims cite about this component comes first, then the component, then what the claims cite about others.
    for group in ([r for r in of_it if r.quoted], of_it, [r for r in records if r.quoted], records):
        good, lines, paths = False, set(), set()
        for r in group:
            found = [v for v in (_about_code(change, r, lines), _about_role(change, r)) if v]
            if not found and (group is not records or r in of_it):  # the same setting of an unrelated component proves nothing
                found, other = _about_setting(change, r, paths)
                third = third or other
            if not found and (ref := _by_reference(change, r)):
                found = [ref]
            if wrong := next((v for v in found if v.result == "backwards"), None):
                return wrong
            good = good or bool(found)
        if good:
            return Verdict("restores")
    if third:
        return Verdict("unclear", "it sets a recorded setting to a value that is neither the one before nor the one after the change")
    return Verdict("unclear", "its text could not be matched with the values before and after a recorded change")


def warning(v: Verdict) -> str:
    return (f"{UNCLEAR}: the step says that it takes a change back, but {v.why}. Before approving, compare the proposed change with the "
            "recorded one yourself: it could keep the fault or bring it back")
