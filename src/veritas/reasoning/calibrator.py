"""Confidence from features, hard caps, bands and abstention (design section 4)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from ..models import Claim, ClaimStatus, ClaimType, DiagnosisDraft, FailureClass, Hypothesis, Observability, VerifierReport
from ..models import Evidence
from ..validator import SKEW, ValidationReport, closure_of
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
              not_observable_probes: list[str], entity: str, calibration_map=identity_map) -> Calibration:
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
        return Calibration(0.0, "abstain", {}, [f"abstain:{hard}"], True, hard.replace("_", " "), [], [])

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
    link = check_link(root, report.claims, evidence, entity)
    if not link.shown:
        caps.append(("change_not_linked_to_failure", CAP_LINK))
        extra.append(link.missing(entity))
    if len(res[root].tools) <= 1:
        caps.append(("single_tool_chain", CAP_SINGLE_SOURCE))
    if "author_asserted_only" in res[root].weak_reasons:
        caps.append(("author_asserted_only", CAP_AUTHOR_ONLY))
    unknown = draft.failure_class is FailureClass.UNKNOWN or (ranked and ranked[0].failure_class is FailureClass.UNKNOWN)
    if unknown:
        caps.append(("unknown_class_top", CAP_UNKNOWN_CLASS))
    if not_observable_probes:
        caps.append(("critical_probe_not_observable", CAP_NOT_OBSERVABLE))
        extra += [f"probe {p} was not observable" for p in not_observable_probes]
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
        reason = ("top hypothesis class is unknown: no specific root cause asserted" if unknown
                  else f"confidence {conf:.2f} below 0.40")
        band = "abstain"
    return Calibration(conf, band, feats, [n for n, _ in caps], abstain, reason, competing, extra, raw)


def allowed_strategies(band: str) -> set[str] | None:
    """Remediation strategies a band allows; None = unrestricted."""
    if band == "abstain":
        return {"investigate_further", "escalate", "monitor"}
    if band == "low":
        return {"mitigate", "investigate_further"}
    return None
