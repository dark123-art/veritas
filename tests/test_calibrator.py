from datetime import datetime, timezone

import pytest
from conftest import make_draft

from veritas.core.evidence_store import EvidenceStore
from veritas.models import (Challenge, Claim, DiagnosisDraft, FailureClass, Hypothesis, Observability, VerifierReport,
                            WhyNot)
from veritas.reasoning.calibrator import allowed_strategies, band_of, calibrate
from veritas.validator import validate_claims

ONSET = datetime(2026, 1, 1, 10, 30, tzinfo=timezone.utc)
AUDIT = '{"method": "SetIamPolicy", "resource": "job_a", "ts": "2026-01-01T09:00:00Z"}'
LOG = '{"ts": "2026-01-01T10:00:00Z", "message": "denied"}'


def C(id, type, text, refs, **kw):
    return Claim(id=id, type=type, text=text, refs=[{"evidence_id": e, "quote": q} for e, q in refs], **kw)


def hyp(i, cls, post):
    return Hypothesis(id=f"H-{i}", failure_class=cls, statement="s", mechanism="m", predicted_if_true=["a"],
                      refuted_if=["b"], prior=post, posterior=post)


def vr(verdict="upheld", why=()):
    return VerifierReport(verdict=verdict, challenges=[], unexplained_symptoms=[], model_id="m", seed=1,
                          why_not=list(why))


class Setup:
    def __init__(self, second_tool="logs.query", flags=(), author=False):
        self.store = EvidenceStore()
        self.store.append(make_draft(AUDIT, tool="audit.query", injection_flags=list(flags), author_asserted=author))
        self.store.append(make_draft(LOG, tool=second_tool))
        a, b = ("E-0000", '"ts": "2026-01-01T09:00:00Z"'), ("E-0001", '"ts": "2026-01-01T10:00:00Z"')
        self.claims = [C("C-001", "observation", "change at 2026-01-01T09:00:00Z", [a]),
                       C("C-002", "observation", "errors at 2026-01-01T10:00:00Z", [b]),
                       C("C-003", "causal_link", "change explains errors", [a, b], depends_on=["C-001", "C-002"]),
                       C("C-004", "root_cause", "the change is the cause", [a], depends_on=["C-003"], hypothesis_id="H-1")]
        self.report = validate_claims(self.claims, self.store, "run-1")
        self.evidence = {e.id: e for e in self.store.list()}

    def run(self, *, hyps=None, verifier="default", draft_over=None, **kw):
        d = DiagnosisDraft(claims=self.report.claims, causal_chain=["C-001", "C-003", "C-002"], root_cause_claim_id="C-004",
                           failure_class=FailureClass.AUTH_CONNECTIVITY, stated_probability=0.9, **(draft_over or {}))
        hyps = hyps or [hyp(1, FailureClass.AUTH_CONNECTIVITY, 0.8), hyp(2, FailureClass.PIPELINE, 0.1), hyp(3, FailureClass.UNKNOWN, 0.1)]
        v = vr() if verifier == "default" else verifier
        args = dict(draft=d, report=self.report, hyps=hyps, verifier=v, injection_cleared=set(), evidence=self.evidence,
                    onset=ONSET, root_invalid=False, disputed=False, not_observable_probes=[], entity="job_a")
        args.update(kw)
        return calibrate(**args)


def test_clean_run_is_high_confidence_and_uncapped():
    c = Setup().run()
    assert c.band == "high" and c.confidence >= 0.8 and c.caps_applied == [] and not c.abstain
    assert "self_consistency" not in c.features  # not sampled yet: weights renormalised, not faked


def test_bands():
    assert [band_of(x) for x in (0.9, 0.8, 0.79, 0.6, 0.59, 0.4, 0.39)] == ["high", "high", "medium", "medium", "low", "low", "abstain"]


def test_verifier_weakened_caps_at_060():
    c = Setup().run(verifier=vr("weakened"))
    assert c.confidence <= 0.60 and "verifier_weakened" in c.caps_applied


def test_close_top_two_posteriors_cap_and_list_competing():
    c = Setup().run(hyps=[hyp(1, FailureClass.AUTH_CONNECTIVITY, 0.45), hyp(2, FailureClass.PIPELINE, 0.40), hyp(3, FailureClass.UNKNOWN, 0.15)])
    assert c.confidence <= 0.50 and c.competing == ["H-1", "H-2"]


def test_single_tool_chain_caps_at_065():
    c = Setup(second_tool="audit.query").run()
    assert "single_tool_chain" in c.caps_applied and c.confidence <= 0.65


