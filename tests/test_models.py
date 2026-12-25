from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from veritas.models import (
    ApprovalPackage, Claim, ClaimStatus, ClaimType, Diagnosis, Evidence, EvidenceRef,
    FailureClass, Hypothesis, Remediation, RemediationStep, RunManifest,
)

from conftest import T0, make_draft

NOW = datetime(2026, 1, 1, 13, 0, tzinfo=timezone.utc)


def evidence(n=0):
    d = make_draft()
    return Evidence(id=f"E-{n:04d}", content_sha256="a" * 64, **d.model_dump())


def claim(cid="C-001", ctype=ClaimType.OBSERVATION, status=ClaimStatus.VALID, **kw):
    return Claim(
        id=cid, type=ctype, text="job failed", status=status,
        refs=[EvidenceRef(evidence_id="E-0000", quote="exit code 1")], **kw,
    )


def manifest():
    return RunManifest(
        run_id="run-1", veritas_version="0.1.0", git_sha="abc", models={"triage": "m"},
        prompt_sha256={}, sampling={}, config_sha256="c" * 64, probe_versions={},
        calibration_version="x", tool_mode="replay", started_at=T0, finished_at=NOW,
        tool_calls=0, tokens={}, budget={},
    )


def diagnosis(**kw):
    base = dict(
        is_incident="yes", severity="sev2", failure_class=FailureClass.PIPELINE,
        root_cause_claim_id="C-001", confidence=0.8, confidence_band="high",
        confidence_features={"f": 1.0}, abstained=False,
    )
    base.update(kw)
    return Diagnosis(**base)


def package(**kw):
    base = dict(
        package_id="P-1", created_at=NOW, signal={}, executive_summary=[("It failed.", ["C-001"])],
        diagnosis=diagnosis(), remediation=None, claims=[claim()], hypotheses=[],
        evidence=[evidence()], manifest=manifest(), content_sha256="d" * 64,
    )
    base.update(kw)
    return ApprovalPackage(**base)


def test_evidence_round_trip_json():
    e = evidence(7)
    assert Evidence.model_validate_json(e.model_dump_json()) == e
    assert e.id == "E-0007" and e.trust == "untrusted_data"


def test_evidence_is_frozen_and_forbids_extra():
    e = evidence()
    with pytest.raises(ValidationError):
        e.content = "tampered"
    with pytest.raises(ValidationError):
        Evidence(id="E-0001", content_sha256="a", bogus=1, **make_draft().model_dump())


@pytest.mark.parametrize("bad", ["E-1", "e-0001", "X-0001", "E-abc"])
def test_evidence_id_pattern(bad):
    with pytest.raises(ValidationError):
        Evidence(id=bad, content_sha256="a", **make_draft().model_dump())


def test_claim_round_trip_and_validations():
    c = claim()
    assert Claim.model_validate_json(c.model_dump_json()) == c
    with pytest.raises(ValidationError):
        Claim(id="C-1", type=ClaimType.OBSERVATION, text="x", refs=[])
    with pytest.raises(ValidationError):
        EvidenceRef(evidence_id="E-0001", quote="ab")


def test_causal_link_needs_two_dependencies():
    with pytest.raises(ValidationError):
        claim(ctype=ClaimType.CAUSAL_LINK, depends_on=["C-002"])
    assert claim(ctype=ClaimType.CAUSAL_LINK, depends_on=["C-002", "C-003"]).depends_on


def test_claim_assignment_is_validated():
    c = claim()
    with pytest.raises(ValidationError):
        c.status = "bogus"


def test_hypothesis_bounds_and_round_trip():
    h = Hypothesis(
        id="H-1", failure_class=FailureClass.DATA_QUALITY, statement="s", mechanism="m",
        predicted_if_true=["a"], refuted_if=["b"], prior=0.2, posterior=0.3,
    )
    assert Hypothesis.model_validate_json(h.model_dump_json()) == h
    with pytest.raises(ValidationError):
        Hypothesis(**{**h.model_dump(), "prior": 1.5})
    with pytest.raises(ValidationError):
        Hypothesis(**{**h.model_dump(), "refuted_if": []})


