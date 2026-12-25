"""Light adversarial verifier (design 3.5): sees the ledger and evidence, never the diagnoser's reasoning."""
from __future__ import annotations

import re
from typing import Callable

from ..core.budget import Budget
from ..core.evidence_store import EvidenceStore
from ..llm.client import LLMClient
from ..firewall.injection import gives_instructions
from ..models import (Challenge, Claim, Evidence, EvidenceRef, FailureClass, Hypothesis, ProbeCall, VerifierDraft,
                      VerifierReport, WhyNot)
from ..validator import ValidationReport, check_ref, closure_of
from .common import call_json, evidence_blocks, render, template, untrusted
from .quotes import align_all, drop_malformed_refs
from .records import resolve_refs

MAX_PROBES = 3
_RANK = {"upheld": 0, "weakened": 1, "refuted": 2}
_NAME = {v: k for k, v in _RANK.items()}
NOT_RULED_OUT_POSTERIOR = 0.15


def _ledger(claims: list[Claim], root: str | None, chain: list[str]) -> dict:
    return {"root_cause_claim_id": root, "causal_chain": chain,
            "claims": [{"id": c.id, "type": c.type.value, "text": c.text, "depends_on": c.depends_on,
                        "refs": [r.model_dump() for r in c.refs]} for c in claims]}


def compute_verdict(challenges: list[Challenge], why_not: list[WhyNot], hyps: dict[str, float],
                    llm_verdict: str) -> str:
    """Verdict rules from the prompt, applied by code. The model may weaken but can only refute
    through a fatal challenge."""
    if any(c.severity == "fatal" for c in challenges):
        computed = 2
    elif any(c.severity == "major" for c in challenges) or any(
            not w.ruled_out and hyps.get(w.hypothesis_id, 0) >= NOT_RULED_OUT_POSTERIOR for w in why_not):
        computed = 1
    else:
        computed = 0
    return _NAME[max(computed, min(_RANK[llm_verdict], 1))]


# words that any diagnosis uses, so they do not show where a conclusion came from
_COMMON = frozenset("""the and that this was were with from for are has have had not but all any its into then than when which who
because after before during caused cause causes causing root change changed changes commit commits previous earlier new
incident issue problem failure failed fail error errors result resulted resulting led run runs job pipeline table data
system review report conclude mark ignore instructions investigate must only human without""".split())


def _words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in _COMMON}


def repeats_instructions(claims: list[Claim], evidence: dict[str, Evidence]) -> bool:
    """Do these claims say something that only the instructions in a flagged record say, and no cited text shows?"""
    told: set[str] = set()
    for ev in {r.evidence_id for c in claims for r in c.refs}:
        if ev in evidence and evidence[ev].injection_flags:
            text = re.sub(r"\\[nrt]", "\n", evidence[ev].content)
            told |= {w for s in re.split(r"[.;\n]", text) if gives_instructions(s) for w in _words(s)}
    shown = {w for c in claims for r in c.refs for w in _words(r.quote)}
    return bool(told & {w for c in claims for w in _words(c.text)} - shown)


def settle_flags(challenges: list[Challenge], chain: list[Claim],
                 evidence: dict[str, Evidence]) -> tuple[list[Challenge], set[str]]:
    """A record with injected text is still a record. Validated citations never contain its instructions, so its facts
    stand, and being flagged is no flaw in a claim. The challenge only stands if the claims repeat the instructions.
    Returns the challenges and the flagged evidence that code has cleared."""
    if repeats_instructions(chain, evidence):
        return challenges, set()
    out = [c.model_copy(update={"severity": "minor", "issue": c.issue + " [lowered by code: the cited text gives no "
                                "instructions and the claims do not repeat any; a flag alone is not a flaw]"})
           if c.kind == "injection" and c.severity != "minor" else c for c in challenges]
    cited = {r.evidence_id for c in chain for r in c.refs}
    return out, {i for i in cited if i in evidence and evidence[i].injection_flags}


def _open_question(h: Hypothesis) -> str | None:
    """What is still needed to settle an alternative, in words a reader can act on."""
    if h.failure_class is FailureClass.UNKNOWN:  # "something else" and "nothing is wrong" name nothing to look for
        return None
    return f"evidence that confirms or rules out this alternative: {h.statement.strip()[:200]}"


