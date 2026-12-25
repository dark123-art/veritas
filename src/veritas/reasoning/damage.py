"""Damage that is already done, kept apart from the fault that did it.

Stopping a fault protects the data that is written from then on. It does not bring back what was deleted, remove what was
written twice, or correct what was written wrongly. This module finds out from the validated claims and from the measured output
whether there is such damage, whatever the model says about it, and checks what a recommendation claims about its repair.
It works by pattern on English text, so unusual wording can be missed. Nothing here can recover anything: the result is text.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..models import Claim, ClaimType, Damage, Evidence, RemediationStepDraft
from ..models.agent import DamageDraft

_DATA = r"(?:rows?|records?|partitions?|data|files?|tables?|history|entries|events|values?|row\s+(?:counts?|volumes?)|counts?)"
_NOT_DATA = r"(?![\s_-]+(?:expir\w*|retention|settings?|config\w*|limits?|schedul\w*|polic\w*|days|size|filters?|keys?|logic|type|format|check\w*))"
_GAP = r"(?:[^\w.;:]+(?!(?:and|or|but|while|with|due)\b)\w+){0,3}?"  # a few words of the same phrase
_LOST = re.compile(
    rf"\b(?:delet\w+|expired?|expiring|purg\w+|truncat\w+|los[et]\w*|losing|loss|missing|incomplete|partial(?:ly)?|fewer|dropped|removed|wiped)\b{_GAP}\W+{_DATA}\b{_NOT_DATA}"
    rf"|\b{_DATA}\b{_NOT_DATA}{_GAP}\W+(?:(?:was|were|been|being|be|to)\s+(?:\w+ly\s+)?(?:delet\w+|dropp?\w*|purged|truncated|lost|removed|wiped|expired?)|missing|incomplete|fell|decreased|dropped|shrank|expired)\b"
    rf"|\b(?:reduc|decreas|shrink|lower)\w*\s+(?:\w+\s+){{0,4}}?(?:rows?|records?|partitions?|row\s+counts?)\b{_NOT_DATA}", re.I)
# says that something was not there, which for a run that failed only means that its input was late
_ABSENT = re.compile(r"\bmissing|\bincomplete|\bpartial|\blos[et]|\bloss\b", re.I)
_LOGS = re.compile(r"\b(?:logs?|log\s+(?:entries|retention|records?)|audit\s+(?:entries|records?|logs?))\b", re.I)
_SURPLUS = re.compile(r"\b(?:inflat\w+|explo\w+|multipl(?:ied|ying)|higher|increased|excess\w*|extra)\s+(?:\w+\s+){0,3}?rows?\b|\brows?(?:\s+(?:count|volume)s?)?\s+(?:increase|explosion|inflation|multiplication)\b"
                      r"|\bcartesian\b", re.I)
_DUPLICATED = re.compile(r"\bduplicat\w+|\b(?:double|twice)[\s-]+(?:count|load|writ|insert)\w*|\b(?:count|load|wrote|writt?|insert|import|process|deliver|sen[dt])\w*(?:\s+\w+){0,4}?\s+(?:twice|(?:several|multiple|two)\s+times)\b"
                         r"|\bfan(?:s|ned|ning)?[\s-]?out\b", re.I)
_CORRUPTED = re.compile(rf"\bcorrupt\w*|\bgarbled\b|\bmangled\b|\boverwr(?:ote|itten|ites?)\b(?:\W+\w+){{0,3}}?\W+{_DATA}\b"
                        r"|\b(?:wrong|incorrect|invalid|false)\s+(?:\w+\s+)?(?:values?|rows?|records?|amounts?|totals?|data)\b|\b(?:values?|columns?)\s+(?:\w+\s+){0,3}(?:null|shifted|misparsed)\b", re.I)
_DENIED = re.compile(r"\b(?:no|not|never|without|n't|neither|cannot|would|could|might|risk\s+of)\b(?:\W+\w+){0,3}\W*$", re.I)

# "restores the row counts": a promise that data comes back
_PROMISE = re.compile(rf"\b(?:restor\w+|recover\w*|repair\w*|refill\w*|regain\w*|reinstat\w+|bring\w*\s+back|return\w*|correct(?:s|ed|ing)?|get\w*\s+back|(?:is|are|be|come)\s+back)\b"
                      rf"(?:\W+(?!(?:not|no|never)\b)\w+){{0,5}}?\W+{_DATA}\b{_NOT_DATA}"
                      rf"|\b{_DATA}\b{_NOT_DATA}(?:\W+(?!(?:not|no|never)\b)\w+){{0,7}}?\W+(?:return\w*|recover\w*|(?:is|are|be)\s+(?:back|restored|repaired|complete)|come\s+back)\b", re.I)
_NEGATED = re.compile(r"\b(?:not|never|cannot|no|without|neither|nor|unknown|whether|if)\b|n't\b", re.I)
_NEW_DATA = re.compile(r"\b(?:next|new|newly|future|subsequent|upcoming|following|from\s+then\s+on|coming)\b", re.I)
_REPAIRS = re.compile(r"\bback-?fill\w*|\bre-?load\w*|\bre-?process\w*|\bre-?play\w*|\bde-?duplicat\w*|\bundelet\w*|\brestor\w+\s+(?:\w+\s+){0,4}from\b|\brecover\w*", re.I)
# copies that a recovery may only use if a record shows that they exist
_COPIES = {"backup": r"\bback-?\s?ups?\b", "snapshot": r"\bsnapshots?\b", "time travel": r"\btime[\s-]?travel\b|\bsystem_time\b", "archive": r"\barchiv\w+",
           "undelete function": r"\bundelet\w*|\bfail-?safe\b|\bsoft[\s-]?delet\w*", "older version": r"\bversioning\b"}
_NUMBER_WORD = "one|two|three|four|five|six|seven|eight|nine|ten|twelve|fourteen|fifteen|twenty|thirty|sixty|ninety"
_UNIT = r"(?:minutes?|hours?|days?|weeks?|months?)"
_LIMIT = re.compile(rf"\b(?:within|before|no\s+later\s+than|at\s+most|only|for|until|up\s+to|last|past|first)\s+(?:the\s+)?(?:next\s+|last\s+|past\s+|first\s+)?(?:\d+|{_NUMBER_WORD})[\s-]*{_UNIT}\b"
                    rf"|\b(?:\d+|{_NUMBER_WORD})[\s-]*{_UNIT}[\s-]+(?:window|limit|period|deadline)\b|\b(?:deadline|by|until|before)\b[^.;\n]{{0,20}}\d{{4}}-\d{{2}}-\d{{2}}", re.I)
_RECOVERY = re.compile(r"\brecover\w*|\brestor\w*|" + "|".join(_COPIES.values()) + r"|\bback-?fill\w*|\bre-?load\w*|\bretriev\w*", re.I)
_KEPT = re.compile(r"retention|expir|ttl|\bkept\b|\bkeep\b|purg", re.I)
_VALUE = re.compile(rf"\d{{4}}-\d{{2}}-\d{{2}}|\d+(?:\.\d+)?|\b(?:{_NUMBER_WORD})\b", re.I)
_TIMEFRAME = re.compile(
    rf"\b(?:next|first|following|second|third)\s+(?:\w+\s+){{0,3}}?(?:runs?|loads?|cycles?|cleanups?|days?|weeks?|months?|hours?|executions?|refresh\w*|deliver\w+)\b"
    rf"|\b(?:after|within|over|for|during|in|at\s+least|every)\s+(?:the\s+)?(?:\w+\s+){{0,2}}?(?:\d+|{_NUMBER_WORD}|a|each)\s+(?:\w+\s+)?(?:runs?|loads?|{_UNIT})\b"
    rf"|\b\d+\s*{_UNIT}\s+(?:after|later)\b|\b(?:daily|weekly|hourly)\b|\b(?:by|on|after|until)\s+\d{{4}}-\d{{2}}-\d{{2}}", re.I)
_WAIT = re.compile(rf"\b(?:after|in|takes?|over)\s+(?:about\s+|at\s+least\s+|the\s+next\s+)?(\d+)\s+{_UNIT}|\b(\d+)\s+{_UNIT}\s+(?:after|later)\b", re.I)
_KEEPS_FOR = re.compile(r"([\w.]*(?:retention|expir\w*|ttl|keep|history)[\w.]*)\"?\s*[:=]?\s*(?:from\s+)?"
                        rf"(\d+)\s*(?:{_UNIT}\s*)?(?:->|=>|\u2192|(?:back\s+)?to)\s*(\d+)(?:\s*{_UNIT})?", re.I)
_MEASURED = re.compile(r"^(\S+) of (\S+) (?:is unusual|has moved gradually): (-?[\d.]+), usually (-?[\d.]+)")
_REPEATED = re.compile(r"^(\S*(?:row|record)\S*) of \S+ is exactly the value of the run before", re.I)

_NOT_REPAIRED = {
    "lost": "It does not bring back data that is already gone, and output that was already written stays incomplete",
    "duplicated": "It does not remove duplicates that were already written, or correct totals that were computed from them",
    "corrupted": "It does not correct wrong values that were already written, or results that were computed from them",
    "unclear": "It does not correct output that was already written, which may be incomplete, repeated or wrong"}
_WORD = {"lost": "missing", "duplicated": "duplicated", "corrupted": "wrong", "unclear": "affected"}
UNKNOWN = "the cited evidence does not show whether the source, a copy or a backup still holds the data that a recovery would need"


@dataclass(frozen=True)
class Found:
    """What code knows about damage before it reads a recommendation."""
    kind: str = "none"
    what: str = ""
    evidence_ids: list[str] = field(default_factory=list)
    since: str | None = None  # the first bad run or measurement


def _sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.;!?])\s+|\n+", text.strip()) if s.strip()]


def _kind_of(text: str, failed: bool) -> str | None:
    for kind, rx in (("duplicated", _DUPLICATED), ("corrupted", _CORRUPTED), ("lost", _LOST), ("unclear", _SURPLUS)):
        for m in rx.finditer(text):
            if not _DENIED.search(text[:m.start()]) and not _LOGS.search(text[max(0, m.start() - 30):m.end() + 10]) \
                    and not (failed and kind == "lost" and _ABSENT.search(m.group())):
                return kind
    return None


def _measured(signs: list[str]) -> tuple[str, str] | None:
    """Damage seen in the numbers of what was written: (kind, sign)."""
    unclear = None
    for s in signs:
        if m := _MEASURED.match(s):
            name, now, usual = m[1].lower(), float(m[3]), float(m[4])
            if "duplicate" in name and now > usual:
                return "duplicated", s
            if "null" in name and now > usual:
                return "corrupted", s
            if re.search(r"row|record|partition", name):
                if now < usual:
                    return "lost", s
                unclear = unclear or ("unclear", s)
        elif _REPEATED.match(s):
            unclear = unclear or ("unclear", s)
    return unclear


def find(claims: dict[str, Claim], root: str | None, signs: list[str] = (), since: str | None = None,
         failed: bool = False) -> Found:
    """``claims``: validated ones only. ``signs``: unusual measurements of what the failing component wrote. ``failed``: its newest
    run ended with an error, so missing input is a reason for that and not yet damage."""
    order = {ClaimType.CAUSAL_LINK: 1, ClaimType.OBSERVATION: 2}
    for c in sorted(claims.values(), key=lambda c: (c.id != root, order.get(c.type, 3))):
        if kind := _kind_of(c.text, failed):
            return Found(kind, c.text, sorted({r.evidence_id for r in c.refs}), since)
    if hit := _measured(list(signs)):
        return Found(hit[0], hit[1], [], since)
    return Found(since=since)


def promises_repair(text: str, filling_days: int | None = None) -> bool:
    """Does the text say that the change brings data back? What the next runs write is another matter, unless kept history has to
    fill up again first (``filling_days``): then a text is only right if it gives that time."""
    for s in _sentences(text):
        # a denial counts only in the promise itself or in the few words before it
        if all(_NEGATED.search(" ".join(s[:m.start()].split()[-3:]) + " " + m.group()) for m in _PROMISE.finditer(s)):
            continue
        if filling_days is None:
            if _NEW_DATA.search(s):
                continue
        elif any(float(a or b) >= filling_days for a, b in _WAIT.findall(s)):
            continue
        return True
    return False


def refill(steps: list[RemediationStepDraft], kind: str) -> tuple[int, int, str, str] | None:
    """A change that keeps data longer again: (missing time, full time, unit, component). What was deleted meanwhile is not
    there, so the full history exists only after new data has filled the gap."""
    if kind != "lost":
        return None
    for s in steps:
        for m in _KEEPS_FOR.finditer(s.proposed_change) if s.mutates else []:
            old, new, unit = m[2], m[3], re.search(r"day|hour|week|month", m.group(), re.I)
            if unit and int(new) > int(old):
                return int(new) - int(old), int(new), unit[0].lower() + "s", s.component
    return None


def has_timeframe(text: str) -> bool:
    return bool(_TIMEFRAME.search(text))


def unsupported_limit(text: str, deadline: str | None) -> str | None:
    """A time limit for recovery that no record shows, such as one the model knows from somewhere else."""
    known = {v.lower() for v in _VALUE.findall(deadline or "")}
    for s in _sentences(text):
        if _RECOVERY.search(s) and (m := _LIMIT.search(s)) and not {v.lower() for v in _VALUE.findall(m.group())} <= known:
            return " ".join(m.group().split())
    return None


def deadline_problem(d: DamageDraft, cited: dict[str, Evidence], changed: list[str], harmless) -> str | None:
    """Why the evidence does not show this recovery deadline, or None if it does (or none is given)."""
    if d.deadline is None:
        return None
    text, quote, ev = d.deadline.text.strip(), " ".join(d.deadline.quote.split()), cited.get(d.deadline.evidence_id)
    if ev is None:
        return f"the deadline cites {d.deadline.evidence_id!r}, which is not among the evidence"
    line = next((l for l in [" ".join(x.split()) for x in ev.content.split("\n")] if quote in l), None)
    if line is None and quote in " ".join(ev.content.split()):
        line = quote
    if len(quote) < 8 or line is None:
        return "the deadline needs a verbatim quote of at least 8 characters from the record that shows it"
    if not harmless([text]) or not harmless([quote]):
        return "the deadline repeats a command, a link or an instruction from the data"
    values = {v.lower() for v in _VALUE.findall(text)}
    if not values or not values <= {v.lower() for v in _VALUE.findall(quote)}:
        return "the deadline names a time that its quote does not contain"
    if not (_RECOVERY.search(quote) or (_KEPT.search(quote) and not any(c in line for c in changed))):
        return "the quoted record is not about how long the data can still be recovered or its source is still kept"
    return None


def step_problems(s: RemediationStepDraft, kind: str, cited_text: str, deadline: str | None) -> list[str]:
    """Faults that cost a step its place."""
    if s.phase != "recovery":
        return []
    if kind == "none":
        return ['a step with the phase "recovery" repairs damaged data, but "damage" says that there is none']
    out = []
    text = "\n".join([s.action, s.proposed_change, s.justification, s.request or ""])
    if s.mutates:
        absent = [n for n, rx in _COPIES.items() if re.search(rx, text, re.I) and not re.search(rx, cited_text, re.I)]
        if absent:
            out.append(f"no cited record shows that there is a {absent[0]}. Make it a read-only check or a request that finds out, and give "
                       '"recovery_unknown"')
    if limit := unsupported_limit(text, deadline):
        out.append(f"no cited record shows this time limit for recovery ({limit!r}); leave it out")
    return out


def wording_problems(s: RemediationStepDraft, kind: str, filling: tuple | None) -> list[str]:
    """Faults that code can put right if the model does not."""
    if kind == "none" or not s.mutates:
        return []
    out = []
    if not has_timeframe(s.validation):
        out.append("the validation must say when to look: right after the change, after the next scheduled run, or after a number of days")
    if s.phase != "recovery":
        for what, text in (("action", s.action), ("justification", s.justification), ("validation", s.validation)):
            if promises_repair(text, filling[0] if filling else None):
                out.append(f"the {what} says that data comes back, but this change only stops the fault. Say what it does for new data, "
                           'and put the repair into a separate step with the phase "recovery"')
                if filling:
                    out[-1] += f". Without a recovery, the full {filling[1]} {filling[2]} are there again after {filling[0]} {filling[2]} at the earliest"
        if _REPAIRS.search(s.proposed_change) and not s.request:
            out.append('the proposed_change also repairs data; put that into a separate step with the phase "recovery"')
    return out


def tidy(s: RemediationStepDraft, kind: str, filling: tuple | None) -> tuple[RemediationStepDraft, list[str]]:
    """The step with a validation and a justification that hold, written by code where the model's do not."""
    if kind == "none" or not s.mutates:
        return s, []
    new, notes, days = {}, [], filling[0] if filling else None
    if s.phase != "recovery":
        keep = [x for x in _sentences(s.validation) if not promises_repair(x, days)]
        if len(keep) < len(_sentences(s.validation)):
            new["validation"] = " ".join(keep) or "Right after the change, confirm that it reads back as intended"
            notes.append("code removed the expectation that this change brings data back")
        if promises_repair(s.justification, days):
            new["justification"] = "It removes the cause named in the cited claims"
        if promises_repair(s.action, days):
            notes.append("this step stops the fault only; it does not repair the damage, whatever its wording suggests")
    v = new.get("validation", s.validation)
    if not has_timeframe(v):
        new["validation"] = v.rstrip(". ") + (
            ". After the recovery, and again after the next scheduled run, compare the counts with the last days before the fault"
            if s.phase == "recovery" else f". After the next scheduled run, confirm that no further data is {_WORD[kind]}")
        notes.append("code added when to check")
    elif "validation" in new:
        new["validation"] = v.rstrip(". ") + f". After the next scheduled run, confirm that no further data is {_WORD[kind]}"
    if s.phase == "recovery":
        notes.append("only after the fault has stopped, otherwise the repaired data is damaged again")
    return (s.model_copy(update=new) if new else s), notes


