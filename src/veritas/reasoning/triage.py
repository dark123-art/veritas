"""Triage (design 3.1): is this a real incident, and which benign explanations apply?"""
from __future__ import annotations

from ..core.budget import Budget
from ..core.evidence_store import EvidenceStore
from ..llm.client import LLMClient
from ..models import Evidence, FailureClass, TriageResult
from ..validator import check_ref
from .common import call_json, evidence_blocks, render, template, untrusted
from .quotes import align_all
from .records import resolve_refs

_CLASSES = {c.value for c in FailureClass}


def _check(r: TriageResult) -> list[str]:
    bad = [k for k in r.initial_class_priors if k not in _CLASSES]
    return [f"unknown failure classes in priors: {bad}"] if bad else []


def triage(client: LLMClient, signal_json: dict, baseline: list[Evidence], store: EvidenceStore,
           run_id: str, budget: Budget, suspects: str = "") -> tuple[TriageResult, list[str]]:
    user = render(template("triage"), signal_json=untrusted(signal_json, "alert"), evidence_blocks=evidence_blocks(baseline),
                  suspect_tests=suspects)
    res = call_json(client, "triage", user, TriageResult, budget=budget, check=_check,
                    prepare=lambda raw: resolve_refs(raw, {e.id: e for e in baseline}))
    res = res.model_copy(update={"benign_explanations": [
        b.model_copy(update={"refs": align_all(b.refs, store, run_id)}) for b in res.benign_explanations]})
    notes: list[str] = []
    # code-enforced constraints
    if res.verdict == "not_incident":
        solid = [b for b in res.benign_explanations if b.status == "plausible" and b.refs
                 and all(check_ref(r, store, run_id).ok for r in b.refs)]
        if not solid:
            notes.append("not_incident downgraded to uncertain: no plausible benign explanation with valid citations")
            res = res.model_copy(update={"verdict": "uncertain"})
    pri = {k: v for k, v in res.initial_class_priors.items() if v > 0}
    if pri:
        pri.setdefault("unknown", 0.05)
        tot = sum(pri.values())
        res = res.model_copy(update={"initial_class_priors": {k: v / tot for k, v in pri.items()}})
    return res, notes