def test_diagnosis_requires_root_cause_when_incident():
    with pytest.raises(ValidationError):
        diagnosis(root_cause_claim_id=None)


def test_diagnosis_abstention_rules():
    ok = diagnosis(
        abstained=True, confidence_band="abstain", abstention_reason="weak",
        missing_evidence=["audit log"], root_cause_claim_id=None,
    )
    assert ok.abstained
    with pytest.raises(ValidationError):  # missing reason
        diagnosis(abstained=True, confidence_band="abstain", missing_evidence=["x"],
                  root_cause_claim_id=None)
    with pytest.raises(ValidationError):  # missing evidence list
        diagnosis(abstained=True, confidence_band="abstain", abstention_reason="r",
                  root_cause_claim_id=None)
    with pytest.raises(ValidationError):  # low band must say what's missing
        diagnosis(confidence_band="low")


def _step(**kw):
    return RemediationStep(**{**dict(order=1, component_kind="configuration", component="c", action="a",
                                     proposed_change="x: 1 -> 2", mutates=True, reversible=True, rollback="x: 2 -> 1",
                                     verification="read x", claim_ids=["C-001"]), **kw})


def _remediation(**kw):
    return Remediation(**{**dict(summary="s", addresses_claim_id="C-001", strategy="fix", risk="low",
                                 data_loss_possible=False, generated_by="model"), **kw})


def test_remediation_executed_by_veritas_is_unrepresentable():
    r = _remediation(steps=[_step()])
    assert r.executed_by_veritas is False and r.requires_human_approval is True
    for bad in ({"executed_by_veritas": True}, {"requires_human_approval": False}):
        with pytest.raises(ValidationError):
            _remediation(**bad)


def test_remediation_step_needs_rollback_claims_component_and_change_text():
    for bad in ({"rollback": None}, {"claim_ids": []}, {"component": ""}, {"proposed_change": ""}):
        with pytest.raises(ValidationError):
            _step(**bad)
    assert _step(reversible=False, rollback=None)
    assert _step(mutates=False, rollback=None, claim_ids=[])


def test_no_change_can_be_recommended_without_a_root_cause():
    for bad in ({"addresses_claim_id": None}, {"strategy": "investigate_further"}):
        with pytest.raises(ValidationError):
            _remediation(steps=[_step()], **bad)
    look = _step(mutates=False, rollback=None, claim_ids=[])
    assert _remediation(steps=[look], addresses_claim_id=None, strategy="investigate_further")


def test_manifest_round_trip():
    m = manifest()
    assert RunManifest.model_validate_json(m.model_dump_json()) == m


def test_package_round_trip_and_defaults():
    p = package()
    assert p.status == "PENDING_APPROVAL"
    assert ApprovalPackage.model_validate_json(p.model_dump_json()) == p


def test_package_rejects_unknown_evidence_citation():
    bad = Claim(id="C-001", type=ClaimType.OBSERVATION, text="x", status=ClaimStatus.VALID,
                refs=[EvidenceRef(evidence_id="E-0099", quote="exit code 1")])
    with pytest.raises(ValidationError, match="unknown evidence"):
        package(claims=[bad])


def test_package_rejects_invalid_claim_in_summary_and_root_cause():
    inv = claim(status=ClaimStatus.INVALID)
    with pytest.raises(ValidationError):
        package(claims=[inv])
    with pytest.raises(ValidationError):  # root cause claim missing from ledger
        package(claims=[claim("C-002")], executive_summary=[("s", ["C-002"])])


def test_package_decision_requires_approver():
    with pytest.raises(ValidationError, match="approver"):
        package(status="APPROVED")
    assert package(status="APPROVED", approver="alice").approver == "alice"