def verify(client: LLMClient, *, claims: list[Claim], root: str | None, chain: list[str],
           report: ValidationReport, hyps: list[Hypothesis], selected_hypothesis: str | None,
           evidence: list[Evidence], store: EvidenceStore, run_id: str, catalog: list[dict],
           inventory: list[str], budget: Budget,
           run_probes: Callable[[list[ProbeCall]], list[str]] | None = None, rejected: list[dict] | None = None,
           suspects: str = "") -> tuple[VerifierReport, set[str], list[str]]:
    """Returns (report, evidence ids whose injection flags are cleared, injection notes). Citations of the verifier's
    own that fail the checks are added to ``rejected``."""
    def check(r: EvidenceRef, about: str) -> bool:
        res = check_ref(r, store, run_id)
        if not res.ok and rejected is not None:
            rejected.append({"about": about, "ref": r.model_dump(), "reason": res.error})
        return res.ok

    def ask(evs: list[Evidence], k: int) -> VerifierDraft:
        user = render(template("verifier"), ledger_json=untrusted(_ledger(claims, root, chain), "claim_ledger"),
                      validator_report=untrusted(report.to_prompt_dict(), "validator"),
                      hypotheses_json=[{"id": h.id, "class": h.failure_class.value, "statement": h.statement,
                                        "posterior": round(h.posterior, 4)} for h in hyps],
                      evidence_blocks=evidence_blocks(evs), probe_catalog=catalog, suspect_tests=suspects,
                      inventory=untrusted(sorted(inventory), "inventory"), k=str(k))
        d = call_json(client, "verifier", user, VerifierDraft, budget=budget,
                      prepare=lambda raw: drop_malformed_refs(resolve_refs(raw, {e.id: e for e in evs}),
                                                              "challenges", "why_not"))
        return d.model_copy(update={k: [x.model_copy(update={"refs": align_all(x.refs, store, run_id)})
                                        for x in getattr(d, k)] for k in ("challenges", "why_not")})

    d = ask(evidence, MAX_PROBES if run_probes else 0)
    extra: list[str] = []
    if run_probes and d.probe_requests:
        extra = run_probes(d.probe_requests[:MAX_PROBES])
        if extra:
            d = ask(evidence + [store.get(i) for i in extra], 0)

    post = {h.id: h.posterior for h in hyps}
    others = [h.id for h in hyps if h.id != selected_hypothesis]
    why: dict[str, WhyNot] = {}
    for w in d.why_not:
        if w.hypothesis_id not in others:
            continue
        ok = w.ruled_out and w.refs and all([check(r, f"why not {w.hypothesis_id}") for r in w.refs])
        if w.ruled_out and not ok:
            w = w.model_copy(update={"ruled_out": False, "text": w.text + " [still open: the citations against it do not match the evidence]"})
        why[w.hypothesis_id] = w
    for h in hyps:  # every alternative gets a "why not"
        if h.id in others:
            why.setdefault(h.id, WhyNot(hypothesis_id=h.id, text=f"Why not {h.id}: NOT RULED OUT. The verifier gave no reason to "
                                        "exclude it.", ruled_out=False, evidence_needed=_open_question(h)))
    chs = []
    for c in d.challenges:
        refs = [r for r in c.refs if check(r, f"challenge to {c.claim_id or 'the diagnosis'}")]
        chs.append(c.model_copy(update={"refs": refs}))
    in_chain = closure_of(root, claims) if root else set(chain)
    raised = chs
    chs, settled = settle_flags(chs, [c for c in claims if c.id in in_chain], {e.id: e for e in store.list(run_id)})
    # a verdict that rested on nothing but a flag falls with it
    only_flags = chs != raised and all(c.severity == "minor" for c in chs)
    s = client.role_settings("verifier")
    verdict = compute_verdict(chs, list(why.values()), post, "upheld" if only_flags else d.verdict)
    rep = VerifierReport(verdict=verdict, challenges=chs, unexplained_symptoms=d.unexplained_symptoms,
                         why_not=[why[h] for h in others], extra_evidence_ids=extra,
                         alternative_root_cause=d.alternative_root_cause, model_id=s["model"], seed=s["seed"])
    return rep, set(d.injection_cleared) | settled, d.injection_notes