def draft_problems(d: DamageDraft, found: Found, recovery_steps: bool, summary: str, filling: tuple | None,
                   deadline_fault: str | None) -> list[str]:
    """What the model has to correct about the damage as a whole."""
    out = []
    if d.kind == "none" and found.kind != "none":
        out.append(f'"damage" must not be "none": the diagnosis or the measured output shows that data is {_WORD[found.kind]} '
                   "already. Say what the change does not repair")
    kind = d.kind if d.kind != "none" else found.kind
    if kind == "none":
        return out
    if d.kind != "none" and not d.not_repaired.strip():
        out.append('"damage.not_repaired" must say what the change does not repair')
    if d.kind != "none" and not recovery_steps and not (d.recovery_unknown or "").strip():
        out.append('give a separate step with the phase "recovery", or say in "damage.recovery_unknown" why it is unknown how to recover')
    if promises_repair(summary, filling[0] if filling else None):
        out.append("the summary says that data comes back, but stopping the fault does not repair it")
    if deadline_fault:
        out.append(f"{deadline_fault}. Give a recovery deadline only if a record shows one, otherwise null")
    return out


def honest_summary(summary: str, stops: list[RemediationStepDraft], filling: tuple | None, deadline: str | None) -> str:
    """The summary without sentences that promise a repair or an unproven time limit. If nothing is left, what the steps that
    stop the fault do."""
    keep = [s for s in _sentences(summary) if not promises_repair(s, filling[0] if filling else None) and not unsupported_limit(s, deadline)]
    if keep:
        return " ".join(keep)
    own = [a for s in stops if not promises_repair(a := s.action.strip().rstrip("."), filling[0] if filling else None) and not unsupported_limit(a, deadline)]
    return ". ".join([*own, "This stops the fault. It does not repair data that is already affected."])


