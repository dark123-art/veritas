"""Hypothesis generation (design 3.2) and posterior bookkeeping."""
from __future__ import annotations

from ..core.budget import Budget
from ..core.evidence_store import EvidenceStore
from ..llm.client import LLMClient
from ..models import Evidence, FailureClass, Hypothesis, HypothesisSet, ProbeRequest, StepDecision, TriageResult
from ..validator import check_ref
from .common import call_json, evidence_blocks, render, template


def _check_factory(catalog_names: set[str]):
    def check(hs: HypothesisSet) -> list[str]:
        errs = []
        hy = hs.hypotheses
        if not 4 <= len(hy) <= 7:
            errs.append(f"need 4-7 hypotheses, got {len(hy)}")
        if len({h.id for h in hy}) != len(hy):
            errs.append("hypothesis ids must be unique")
        if sum(h.failure_class is FailureClass.UNKNOWN for h in hy) != 1:
            errs.append('exactly one hypothesis must have failure_class "unknown"')
        if len({h.failure_class for h in hy}) < 3:
            errs.append("hypotheses must cover at least 3 distinct failure classes")
        for h in hy:
            for p in h.discriminating_probes:
                if p.get("probe") not in catalog_names:
                    errs.append(f"{h.id}: probe {p.get('probe')!r} is not in the catalog")
        return errs
    return check


def generate(client: LLMClient, triage_res: TriageResult, evidence: list[Evidence], inventory: list[str],
             catalog: list[dict], budget: Budget) -> list[Hypothesis]:
    user = render(template("hypothesis"), triage_json=triage_res.model_dump(mode="json"),
                  evidence_blocks=evidence_blocks(evidence), inventory=sorted(inventory), probe_catalog=catalog)
    hs = call_json(client, "hypothesis", user, HypothesisSet, budget=budget,
                   check=_check_factory({c["name"] for c in catalog}))
    total = sum(h.prior for h in hs.hypotheses) or 1.0
    out = []
    for h in hs.hypotheses:
        prior = h.prior / total
        probes = [ProbeRequest(probe=p["probe"], params=p.get("params", {}),
                               expected_by_hypothesis=p.get("expected_by_hypothesis", {}))
                  for p in h.discriminating_probes]
        out.append(Hypothesis(id=h.id, failure_class=h.failure_class, statement=h.statement,
                              mechanism=h.mechanism, predicted_if_true=h.predicted_if_true,
                              refuted_if=h.refuted_if, discriminating_probes=probes,
                              prior=prior, posterior=prior))
    return out


def apply_updates(hyps: list[Hypothesis], decision: StepDecision, store: EvidenceStore,
                  run_id: str) -> tuple[list[Hypothesis], list[dict], list[dict]]:
    """Accept a posterior update only if it cites existing, same-run, verbatim-quoted evidence of
    which at least one item is observable; then renormalise. Returns (hyps, applied, rejected)."""
    from ..models import Observability
    by_id = {h.id: h for h in hyps}
    new = {h.id: h.posterior for h in hyps}
    applied, rejected = [], []
    for u in decision.updates:
        if u.hypothesis_id not in by_id:
            rejected.append({"hypothesis_id": u.hypothesis_id, "reason": "unknown hypothesis"})
            continue
        if not u.refs:
            rejected.append({"hypothesis_id": u.hypothesis_id, "reason": "update cites no evidence"})
            continue
        checks = [check_ref(r, store, run_id) for r in u.refs]
        bad = [c.error for c in checks if not c.ok]
        if bad:
            rejected.append({"hypothesis_id": u.hypothesis_id, "reason": bad[0]})
            continue
        if all(c.evidence.observability is Observability.NOT_OBSERVABLE for c in checks):  # type: ignore[union-attr]
            rejected.append({"hypothesis_id": u.hypothesis_id, "reason": "only not_observable evidence cited"})
            continue
        new[u.hypothesis_id] = u.posterior
        applied.append({"hypothesis_id": u.hypothesis_id, "posterior": u.posterior,
                        "evidence": [r.evidence_id for r in u.refs]})
    tot = sum(new.values()) or 1.0
    out = []
    for h in hyps:
        p = new[h.id] / tot
        status = h.status
        out.append(h.model_copy(update={"posterior": p, "status": status}))
    return out, applied, rejected
