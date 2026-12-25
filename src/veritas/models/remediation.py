"""Remediation recommendation models. Every change is text for a human; Veritas applies nothing."""
from __future__ import annotations

from typing import Literal

from pydantic import Field, model_validator

from .common import _Strict

ComponentKind = Literal["repository", "file", "configuration", "infrastructure"]
Strategy = Literal["mitigate", "fix", "rollback", "escalate", "monitor", "investigate_further"]
Risk = Literal["low", "medium", "high"]
DamageKind = Literal["none", "lost", "duplicated", "corrupted", "unclear"]


class Damage(_Strict):
    """What the fault has already done to the data. Stopping the fault does not repair it."""
    kind: DamageKind = "none"
    what: str = ""
    evidence_ids: list[str] = []
    not_repaired: str = ""  # what the recommended change leaves as it is
    recovery: Literal["not_needed", "proposed", "unknown"] = "not_needed"
    recovery_steps: list[int] = []  # numbers of the steps that repair something, or ask someone to
    recovery_unknown: str | None = None  # why it is not known how to recover
    deadline: str | None = None  # only if a cited record shows one
    deadline_evidence: list[str] = []
    timeframe: str | None = None  # computed by code: when the data is complete again if nothing is recovered
    written_by: Literal["model", "code"] = "code"

    @model_validator(mode="after")
    def _says_what_stays_broken(self):
        if self.kind == "none":
            if self.recovery != "not_needed" or self.recovery_steps or self.deadline:
                raise ValueError("without damage there is nothing to recover")
            return self
        if not self.not_repaired or self.recovery == "not_needed":
            raise ValueError("damaged data needs a statement of what is not repaired, and a recovery or that it is unknown")
        if (self.recovery == "proposed") != bool(self.recovery_steps) or (self.recovery == "unknown") != bool(self.recovery_unknown):
            raise ValueError("a proposed recovery names its steps, an unknown one says why")
        if bool(self.deadline) != bool(self.deadline_evidence):
            raise ValueError("a recovery deadline needs the evidence that shows it")
        return self


class RemediationStep(_Strict):
    order: int = Field(ge=1)
    phase: Literal["immediate", "recovery", "durable"] = "immediate"  # stop the fault | repair the damage | prevent recurrence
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
    damage: Damage | None = None  # None: written before this was recorded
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
        if self.damage and not set(self.damage.recovery_steps) <= {s.order for s in self.steps if s.phase == "recovery"}:
            raise ValueError("a recovery is a step of its own, with the phase recovery")
        return self
