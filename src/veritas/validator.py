"""Deterministic citation validator (design section 1.3); rejects uncited root-cause claims.

No LLM and no fuzzy matching here. Each claim is checked, in order, for: evidence existence and
run provenance; verbatim quotes against the masked stored text; observability by claim type; entity
and number presence in the cited quotes; temporal order; structural rules for root causes.
Grades: VALID, WEAK (passes but thin) or INVALID (fails any check; dependents become INVALID).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from .core.evidence_store import EvidenceStore
from .models import Claim, ClaimStatus, ClaimType, Evidence, EvidenceRef, Observability

SKEW = timedelta(seconds=120)
ELLIPSIS = "…"

_TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?")
_NUM_RE = re.compile(r"(?<![A-Za-z_\-\d.])(\d+(?:[.,]\d+)*)(?![\d_])")
_RECORD_TIME = re.compile(r'"(?:ts|start_ts|first_seen)": "([^"]+)"')  # when a record happened, not what it refers to
_ONE_WORD = re.compile(r"[\W_]*(?:[A-Za-z]?[a-z]+|[A-Z]+)[\W_]*")  # not SetIamPolicy: that names something
_ID_RE = re.compile(r"\b[A-Z]-\d+\b")
_COULD_NOT = re.compile(r"^\s*(could not|couldn't|unable to|cannot|can't|was not able to)\s+observe\b", re.I)
_FOUND_TYPES = {ClaimType.OBSERVATION, ClaimType.CAUSAL_LINK, ClaimType.ROOT_CAUSE,
                ClaimType.TEMPORAL, ClaimType.IMPACT}


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip()


def quote_in(quote: str, content: str) -> bool:
    """True if every ``…``-separated fragment of quote occurs in content, in order, verbatim."""
    hay = normalize(content)
    pos = 0
    frags = [normalize(f) for f in quote.split(ELLIPSIS)]
    frags = [f for f in frags if f]
    if not frags:
        return False
    for f in frags:
        i = hay.find(f, pos)
        if i < 0:
            return False
        pos = i + len(f)
    return True


def cited_lines(quote: str, content: str) -> list[str]:
    """The lines of ``content`` that a verbatim quote covers; empty if it is not verbatim."""
    lines = [n for l in content.splitlines() if (n := normalize(l))]
    spans, pos = [], 0
    for l in lines:
        spans.append((pos, pos + len(l), l))
        pos += len(l) + 1
    hay, pos, out = " ".join(lines), 0, {}
    for frag in filter(None, (normalize(f) for f in quote.split(ELLIPSIS))):
        i = hay.find(frag, pos)
        if i < 0:
            return []
        pos = i + len(frag)
        out.update({a: l for a, b, l in spans if a < pos and b > i})
    return [out[a] for a in sorted(out)]


def record_time(quote: str, ev: Evidence) -> datetime | None:
    """When the quoted record happened, for a quote that leaves its time out."""
    times = []
    for line in cited_lines(quote, ev.content):
        for m in _RECORD_TIME.finditer(line):
            if (d := parse_timestamp(m.group(1))) is not None:
                times.append(d)
    return min(times) if times else ev.event_times[0] if len(ev.event_times) == 1 else None


def parse_timestamp(s: str) -> datetime | None:
    s = s.strip().replace(" ", "T", 1)
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        d = datetime.fromisoformat(s)
    except ValueError:
        return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def timestamps_in(text: str) -> list[datetime]:
    return [d for m in _TS_RE.finditer(text) if (d := parse_timestamp(m.group(0))) is not None]


@dataclass
class RefCheck:
    ok: bool
    error: str | None = None
    evidence: Evidence | None = None


def check_ref(ref: EvidenceRef, store: EvidenceStore, run_id: str) -> RefCheck:
    """Checks 1 and 2: the evidence exists, belongs to this run, and the quote is verbatim."""
    if ref.evidence_id not in store:
        return RefCheck(False, f"{ref.evidence_id} does not exist in the evidence store")
    ev = store.get(ref.evidence_id)
    if ev.run_id != run_id:
        return RefCheck(False, f"{ref.evidence_id} belongs to run {ev.run_id!r}, not this run")
    if not quote_in(ref.quote, ev.content):
        return RefCheck(False, f"quote is not verbatim in {ref.evidence_id}: {ref.quote[:80]!r}", ev)
    return RefCheck(True, None, ev)


@dataclass
class ClaimResult:
    claim_id: str
    status: ClaimStatus = ClaimStatus.UNCHECKED
    errors: list[str] = field(default_factory=list)
    weak_reasons: list[str] = field(default_factory=list)
    time: datetime | None = None  # earliest timestamp in the claim's supporting quotes, else in the quoted records
    time_quoted: bool = False  # False: the time comes from the records, not from the quotes
    temporal_verified: bool | None = None  # None = not applicable / not determinable
    tools: frozenset[str] = frozenset()  # distinct tools behind the claim and its dependencies
    evidence_ids: frozenset[str] = frozenset()  # all supporting evidence in the dependency closure


@dataclass
class ValidationReport:
    claims: list[Claim]  # copies carrying status and validator_notes
    results: dict[str, ClaimResult]

    def status(self, claim_id: str) -> ClaimStatus:
        r = self.results.get(claim_id)
        return r.status if r else ClaimStatus.INVALID

    def errors(self) -> dict[str, list[str]]:
        return {k: v.errors for k, v in self.results.items() if v.status is ClaimStatus.INVALID}

    def to_prompt_dict(self) -> dict:
        return {k: {"status": v.status.value, "errors": v.errors, "weak_reasons": v.weak_reasons}
                for k, v in self.results.items()}


def _entity_pattern(name: str) -> re.Pattern[str]:
    return re.compile(r"(?<![\w.-])" + re.escape(name) + r"(?![\w-])", re.I)


def _numbers(text: str, inventory: frozenset[str] | None) -> tuple[list[datetime], list[str]]:
    """Timestamps and plain numbers in claim text; entity names and ids are masked out first."""
    t = text
    for name in sorted(inventory or (), key=len, reverse=True):
        t = _entity_pattern(name).sub(" ", t)
    t = _ID_RE.sub(" ", t)
    stamps = timestamps_in(t)
    t = _TS_RE.sub(" ", t)
    nums = [m.group(1).replace(",", "") for m in _NUM_RE.finditer(t)]
    return stamps, nums


def _quote_numbers(text: str) -> set[str]:
    t = _TS_RE.sub(" ", text)
    out = set()
    for m in re.finditer(r"(?<![A-Za-z_])(\d+(?:[.,]\d+)*)", t):
        out.add(m.group(1).replace(",", ""))
    return out


def _canon_num(n: str) -> str:
    return n.rstrip("0").rstrip(".") if "." in n else n


def validate_claims(claims: list[Claim], store: EvidenceStore, run_id: str, *,
                    inventory: frozenset[str] | None = None, skew: timedelta = SKEW) -> ValidationReport:
    by_id = {c.id: c for c in claims}
    results: dict[str, ClaimResult] = {c.id: ClaimResult(c.id) for c in claims}
    order: list[str] = []
    state: dict[str, int] = {}  # 1 visiting, 2 done

    def visit(cid: str) -> bool:
        """Depth-first order so dependencies are graded first; False on a cycle."""
        if state.get(cid) == 2:
            return True
        if state.get(cid) == 1:
            return False
        state[cid] = 1
        ok = True
        for d in by_id[cid].depends_on:
            if d in by_id and not visit(d):
                ok = False
        state[cid] = 2
        order.append(cid)
        if not ok:
            results[cid].errors.append("dependency cycle")
        return ok

    if len(by_id) != len(claims):
        seen: set[str] = set()
        for c in claims:
            if c.id in seen:
                results[c.id].errors.append("duplicate claim id")
            seen.add(c.id)
    for c in claims:
        if not visit(c.id):
            results[c.id].errors.append("dependency cycle")

    for cid in order:
        _grade(by_id[cid], by_id, results, store, run_id, inventory, skew)

    out = []
    for c in claims:
        r = results[c.id]
        out.append(c.model_copy(update={"status": r.status, "validator_notes": list(r.errors + r.weak_reasons)}))
    return ValidationReport(out, results)


def _grade(c: Claim, by_id: dict[str, Claim], results: dict[str, ClaimResult], store: EvidenceStore,
           run_id: str, inventory: frozenset[str] | None, skew: timedelta) -> None:
    r = results[c.id]
    err = r.errors
    evs: dict[str, Evidence] = {}
    supports: list[tuple[EvidenceRef, Evidence]] = []

    # 1-2: existence, provenance, verbatim quote
    for ref in c.refs:
        chk = check_ref(ref, store, run_id)
        if not chk.ok:
            err.append(chk.error or "bad reference")
        if chk.evidence is not None:
            evs[ref.evidence_id] = chk.evidence
            if chk.ok and _ONE_WORD.fullmatch(ref.quote):
                err.append(f"the quote {ref.quote[:40]!r} is a single word and shows nothing: quote the whole field or sentence")
            elif chk.ok and ref.stance == "supports":
                supports.append((ref, chk.evidence))
    if not any(ref.stance == "supports" for ref in c.refs):
        err.append("claim has no supporting reference")

    # 3: observability by claim type
    could_not = bool(_COULD_NOT.match(c.text))
    for ref, ev in supports:
        obs = ev.observability
        if could_not:
            if obs is not Observability.NOT_OBSERVABLE:
                err.append(f"'could not observe' claim cites {ev.id} which is {obs.value}")
        elif obs is Observability.NOT_OBSERVABLE:
            err.append(f"{ev.id} is not_observable: it can only support a 'could not observe' claim")
        elif c.type is ClaimType.NEGATIVE:
            if obs is not Observability.NOT_FOUND:
                err.append(f"negative claim needs not_found evidence, {ev.id} is {obs.value}")
        elif c.type in _FOUND_TYPES and obs is not Observability.FOUND:
            err.append(f"{c.type.value} claim needs found evidence, {ev.id} is {obs.value}")

    # 4: entities named in the claim must appear in a cited evidence
    if inventory:
        for name in inventory:
            if _entity_pattern(name).search(c.text):
                if not any(name.lower() in ev.content.lower() or name in ev.entities for ev in evs.values()):
                    err.append(f"entity {name!r} in claim text is absent from the cited evidence"
                               + _where(name, c, could_not, store, run_id))

    # 5: numbers and timestamps must appear in a cited quote
    stamps, nums = _numbers(c.text, inventory)
    quote_text = " ".join(ref.quote for ref in c.refs)
    q_stamps = timestamps_in(quote_text)
    q_nums = {_canon_num(n) for n in _quote_numbers(quote_text)}
    for s in stamps:
        if not any(abs(s - q) < timedelta(seconds=1) for q in q_stamps):
            err.append(f"timestamp {s.isoformat()} in claim text is not in a cited quote")
    for n in nums:
        if _canon_num(n) not in q_nums:
            err.append(f"number {n} in claim text is not in a cited quote")

    # dependencies
    for d in c.depends_on:
        if d not in by_id:
            err.append(f"depends_on unknown claim {d}")
        elif results[d].status is ClaimStatus.INVALID:
            err.append(f"depends on invalid claim {d}")

    sup_quotes = [ref.quote for ref, _ in supports]
    ts = [t for q in sup_quotes for t in timestamps_in(q)]
    r.time_quoted = bool(ts)
    r.time = min(ts) if ts else min((t for ref, ev in supports if (t := record_time(ref.quote, ev))), default=None)
    r.tools = frozenset(ev.tool for _, ev in supports) | frozenset(
        t for d in c.depends_on if d in results for t in results[d].tools)
    r.evidence_ids = frozenset(ev.id for _, ev in supports) | frozenset(
        e for d in c.depends_on if d in results for e in results[d].evidence_ids)

    # 6: temporal order
    if c.type in (ClaimType.CAUSAL_LINK, ClaimType.TEMPORAL):
        cause_t = effect_t = None
        quoted = True
        if len(c.depends_on) == 2 and all(d in results for d in c.depends_on):
            a, b = results[c.depends_on[0]], results[c.depends_on[1]]
            cause_t, effect_t, quoted = a.time, b.time, a.time_quoted and b.time_quoted
        elif c.type is ClaimType.TEMPORAL and len(c.refs) >= 2:
            ts_by_ref = [timestamps_in(ref.quote) for ref in c.refs[:2]]
            if all(ts_by_ref):
                cause_t, effect_t = min(ts_by_ref[0]), min(ts_by_ref[1])
        if cause_t is not None and effect_t is not None:
            if cause_t > effect_t + skew and not quoted:  # the claims do not state these times: unverified, not wrong
                r.temporal_verified = False
                r.weak_reasons.append("temporal_unverifiable")
            elif cause_t > effect_t + skew:
                err.append(f"cause time {cause_t.isoformat()} is after effect time {effect_t.isoformat()}")
            else:
                r.temporal_verified = True
        elif c.type is ClaimType.CAUSAL_LINK:
            r.temporal_verified = False
            r.weak_reasons.append("temporal_unverifiable")

    # 7: structural rules for root causes
    if c.type is ClaimType.ROOT_CAUSE:
        closure = _closure(c, by_id)
        links = [by_id[i] for i in closure if i in by_id and by_id[i].type is ClaimType.CAUSAL_LINK]
        if not links:
            err.append("root_cause must depend_on a chain containing at least one causal_link")
        independent = False
        for i in closure | {c.id}:
            if i not in by_id:
                continue
            for ref in by_id[i].refs:
                if ref.stance == "supports" and ref.evidence_id in store and store.get(ref.evidence_id).run_id == run_id:
                    ev = store.get(ref.evidence_id)
                    if not ev.author_asserted and ev.observability is Observability.FOUND:
                        independent = True
        if not independent:
            err.append("root_cause chain needs >=1 found evidence that is not author_asserted")

    if err:
        r.status = ClaimStatus.INVALID
        return

    # WEAK: thin support on claims that assert causation
    if c.type in (ClaimType.CAUSAL_LINK, ClaimType.ROOT_CAUSE):
        own = [ev for _, ev in supports]
        if own and all(ev.author_asserted for ev in own):
            r.weak_reasons.append("author_asserted_only")
        if len(r.tools) <= 1:
            r.weak_reasons.append("single_source")
    r.status = ClaimStatus.WEAK if [w for w in r.weak_reasons if w != "temporal_unverifiable"] else ClaimStatus.VALID


def _where(name: str, c: Claim, could_not: bool, store: EvidenceStore, run_id: str, limit: int = 5) -> str:
    """Repair hint only, never a pass: which evidence this kind of claim may cite contains ``name``."""
    need = (Observability.NOT_OBSERVABLE if could_not else
            Observability.NOT_FOUND if c.type is ClaimType.NEGATIVE else Observability.FOUND)
    ids = [ev.id for ev in store.list(run_id) if ev.observability is need and name.lower() in ev.content.lower()]
    if not ids:
        return "; no evidence this claim could cite contains it, so leave the name out"
    more = f" and {len(ids) - limit} more" if len(ids) > limit else ""
    return f"; it appears in {', '.join(ids[:limit])}{more}: also cite one that supports the claim, or leave the name out"


def _closure(c: Claim, by_id: dict[str, Claim]) -> set[str]:
    seen: set[str] = set()
    stack = list(c.depends_on)
    while stack:
        i = stack.pop()
        if i in seen or i not in by_id:
            continue
        seen.add(i)
        stack.extend(by_id[i].depends_on)
    return seen


def closure_of(claim_id: str, claims: list[Claim]) -> set[str]:
    by_id = {c.id: c for c in claims}
    return {claim_id} | (_closure(by_id[claim_id], by_id) if claim_id in by_id else set())
