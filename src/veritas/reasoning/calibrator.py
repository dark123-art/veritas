"""Confidence from features, hard caps, bands and abstention (design section 4)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from ..models import Claim, ClaimStatus, ClaimType, DiagnosisDraft, FailureClass, Hypothesis, Observability, VerifierReport
from ..models import Evidence, SuspectVerdict
from ..validator import OUTSIDE_RUN, SKEW, ValidationReport, closure_of
from .link import check_link

WEIGHTS = {"citation_validity": 0.20, "chain_coverage": 0.15, "discrimination": 0.15, "verifier": 0.15,
           "temporal_precedence": 0.10, "source_independence": 0.10, "self_consistency": 0.10,
           "llm_stated": 0.05}
VERIFIER_SCORE = {"upheld": 1.0, "weakened": 0.4, "refuted": 0.0}
CAP_VERIFIER_WEAKENED = 0.60
CAP_CLOSE_MARGIN = 0.50
CAP_TEMPORAL = 0.60
CAP_SINGLE_SOURCE = 0.65
CAP_AUTHOR_ONLY = 0.50
CAP_UNKNOWN_CLASS = 0.40
CAP_NOT_OBSERVABLE = 0.60
CAP_LINK = 0.60
CAP_UNEXPLAINED = 0.60
CAP_UNEXPLAINED_ALERTING = 0.40
CAP_INJECTION = 0.50
CAP_SUSPECT_FAILED = 0.30  # below the limit for naming a cause
CAP_SUSPECT_UNTESTED = 0.55


# what each cap or reason to abstain means, for the people who read the package
PLAIN = {
    "verifier_unavailable": "the diagnosis could not be checked by the verifier",
    "verifier_weakened": "the verifier found a gap in the diagnosis",
    "top2_margin_below_0.15": "two explanations are almost equally likely",
    "temporal_precedence_not_verified": "it could not be confirmed that the cause came before the effect",
    "event_outside_run": "an event that is said to have happened during a run is dated outside it",
    "suspect_failed_its_tests": "the recorded data speaks against the suspected cause",
    "suspect_not_tested": "the suspected cause could not be tested against the recorded data",
    "change_not_linked_to_failure": "no cited record connects the change to the failure",
    "single_tool_chain": "all evidence comes from one source",
    "author_asserted_only": "the cause rests only on what a person wrote",
    "unknown_class_top": "the most likely explanation is that the cause is unknown",
    "critical_probe_not_observable": "a check that matters for this diagnosis could not read its source",
    "unexplained_alerting_symptom": "the diagnosis does not explain the alert itself",
    "unexplained_symptoms": "the diagnosis does not explain every symptom",
    "injection_flags_not_cleared": "a cited record contains text that tries to steer the investigation",
    "abstain:root_cause_invalid_after_repair": "the proposed root cause could not be backed by exact evidence, also after one correction",
    "abstain:no_root_cause_claim": "the evidence does not support a specific root cause",
    "abstain:verifier_refuted_and_disputed_after_rediagnosis": "the verifier refuted the root cause, also after a second diagnosis",
    "abstain:role_failure": "a reasoning step gave no usable answer",
}


def plain(code: str) -> str:
    return PLAIN.get(code, code.replace("_", " "))


def band_of(conf: float) -> str:
    return "high" if conf >= 0.80 else "medium" if conf >= 0.60 else "low" if conf >= 0.40 else "abstain"


def identity_map(raw: float) -> float:
    """Placeholder for the isotonic map until it is fitted on benchmark runs."""
    return raw


@dataclass
class Calibration:
    confidence: float
    band: str
    features: dict[str, float]
    caps_applied: list[str] = field(default_factory=list)
    abstain: bool = False
    abstain_reason: str | None = None
    competing: list[str] = field(default_factory=list)
    extra_missing: list[str] = field(default_factory=list)
    raw: float = 0.0


def calibrate(*, draft: DiagnosisDraft, report: ValidationReport, hyps: list[Hypothesis],
              verifier: VerifierReport | None, injection_cleared: set[str], evidence: dict[str, Evidence],
              onset: datetime, root_invalid: bool, disputed: bool,
              not_observable_probes: list[str], entity: str, calibration_map=identity_map,
              suspect: SuspectVerdict | None = None) -> Calibration:
    claims = {c.id: c for c in report.claims}
    root = draft.root_cause_claim_id
    caps: list[tuple[str, float]] = []
    extra: list[str] = []
    hard: str | None = None
    if root_invalid or root is None or root not in claims:
        hard = "root_cause_invalid_after_repair" if root_invalid else "no_root_cause_claim"
    if disputed:
        hard = hard or "verifier_refuted_and_disputed_after_rediagnosis"
    if hard is not None:
        return Calibration(0.0, "abstain", {}, [f"abstain:{hard}"], True, plain(f"abstain:{hard}"), [], [])

    res = report.results
    chain_ids = [i for i in draft.causal_chain if i in claims] or [root]
    closure = closure_of(root, report.claims)
    links = [claims[i] for i in closure if claims[i].type is ClaimType.CAUSAL_LINK]

    def non_author_found(c: Claim) -> bool:
        return any(r.stance == "supports" and not evidence[r.evidence_id].author_asserted
                   and evidence[r.evidence_id].observability is Observability.FOUND
                   for r in c.refs if r.evidence_id in evidence)

    cv = sum(1.0 if claims[i].status is ClaimStatus.VALID else 0.5 for i in chain_ids) / len(chain_ids)
    cc = sum(non_author_found(l) for l in links) / len(links) if links else 0.0
    times = [res[i].time for i in closure if res[i].time is not None]
    tp = float(bool(links) and all(res[l.id].temporal_verified for l in links) and bool(times)
               and min(times) <= onset + SKEW)
    si = min(len(res[root].tools), 3) / 3
    sel = next((c.hypothesis_id for c in [claims[root]] if c.hypothesis_id), None)
    ranked = sorted(hyps, key=lambda h: -h.posterior)
    sel = sel or (ranked[0].id if ranked else None)
    nro = [w.hypothesis_id for w in verifier.why_not if not w.ruled_out] if verifier else []
    disc = 1.0 - max((h.posterior for h in hyps if h.id in nro and h.id != sel), default=0.0)
    vf = VERIFIER_SCORE[verifier.verdict] if verifier else VERIFIER_SCORE["weakened"]
    feats = {"citation_validity": cv, "chain_coverage": cc, "discrimination": disc, "verifier": vf,
             "temporal_precedence": tp, "source_independence": si, "llm_stated": draft.stated_probability}
    # self_consistency (k=3 diagnoses) is not sampled yet: drop it and renormalise the other weights.
    w = {k: WEIGHTS[k] for k in feats}
    raw = sum(w[k] * feats[k] for k in feats) / sum(w.values())
    conf = calibration_map(raw)

    if verifier is None:
        caps.append(("verifier_unavailable", CAP_VERIFIER_WEAKENED))
    elif verifier.verdict == "weakened":
        caps.append(("verifier_weakened", CAP_VERIFIER_WEAKENED))
    if len(ranked) >= 2 and ranked[0].posterior - ranked[1].posterior < 0.15:
        caps.append(("top2_margin_below_0.15", CAP_CLOSE_MARGIN))
    if tp < 1.0:
        caps.append(("temporal_precedence_not_verified", CAP_TEMPORAL))
    outside = list(dict.fromkeys(w.removeprefix(OUTSIDE_RUN) for i in sorted(closure) for w in res[i].weak_reasons
                                 if w.startswith(OUTSIDE_RUN)))
    if outside:
        caps.append(("event_outside_run", CAP_TEMPORAL))
        extra += [f"The timing does not fit: {w}" for w in outside]
    if suspect and suspect.result != "passed":
        caps.append(("suspect_failed_its_tests", CAP_SUSPECT_FAILED) if suspect.result == "failed" else
                    ("suspect_not_tested", CAP_SUSPECT_UNTESTED))
    link = check_link(root, report.claims, evidence, entity)
    # related jobs, or a measurement on the way, can connect a change to the failure as well as a record that names it
    if not link.shown and not (suspect and suspect.result == "passed" and suspect.connected):
        caps.append(("change_not_linked_to_failure", CAP_LINK))
        extra.append(link.missing(entity))
    if len(res[root].tools) <= 1:
        caps.append(("single_tool_chain", CAP_SINGLE_SOURCE))
    # that a change happened is what a person wrote; that it did this was measured, if related jobs or a measurement show it
    if "author_asserted_only" in res[root].weak_reasons and not (suspect and suspect.result == "passed" and suspect.connected):
        caps.append(("author_asserted_only", CAP_AUTHOR_ONLY))
    unknown = draft.failure_class is FailureClass.UNKNOWN or (ranked and ranked[0].failure_class is FailureClass.UNKNOWN)
    if unknown:
        caps.append(("unknown_class_top", CAP_UNKNOWN_CLASS))
    if not_observable_probes:
        caps.append(("critical_probe_not_observable", CAP_NOT_OBSERVABLE))
        extra += [f"the {p.replace('_', ' ')} check could not read its source" for p in not_observable_probes]
    uns = list(draft.unexplained_symptoms)
    if uns:
        alert = any(u.is_alerting_symptom for u in uns)
        caps.append(("unexplained_alerting_symptom" if alert else "unexplained_symptoms",
                     CAP_UNEXPLAINED_ALERTING if alert else CAP_UNEXPLAINED))
        extra += [f"unexplained symptom: {u.symptom}" for u in uns]
    flagged = {i for c in closure for i in (r.evidence_id for r in claims[c].refs)
               if i in evidence and evidence[i].injection_flags}
    if flagged - injection_cleared:
        caps.append(("injection_flags_not_cleared", CAP_INJECTION))

    for _, cap in caps:
        conf = min(conf, cap)
    competing = [h.id for h in ranked[:2]] if any(n == "top2_margin_below_0.15" for n, _ in caps) else []
    band = band_of(conf)
    abstain = band == "abstain" or bool(unknown)
    reason = None
    if abstain:
        reason = ("the most likely explanation is that the cause is unknown, so no root cause is asserted" if unknown
                  else "the suspected cause failed a test against the recorded data, so it is not asserted"
                  if suspect and suspect.result == "failed" else f"confidence {conf:.2f} is below 0.40, too low to assert a root cause")
        band = "abstain"
    return Calibration(conf, band, feats, [n for n, _ in caps], abstain, reason, competing, extra, raw)


def allowed_strategies(band: str) -> set[str] | None:
    """Remediation strategies a band allows; None = unrestricted."""
    if band == "abstain":
        return {"investigate_further", "escalate", "monitor"}
    if band == "low":
        return {"mitigate", "investigate_further", "escalate", "monitor"}
    return None
