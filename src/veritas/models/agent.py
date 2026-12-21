"""LLM response schemas for the reasoning roles (design section 3). Extends, never replaces, the core models."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .claims import Claim, EvidenceRef
from .common import FailureClass
from .diagnosis import Challenge, WhyNot
from .hypotheses import Hypothesis
from .remediation import Remediation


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
    remediation: Remediation | None = None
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


__all__ = ["BenignExplanation", "TriageResult", "HypothesisDraft", "HypothesisSet", "PosteriorUpdate",
           "ProbeCall", "StepDecision", "UnexplainedSymptom", "DiagnosisDraft", "VerifierDraft", "Hypothesis"]
