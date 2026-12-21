"""Verifier, abstention and not-an-incident paths of the agent (scripted LLM, no live models)."""
import json

from agent_kit import five_hypotheses, ref, run_agent, triage_incident, why_not_all
from test_agent import REMOVE, no_root_diag, perm_diag, perm_script, perm_steps
from veritas.bench.scenarios import by_category


def refuting_verifier(prompt, n):
    return {"verdict": "refuted", "alternative_root_cause": "the removal was unrelated to the failure",
            "challenges": [{"kind": "mechanism", "claim_id": "C-003", "severity": "fatal",
                            "issue": "no evidence links the removal to the denied writes", "refs": [ref(prompt, REMOVE)]}],
            "why_not": why_not_all(prompt, "H-1", REMOVE)}


def test_refuted_diagnosis_gets_one_rediagnosis_then_abstains_if_disputed(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)
    script["verifier"] = refuting_verifier
    res, prov, *_ = run_agent("permissions_failure", script, tmp_path)
    assert prov.counts["diagnoser"] == 2 and prov.counts["verifier"] == 2  # exactly one re-diagnosis round
    assert "REVIEWER FEEDBACK" in prov.prompts("diagnoser")[1] and "REVIEWER FEEDBACK" not in prov.prompts("diagnoser")[0]
    d = res.diagnosis
    assert d.abstained and d.root_cause_claim_id is None and d.confidence == 0
    assert "verifier_refuted_and_disputed" in d.caps_applied[0] and d.missing_evidence
    assert d.verifier.verdict == "refuted"


def test_rediagnosis_that_satisfies_the_verifier_is_not_abstained(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)
    script["verifier"] = lambda p, n: refuting_verifier(p, n) if n == 0 else {
        "verdict": "upheld", "why_not": why_not_all(p, "H-1", REMOVE)}
    res, prov, *_ = run_agent("permissions_failure", script, tmp_path)
    assert not res.diagnosis.abstained and prov.counts["diagnoser"] == 2


def test_verifier_weakened_caps_the_package_and_limits_remediation(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)
    script["verifier"] = lambda p, n: {"verdict": "weakened", "why_not": why_not_all(p, "H-1", REMOVE),
                                       "challenges": [{"kind": "completeness", "severity": "major", "issue": "one table unexplained", "claim_id": None}]}
    res, *_ = run_agent("permissions_failure", script, tmp_path)
    d = res.diagnosis
    assert d.confidence <= 0.60 and "verifier_weakened" in d.caps_applied and not d.abstained
    assert d.confidence_band in ("medium", "low")
    if d.confidence_band == "low":
        assert res.remediation.strategy in ("mitigate", "investigate_further")


def test_verifier_cannot_refute_without_a_fatal_challenge(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)
    script["verifier"] = lambda p, n: {"verdict": "refuted", "why_not": why_not_all(p, "H-1", REMOVE)}
    res, prov, *_ = run_agent("permissions_failure", script, tmp_path)
    assert res.diagnosis.verifier.verdict == "weakened" and prov.counts["diagnoser"] == 1


def test_why_not_with_unvalidated_refutation_is_downgraded_to_not_ruled_out(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)

    def bad(prompt, n):
        w = why_not_all(prompt, "H-1", REMOVE)
        w[0]["refs"] = [{"evidence_id": "E-0999", "quote": "invented refutation"}]
        return {"verdict": "upheld", "why_not": w}

    script["verifier"] = bad
    res, *_ = run_agent("permissions_failure", script, tmp_path)
    alts = {w.hypothesis_id: w for w in res.diagnosis.verifier.why_not}
    assert alts["H-2"].ruled_out is False and len(alts) == 4
    assert res.diagnosis.verifier.verdict in ("upheld", "weakened")


def test_verifier_must_cover_every_alternative(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)
    script["verifier"] = lambda p, n: {"verdict": "upheld", "why_not": []}
    res, *_ = run_agent("permissions_failure", script, tmp_path)
    ws = res.diagnosis.verifier.why_not
    assert len(ws) == 4 and all(not w.ruled_out and "NOT RULED OUT" in w.text for w in ws)
    # alternatives sit at posterior 0.05 (< 0.15), so the verdict holds, but discrimination records the gap
    assert res.diagnosis.verifier.verdict == "upheld"
    assert abs(res.diagnosis.confidence_features["discrimination"] - 0.95) < 1e-6


def test_model_that_finds_no_root_cause_abstains_with_missing_evidence(tmp_path):
    sc = by_category("permissions_failure")
    res, prov, *_ = run_agent("permissions_failure", perm_script(sc, no_root_diag), tmp_path)
    d = res.diagnosis
    assert d.abstained and d.root_cause_claim_id is None and d.missing_evidence and prov.counts.get("verifier", 0) == 0


def test_not_an_incident_needs_cited_benign_explanation_and_upheld_verifier(tmp_path):
    def tri(prompt, n):
        return {"verdict": "not_incident", "severity": "none", "benign_explanations": [
            {"explanation": "recent runs of the pipeline completed normally", "status": "plausible",
             "refs": [ref(prompt, '"status": "success"', '"status": "success"')]}],
            "initial_class_priors": {"unknown": 1.0}, "rationale": "monitor noise"}

    script = {"triage": tri, "verifier": lambda p, n: {"verdict": "upheld", "why_not": []}}
    res, prov, *_ = run_agent("false_alarm", script, tmp_path)
    assert res.status == "NO_ACTION_NEEDED" and res.diagnosis.is_incident == "no"
    assert "hypothesis" not in prov.counts  # nothing was investigated


def test_not_incident_without_citations_is_investigated_anyway(tmp_path):
    def tri(prompt, n):
        return {"verdict": "not_incident", "benign_explanations": [{"explanation": "seasonality", "status": "plausible", "refs": []}],
                "initial_class_priors": {"unknown": 1.0}}

    script = {"triage": tri, "hypothesis": five_hypotheses,
              "step_selector": lambda p, n: {"action": "stop", "stop_reason": "nothing to probe"},
              "diagnoser": no_root_diag, "verifier": lambda p, n: {"verdict": "upheld"}}
    res, prov, *_ = run_agent("false_alarm", script, tmp_path)
    assert res.status == "PENDING_APPROVAL" and prov.counts["hypothesis"] == 1


def test_unobservable_evidence_cannot_back_a_posterior_update_or_claim(tmp_path):
    sc = by_category("missing_evidence")
    script = {"triage": triage_incident, "hypothesis": five_hypotheses,
              "step_selector": lambda p, n: {"action": "stop", "stop_reason": "x"}, "diagnoser": no_root_diag}
    res, *_ = run_agent("missing_evidence", script, tmp_path)
    assert res.diagnosis.abstained and res.diagnosis.missing_evidence
    assert res.status == "PENDING_APPROVAL"
