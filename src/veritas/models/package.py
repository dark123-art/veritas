"""Run manifest and approval package models (design section 2)."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import model_validator

from .claims import Claim, ClaimStatus
from .common import _Frozen, _Strict
from .diagnosis import Diagnosis
from .evidence import Evidence
from .hypotheses import Hypothesis
from .remediation import Remediation


class RunManifest(_Frozen):
    run_id: str
    veritas_version: str
    git_sha: str
    models: dict[str, str]  # role -> exact model id
    prompt_sha256: dict[str, str]  # template name -> hash
    sampling: dict[str, dict]  # role -> {temperature, top_p, seed}
    config_sha256: str
    probe_versions: dict[str, str]
    calibration_version: str
    tool_mode: Literal["live", "replay"]
    started_at: datetime
    finished_at: datetime
    tool_calls: int
    tokens: dict[str, int]
    budget: dict[str, float]


class ApprovalPackage(_Strict):
    package_id: str
    created_at: datetime
    signal: dict  # normalized, redacted
    executive_summary: list[tuple[str, list[str]]]  # (sentence, [claim ids])
    diagnosis: Diagnosis
    remediation: Remediation | None
    claims: list[Claim]
    hypotheses: list[Hypothesis]
    evidence: list[Evidence]
    manifest: RunManifest
    status: Literal["PENDING_APPROVAL", "NO_ACTION_NEEDED", "APPROVED", "REJECTED"] = "PENDING_APPROVAL"
    content_sha256: str  # over all fields above status
    approver: str | None = None  # set only by veritas-approve CLI
    decided_at: datetime | None = None
    decision_note: str | None = None

    @model_validator(mode="after")
    def _integrity(self):
        ev = {e.id for e in self.evidence}
        cl = {c.id: c for c in self.claims}
        for c in self.claims:
            missing = {r.evidence_id for r in c.refs} - ev
            if missing:
                raise ValueError(f"{c.id} cites unknown evidence {missing}")
        for _, ids in self.executive_summary:
            if not ids or any(i not in cl or cl[i].status == ClaimStatus.INVALID for i in ids):
                raise ValueError("every summary sentence must cite valid claims")
        d = self.diagnosis
        if not d.abstained and d.root_cause_claim_id:
            rc = cl.get(d.root_cause_claim_id)
            if rc is None or rc.status not in (ClaimStatus.VALID, ClaimStatus.WEAK):
                raise ValueError("root cause claim failed citation validation")
        if self.approver is None and self.status in ("APPROVED", "REJECTED"):
            raise ValueError("decision requires a human approver")
        return self
