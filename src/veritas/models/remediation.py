"""Remediation models (design section 2). Commands are text for a human, never executed."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from .common import _Strict


class RemediationStep(_Strict):
    order: int = Field(ge=1)
    action: str  # human-readable intent
    command_text: str | None = None  # shown to the human; never executed
    target: str  # resource it would touch
    mutates: bool
    reversible: bool
    rollback: str | None = None
    verification: str  # read-only check that confirms success
    needs_human_review: bool = False  # True for steps reshaped from free text: a human must define/confirm them
    note: str | None = None  # provenance, e.g. "coerced from free text"

    @model_validator(mode="after")
    def _rollback_required(self):
        if self.mutates and self.reversible and not self.rollback:
            raise ValueError("reversible mutating step needs a rollback")
        return self


class Remediation(_Strict):
    summary: str
    addresses_claim_id: str
    strategy: Literal["mitigate", "fix", "rollback", "escalate", "monitor", "investigate_further"]
    immediate: list[RemediationStep] = []  # stop the bleeding
    durable: list[RemediationStep] = []  # prevent recurrence
    preconditions: list[str] = []
    blast_radius: str
    risk: Literal["low", "medium", "high"]
    data_loss_possible: Literal["unknown"] | bool  # "unknown" when a step was coerced from free text
    owner_hint: str | None = None  # team/role, from evidence only
    alternatives_considered: list[str] = []
    requires_human_approval: Literal[True] = True
    executed_by_veritas: Literal[False] = False