def test_unverified_temporal_precedence_caps_at_060():
    late = datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc)  # onset before the "cause"
    c = Setup().run(onset=late)
    assert "temporal_precedence_not_verified" in c.caps_applied and c.confidence <= 0.60


def test_unknown_top_class_caps_at_040_and_asserts_no_root_cause():
    c = Setup().run(hyps=[hyp(1, FailureClass.UNKNOWN, 0.8), hyp(2, FailureClass.PIPELINE, 0.2)])
    assert c.confidence <= 0.40 and c.abstain and c.band == "abstain" and "unknown" in c.abstain_reason


def test_not_observable_critical_probe_caps_and_lists_the_gap():
    c = Setup().run(not_observable_probes=["iam_change_events"])
    assert c.confidence <= 0.60 and c.extra_missing == ["the iam change events check could not read its source"]


def test_unexplained_symptoms_cap_060_or_040_when_alerting_symptom_missed():
    c1 = Setup().run(draft_over={"unexplained_symptoms": [{"symptom": "a second table", "is_alerting_symptom": False}]})
    c2 = Setup().run(draft_over={"unexplained_symptoms": [{"symptom": "the alert itself", "is_alerting_symptom": True}]})
    assert c1.confidence <= 0.60 and c2.confidence <= 0.40 and c2.band in ("low", "abstain")


def test_injection_flags_in_chain_need_explicit_verifier_clearance():
    s = Setup(flags=["override_instructions"])
    assert s.run().confidence <= 0.50 and "injection_flags_not_cleared" in s.run().caps_applied
    assert "injection_flags_not_cleared" not in s.run(injection_cleared={"E-0000"}).caps_applied


def test_hard_abstentions():
    s = Setup()
    for kw, why in ((dict(root_invalid=True), "root_cause_invalid_after_repair"),
                    (dict(disputed=True), "verifier_refuted_and_disputed_after_rediagnosis")):
        c = s.run(**kw)
        assert c.abstain and c.band == "abstain" and why in c.caps_applied[0]


def test_missing_verifier_is_treated_as_weakened():
    c = Setup().run(verifier=None)
    assert "verifier_unavailable" in c.caps_applied and c.confidence <= 0.60


def test_not_ruled_out_alternative_lowers_discrimination():
    why = [WhyNot(hypothesis_id="H-2", text="NOT RULED OUT", ruled_out=False)]
    hy = [hyp(1, FailureClass.AUTH_CONNECTIVITY, 0.7), hyp(2, FailureClass.PIPELINE, 0.2), hyp(3, FailureClass.UNKNOWN, 0.1)]
    assert Setup().run(hyps=hy, verifier=vr("weakened", why)).features["discrimination"] == pytest.approx(0.8)


def test_remediation_strategy_restrictions_by_band():
    assert allowed_strategies("high") is None and allowed_strategies("medium") is None
    assert allowed_strategies("low") == {"mitigate", "investigate_further", "escalate", "monitor"}  # the last three change nothing
    assert "fix" not in allowed_strategies("abstain") and "rollback" not in allowed_strategies("abstain")


def test_unproven_link_caps_at_060_and_is_listed_as_missing():
    c = Setup().run(entity="job_b")  # nothing cited names it
    assert "change_not_linked_to_failure" in c.caps_applied and c.confidence <= 0.60
    assert any("job_b" in m and "unproven" in m for m in c.extra_missing)


def test_a_suspect_that_failed_or_could_not_be_tested_caps_the_confidence():
    from veritas.models import SuspectVerdict
    c = Setup().run(suspect=SuspectVerdict(result="failed"))
    assert c.abstain and c.confidence <= 0.30 and "failed a test" in c.abstain_reason
    c = Setup().run(suspect=SuspectVerdict(result="untested"))
    assert c.band == "low" and c.confidence <= 0.55 and not c.abstain
    assert Setup().run(suspect=SuspectVerdict(result="passed")).caps_applied == Setup().run().caps_applied


def test_a_commit_as_the_only_citation_is_enough_when_related_jobs_confirm_its_effect():
    from veritas.models import SuspectVerdict
    rig = Setup(author=True)
    assert "author_asserted_only" in rig.run().caps_applied
    assert "author_asserted_only" in rig.run(suspect=SuspectVerdict(result="passed")).caps_applied
    assert "author_asserted_only" not in rig.run(suspect=SuspectVerdict(result="passed", connected=True)).caps_applied
