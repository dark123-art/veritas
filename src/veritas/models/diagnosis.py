"""Verification and diagnosis models (design section 2)."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from .claims import EvidenceRef
from .common import FailureClass, _Frozen, _Strict


class WhyNot(_Frozen):
    hypothesis_id: str
    text: str  # "Why not X: ..."
    refs: list[EvidenceRef] = []
    ruled_out: bool  # False => "NOT RULED OUT"
    evidence_needed: str | None = None


class Challenge(_Frozen):
    kind: Literal[
        "support", "temporal", "mechanism", "completeness", "depth", "counterfactual", "injection"
    ]
    claim_id: str | None = None
    issue: str
    severity: Literal["fatal", "major", "minor"]
    refs: list[EvidenceRef] = []


class VerifierReport(_Frozen):
    verdict: Literal["upheld", "weakened", "refuted"]
    challenges: list[Challenge]
    unexplained_symptoms: list[str]
    why_not: list[WhyNot]
    extra_evidence_ids: list[str] = []
    alternative_root_cause: str | None = None
    model_id: str
    seed: int


class Diagnosis(_Strict):
    is_incident: Literal["yes", "no", "uncertain"]
    severity: Literal["sev1", "sev2", "sev3", "sev4", "none"]
    failure_class: FailureClass
    root_cause_claim_id: str | None
    causal_chain: list[str] = []  # claim ids, earliest cause -> alerting symptom
    contributing_claim_ids: list[str] = []
    confidence: float = Field(ge=0, le=1)  # calibrated, set by code
    confidence_band: Literal["high", "medium", "low", "abstain"]
    confidence_features: dict[str, float]
    caps_applied: list[str] = []  # which abstention rules fired
    abstained: bool
    abstention_reason: str | None = None
    missing_evidence: list[str] = []
    ranked_hypotheses: list[tuple[str, float]] = []  # (H-id, posterior)
    alternatives: list[WhyNot] = []
    verifier: VerifierReport | None = None

    @model_validator(mode="after")
    def _consistency(self):
        if self.abstained:
            if self.confidence_band != "abstain" or not self.abstention_reason:
                raise ValueError("abstained diagnosis needs band=abstain and a reason")
            if not self.missing_evidence:
                raise ValueError("abstention must list missing evidence")
        elif self.is_incident == "yes" and self.root_cause_claim_id is None:
            raise ValueError("non-abstained incident needs a root_cause_claim_id")
        if self.confidence_band in ("low", "abstain") and not self.missing_evidence:
            raise ValueError("weak evidence must be stated: fill missing_evidence")
        return self
