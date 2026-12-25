"""Hypothesis generation (design 3.2) and posterior bookkeeping."""
from __future__ import annotations

from ..core.budget import Budget
from ..core.evidence_store import EvidenceStore
from ..llm.client import LLMClient
from ..models import Evidence, FailureClass, Hypothesis, HypothesisSet, ProbeRequest, StepDecision, TriageResult
from ..validator import check_ref
from .common import call_json, evidence_blocks, render, reviewer_lead, template, untrusted
from .quotes import align_all


def _check_factory(catalog_names: set[str]):
    def check(hs: HypothesisSet) -> list[str]:
        errs = []
        hy = hs.hypotheses
        if not 4 <= len(hy) <= 7:
            errs.append(f"need 4-7 hypotheses, got {len(hy)}")
        if len({h.id for h in hy}) != len(hy):
            errs.append("hypothesis ids must be unique")
        faults = [h for h in hy if h.kind == "fault"]
        if sum(h.kind == "benign" for h in hy) > 1:
            errs.append('at most one hypothesis may have kind "benign"')
        if sum(h.failure_class is FailureClass.UNKNOWN for h in faults) != 1:
            errs.append('exactly one "fault" hypothesis must have failure_class "unknown" (the catch-all)')
        if len({h.failure_class for h in faults}) < 3:
            errs.append('"fault" hypotheses must cover at least 3 distinct failure classes')
        for h in hy:
            for p in h.discriminating_probes:
                if p.get("probe") not in catalog_names:
                    errs.append(f"{h.id}: probe {p.get('probe')!r} is not in the catalog")
        return errs
    return check


def generate(client: LLMClient, triage_res: TriageResult, evidence: list[Evidence], inventory: list[str],
             catalog: list[dict], budget: Budget, lead: dict | None = None, suspects: str = "") -> list[Hypothesis]:
    user = render(template("hypothesis"), reviewer_lead=reviewer_lead(lead), triage_json=untrusted(triage_res.model_dump(mode="json"), "triage"),
                  evidence_blocks=evidence_blocks(evidence), inventory=untrusted(sorted(inventory), "inventory"), probe_catalog=catalog, suspect_tests=suspects)
    hs = call_json(client, "hypothesis", user, HypothesisSet, budget=budget,
                   check=_check_factory({c["name"] for c in catalog}))
    total = sum(h.prior for h in hs.hypotheses) or 1.0
    out = []
    for h in hs.hypotheses:
        prior = h.prior / total
        probes = [ProbeRequest(probe=p["probe"], params=p.get("params", {}),
                               expected_by_hypothesis=p.get("expected_by_hypothesis", {}))
                  for p in h.discriminating_probes]
        out.append(Hypothesis(id=h.id, kind=h.kind,
                              failure_class=FailureClass.UNKNOWN if h.kind == "benign" else h.failure_class,
                              statement=h.statement,
                              mechanism=h.mechanism, predicted_if_true=h.predicted_if_true,
                              refuted_if=h.refuted_if, discriminating_probes=probes,
                              prior=prior, posterior=prior))
    return ensure_benign(out, {c["name"] for c in catalog})


BENIGN_PRIOR = 0.05
BENIGN_PROBES = ("run_history", "volume_vs_baseline", "error_cluster", "change_timeline")


def ensure_benign(hyps: list[Hypothesis], catalog_names: set[str]) -> list[Hypothesis]:
    """A "the signal is wrong or benign" hypothesis always exists. If the model left it out, add a generic one
    (no incident specifics) and renormalise. It is tested like any other, and only a verified, cited benign
    explanation can end the run as NO_ACTION_NEEDED (the orchestrator's benign path)."""
    if any(h.kind == "benign" for h in hyps):
        return hyps
    used = {int(h.id.split("-")[1]) for h in hyps}
    n = next(i for i in range(1, len(used) + 2) if i not in used)
    probes = [ProbeRequest(probe=p, params={}) for p in BENIGN_PROBES if p in catalog_names]
    benign = Hypothesis(
        id=f"H-{n}", kind="benign", failure_class=FailureClass.UNKNOWN,
        statement="The signal is wrong or benign: a monitor or measurement fault, normal variation, a planned event, or a "
                  "brief disturbance that the system already recovered from explains it, so no incident action is needed.",
        mechanism="the alerting measurement departs from normal because of how it is measured, an expected event, or a "
                  "delay or retry that ended by itself, not because anything failed",
        predicted_if_true=["the observed values sit inside the entity's own history for comparable runs",
                           "every run around the signal finished successfully with its normal output"],
        refuted_if=["a run failed, or its output is missing, incomplete or wrong", "the disturbance is still going on"],
        discriminating_probes=probes, prior=BENIGN_PRIOR, posterior=BENIGN_PRIOR)
    scaled = [h.model_copy(update={"prior": h.prior * (1 - BENIGN_PRIOR), "posterior": h.posterior * (1 - BENIGN_PRIOR)})
              for h in hyps]
    return [*scaled, benign]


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
        u = u.model_copy(update={"refs": align_all(u.refs, store, run_id)})
        if not u.refs:
            rejected.append({"hypothesis_id": u.hypothesis_id, "reason": "update cites no evidence"})
            continue
        checks = [check_ref(r, store, run_id) for r in u.refs]
        bad = [c.error for c in checks if not c.ok]
        if bad:
            rejected.append({"hypothesis_id": u.hypothesis_id, "posterior": u.posterior, "reason": bad[0],
                             "refs": [r.model_dump() for r in u.refs]})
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