def assemble(d: DamageDraft | None, found: Found, *, harmless, deadline: str | None, recovery: list[tuple[int, bool]],
             filling: tuple | None, changes: bool) -> Damage:
    """The damage part of a finished recommendation. ``recovery``: number of each recovery step, and whether it repairs something
    or asks someone to (a step that only looks does not make the way to recover known)."""
    kind = d.kind if d and d.kind != "none" else found.kind
    if kind == "none":
        return Damage()

    def usable(text: str | None) -> str:
        t = (text or "").strip()
        return t if t and harmless([t]) and not promises_repair(t) and not unsupported_limit(t, deadline) else ""

    own = d is not None and d.kind != "none"
    said = usable(d.not_repaired) if own else ""
    since = f" since {found.since}" if found.since else ""
    left = said or (f"{_NOT_REPAIRED[kind]}{since}." if changes else
                    f"No change is recommended yet. Even after the fault is stopped, data already written{since} may remain {_WORD[kind]}.")
    steps = [n for n, acts in recovery if acts]
    timeframe = None
    if filling and changes:
        gap, full, unit, name = filling
        timeframe = (f"If nothing is recovered, {name} holds its full {full} {unit} again {gap} {unit} after the change at the earliest, because "
                     "only new data fills the gap.")
    return Damage(
        kind=kind, what=(usable(d.what) if own else "") or found.what or "stated by the model", evidence_ids=found.evidence_ids,
        not_repaired=left, recovery="proposed" if steps else "unknown", recovery_steps=steps,
        recovery_unknown=None if steps else (usable(d.recovery_unknown) if own else "") or UNKNOWN,
        deadline=deadline, deadline_evidence=[d.deadline.evidence_id] if deadline and d and d.deadline else [],
        timeframe=timeframe, written_by="model" if said else "code")
