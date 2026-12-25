"""Light adversarial verifier (design 3.5): sees the ledger and evidence, never the diagnoser's reasoning."""
from __future__ import annotations

from typing import Callable

from ..core.budget import Budget
from ..core.evidence_store import EvidenceStore
from ..llm.client import LLMClient
from ..models import (Challenge, Claim, Evidence, Hypothesis, ProbeCall, VerifierDraft, VerifierReport, WhyNot)
from ..validator import ValidationReport, check_ref
from .common import call_json, evidence_blocks, render, template, untrusted
from .quotes import align_all, drop_malformed_refs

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


def verify(client: LLMClient, *, claims: list[Claim], root: str | None, chain: list[str],
           report: ValidationReport, hyps: list[Hypothesis], selected_hypothesis: str | None,
           evidence: list[Evidence], store: EvidenceStore, run_id: str, catalog: list[dict],
           inventory: list[str], budget: Budget,
           run_probes: Callable[[list[ProbeCall]], list[str]] | None = None
           ) -> tuple[VerifierReport, set[str], list[str]]:
    """Returns (report, evidence ids whose injection flags the verifier cleared, injection notes)."""
    def ask(evs: list[Evidence], k: int) -> VerifierDraft:
        user = render(template("verifier"), ledger_json=untrusted(_ledger(claims, root, chain), "claim_ledger"),
                      validator_report=untrusted(report.to_prompt_dict(), "validator"),
                      hypotheses_json=[{"id": h.id, "class": h.failure_class.value, "statement": h.statement,
                                        "posterior": round(h.posterior, 4)} for h in hyps],
                      evidence_blocks=evidence_blocks(evs), probe_catalog=catalog,
                      inventory=untrusted(sorted(inventory), "inventory"), k=str(k))
        d = call_json(client, "verifier", user, VerifierDraft, budget=budget,
                      prepare=lambda raw: drop_malformed_refs(raw, "challenges", "why_not"))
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
        ok = w.ruled_out and w.refs and all(check_ref(r, store, run_id).ok for r in w.refs)
        if w.ruled_out and not ok:
            w = w.model_copy(update={"ruled_out": False, "text": w.text + " [downgraded: refuting citations failed validation]"})
        why[w.hypothesis_id] = w
    for hid in others:  # every alternative gets a "why not"
        why.setdefault(hid, WhyNot(hypothesis_id=hid, text=f"Why not {hid}: NOT RULED OUT (verifier gave no argument)",
                                   ruled_out=False, evidence_needed="evidence that decides between this hypothesis and the leader"))
    chs = []
    for c in d.challenges:
        refs = [r for r in c.refs if check_ref(r, store, run_id).ok]
        chs.append(c.model_copy(update={"refs": refs}))
    s = client.role_settings("verifier")
    verdict = compute_verdict(chs, list(why.values()), post, d.verdict)
    rep = VerifierReport(verdict=verdict, challenges=chs, unexplained_symptoms=d.unexplained_symptoms,
                         why_not=[why[h] for h in others], extra_evidence_ids=extra,
                         alternative_root_cause=d.alternative_root_cause, model_id=s["model"], seed=s["seed"])
    return rep, set(d.injection_cleared), d.injection_notes
