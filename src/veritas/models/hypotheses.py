"""Hypothesis models (design section 2)."""
from __future__ import annotations

from typing import Literal

from pydantic import Field

from .common import FailureClass, _Frozen, _Strict


class ProbeRequest(_Frozen):
    probe: str
    params: dict
    expected_by_hypothesis: dict[str, str] = {}  # H-id -> predicted outcome


class Hypothesis(_Strict):
    id: str = Field(pattern=r"^H-\d+$")
    failure_class: FailureClass
    statement: str
    mechanism: str  # cause -> how it yields the symptom
    predicted_if_true: list[str] = Field(min_length=1)
    refuted_if: list[str] = Field(min_length=1)
    discriminating_probes: list[ProbeRequest] = []
    prior: float = Field(ge=0, le=1)
    posterior: float = Field(ge=0, le=1)
    supporting_claims: list[str] = []
    refuting_claims: list[str] = []
    status: Literal["open", "supported", "refuted", "inconclusive"] = "open"
    kind: Literal["fault", "benign"] = "fault"  # "benign" = the signal is wrong or benign, so no incident action
