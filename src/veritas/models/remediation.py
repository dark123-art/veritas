"""Remediation recommendation models. Every change is text for a human; Veritas applies nothing."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from .common import _Strict

ComponentKind = Literal["repository", "file", "configuration", "infrastructure"]
Strategy = Literal["mitigate", "fix", "rollback", "escalate", "monitor", "investigate_further"]
Risk = Literal["low", "medium", "high"]


class RemediationStep(_Strict):
    order: int = Field(ge=1)
    phase: Literal["immediate", "durable"] = "immediate"  # stop the bleeding | prevent recurrence
    component_kind: ComponentKind
    component: str = Field(min_length=1)  # the thing it would touch, named as the evidence names it
    repository: str | None = None  # None = not recorded in the evidence
    action: str = Field(min_length=1)  # human-readable intent
    proposed_change: str = Field(min_length=1)  # the change as text (diff, setting, command); never executed
    mutates: bool
    reversible: bool
    rollback: str | None = None
    verification: str = Field(min_length=1)  # read-only check that confirms success
    justification: str = ""
    claim_ids: list[str] = []  # validated claims that justify the step
    evidence_ids: list[str] = []  # set by code: the evidence behind those claims
    request_to: str | None = None  # who outside the team has to act; Veritas contacts nobody
    request: str | None = None  # what a person would ask them for
    notes: list[str] = []  # set by code

    @model_validator(mode="after")
    def _rollback_and_justification(self):
        if self.mutates and self.reversible and not self.rollback:
            raise ValueError("reversible mutating step needs a rollback")
        if self.mutates and not self.claim_ids:
            raise ValueError("a mutating step must cite the claims that justify it")
        return self


class AffectedComponent(_Strict):
    component: str
    relation: str  # how it is involved, e.g. "would be changed by step 1"


class Remediation(_Strict):
    summary: str
    addresses_claim_id: str | None  # the root-cause claim; None when no root cause is asserted
    strategy: Strategy
    steps: list[RemediationStep] = []
    preconditions: list[str] = []
    risk: Risk  # never below the floor code computes from the steps
    risks: list[str] = []
    data_loss_possible: Literal["unknown"] | bool
    affected_components: list[AffectedComponent] = []  # set by code from the steps and the recorded lineage
    alternatives_considered: list[str] = []
    missing_information: list[str] = []
    generated_by: Literal["model", "code"]
    notes: list[str] = []  # what code changed or dropped, and why
    requires_human_approval: Literal[True] = True
    executed_by_veritas: Literal[False] = False

    @model_validator(mode="after")
    def _uncertain_cause_changes_nothing(self):
        if any(s.mutates for s in self.steps) and (
                self.strategy == "investigate_further" or self.addresses_claim_id is None):
            raise ValueError("without an asserted root cause, or when investigating further, no step may change anything")
        return self
