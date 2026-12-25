"""LLM response schemas for the reasoning roles (design section 3). Extends, never replaces, the core models."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .claims import Claim, EvidenceRef
from .common import FailureClass
from .diagnosis import Challenge, WhyNot
from .hypotheses import Hypothesis
from .remediation import ComponentKind, DamageKind, Risk, Strategy


class _Resp(BaseModel):
    model_config = ConfigDict(extra="ignore")  # LLM chatter is dropped; typed fields are validated


class BenignExplanation(_Resp):
    explanation: str
    status: Literal["ruled_out", "plausible", "unchecked"]
    refs: list[EvidenceRef] = []


class TriageResult(_Resp):
    verdict: Literal["incident", "not_incident", "uncertain"]
    severity: Literal["sev1", "sev2", "sev3", "sev4", "none"] = "none"
    impact: dict[str, Any] = {}
    onset_time: str | None = None
    onset_refs: list[EvidenceRef] = []
    benign_explanations: list[BenignExplanation] = []
    initial_class_priors: dict[str, float] = {}
    rationale: str = ""
    missing_evidence: list[str] = []
    injection_notes: list[str] = []


class HypothesisDraft(_Resp):
    id: str = Field(pattern=r"^H-\d+$")
    failure_class: FailureClass
    statement: str
    mechanism: str
    predicted_if_true: list[str] = Field(min_length=1)
    refuted_if: list[str] = Field(min_length=1)
    discriminating_probes: list[dict] = []
    prior: float = Field(ge=0, le=1)
    kind: Literal["fault", "benign"] = "fault"  # "benign" = the signal is wrong or benign (design 3.2)


class HypothesisSet(_Resp):
    hypotheses: list[HypothesisDraft]
    injection_notes: list[str] = []


class PosteriorUpdate(_Resp):
    hypothesis_id: str
    refs: list[EvidenceRef] = []
    posterior: float = Field(ge=0, le=1)


class ProbeCall(_Resp):
    probe: str
    params: dict[str, Any] = {}
    expected_by_hypothesis: dict[str, str] = {}
    why_discriminating: str = ""


class StepDecision(_Resp):
    updates: list[PosteriorUpdate] = []
    action: Literal["probe", "stop"]
    probes: list[ProbeCall] = []
    stop_reason: str | None = None
    missing_evidence: list[str] = []
    injection_notes: list[str] = []


class UnexplainedSymptom(_Resp):
    symptom: str
    is_alerting_symptom: bool = False


class DiagnosisDraft(_Resp):
    claims: list[Claim]
    causal_chain: list[str] = []
    root_cause_claim_id: str | None = None
    failure_class: FailureClass = FailureClass.UNKNOWN
    unexplained_symptoms: list[UnexplainedSymptom] = []
    alternatives: list[WhyNot] = []
    stated_probability: float = Field(default=0.0, ge=0, le=1)
    missing_evidence: list[str] = []
    assumptions: list[str] = []
    injection_notes: list[str] = []


class VerifierDraft(_Resp):
    verdict: Literal["upheld", "weakened", "refuted"]
    challenges: list[Challenge] = []
    unexplained_symptoms: list[str] = []
    why_not: list[WhyNot] = []
    probe_requests: list[ProbeCall] = []
    alternative_root_cause: str | None = None
    injection_cleared: list[str] = []
    injection_notes: list[str] = []


class DeadlineDraft(_Resp):
    text: str = Field(min_length=1)
    evidence_id: str
    quote: str


class DamageDraft(_Resp):
    kind: DamageKind = "none"
    what: str = ""
    not_repaired: str = ""
    recovery_unknown: str | None = None
    deadline: DeadlineDraft | None = None


class RemediationStepDraft(_Resp):
    phase: Literal["immediate", "recovery", "durable"] = "immediate"
    component_kind: ComponentKind
    component: str = Field(min_length=1)
    repository: str | None = None
    action: str = Field(min_length=1)
    proposed_change: str = Field(min_length=1)
    mutates: bool
    reversible: bool
    rollback: str | None = None
    validation: str = Field(min_length=1)
    justification: str = Field(min_length=1)
    claim_ids: list[str] = []
    request_to: str | None = None
    request: str | None = None


class RemediationDraft(_Resp):
    summary: str = Field(min_length=1)
    strategy: Strategy
    steps: list[Any] = []  # parsed one by one (reasoning.remediation), so one bad step does not cost the rest
    damage: Any = None  # parsed on its own, so a malformed one does not cost the recommendation
    risk: Risk
    risks: list[str] = []
    data_loss_possible: Literal["unknown"] | bool = "unknown"
    preconditions: list[str] = []
    alternatives_considered: list[str] = []


class RemediationRetry(_Resp):
    """The corrected versions of the steps that code dropped."""
    steps: list[Any] = []


__all__ = ["BenignExplanation", "TriageResult", "HypothesisDraft", "HypothesisSet", "PosteriorUpdate",
           "ProbeCall", "StepDecision", "UnexplainedSymptom", "DiagnosisDraft", "VerifierDraft", "Hypothesis",
           "RemediationDraft", "RemediationRetry", "RemediationStepDraft"]
