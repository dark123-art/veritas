"""Claim ledger models (design section 2)."""
from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import Field, model_validator

from .common import _Frozen, _Strict


class ClaimType(str, Enum):
    OBSERVATION = "observation"
    TEMPORAL = "temporal"
    NEGATIVE = "negative"
    CAUSAL_LINK = "causal_link"
    IMPACT = "impact"
    ROOT_CAUSE = "root_cause"


class ClaimStatus(str, Enum):
    UNCHECKED = "unchecked"
    VALID = "valid"
    WEAK = "weak"
    INVALID = "invalid"


class EvidenceRef(_Frozen):
    evidence_id: str = Field(pattern=r"^E-\d{4,}$")
    quote: str = Field(min_length=3, max_length=400)  # verbatim from Evidence.content
    stance: Literal["supports", "contradicts"] = "supports"


class Claim(_Strict):
    id: str = Field(pattern=r"^C-\d{3,}$")
    type: ClaimType
    text: str = Field(max_length=500)
    refs: list[EvidenceRef] = Field(min_length=1)
    depends_on: list[str] = []  # claim ids (causal_link: [cause, effect])
    hypothesis_id: str | None = None
    status: ClaimStatus = ClaimStatus.UNCHECKED  # set only by the validator
    validator_notes: list[str] = []

    @model_validator(mode="after")
    def _causal_needs_endpoints(self):
        if self.type == ClaimType.CAUSAL_LINK and len(self.depends_on) != 2:
            raise ValueError("causal_link must depend_on exactly [cause_claim, effect_claim]")
        return self
