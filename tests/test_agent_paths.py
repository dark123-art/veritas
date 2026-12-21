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
    assert alts["H-2"].ruled_out is False and len(alts) == 5
    assert res.diagnosis.verifier.verdict in ("upheld", "weakened")


def test_verifier_must_cover_every_alternative(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)
    script["verifier"] = lambda p, n: {"verdict": "upheld", "why_not": []}
    res, *_ = run_agent("permissions_failure", script, tmp_path)
    ws = res.diagnosis.verifier.why_not
    assert len(ws) == 5 and all(not w.ruled_out and "NOT RULED OUT" in w.text for w in ws)
    # alternatives sit at posterior 0.05 (< 0.15), so the verdict holds, but discrimination records the gap
    assert res.diagnosis.verifier.verdict == "upheld"
    assert abs(res.diagnosis.confidence_features["discrimination"] - 0.95) < 0.01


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


STRING_REM = {"summary": "s", "addresses_claim_id": "C-004", "strategy": "fix",
              "immediate": ["Grant the role back."], "durable": ["Review IAM changes.", "Alert on SetIamPolicy."],
              "preconditions": [], "blast_radius": "one dataset", "risk": "low", "data_loss_possible": False}


def _string_rem_diag(base):
    def diag(prompt, n):
        d = base(prompt, n)
        d["remediation"] = json.loads(json.dumps(STRING_REM))
        return d
    return diag


def test_coercion_reshapes_only_strings_with_conservative_flags(monkeypatch):
    from veritas.models import DiagnosisDraft
    from veritas.reasoning import diagnoser
    from veritas.reasoning.diagnoser import COERCED_NOTE, _prepare
    monkeypatch.setattr(diagnoser, "INCLUDE_REMEDIATION", True)  # the Level 2 path
    claim = {"id": "C-001", "type": "observation", "text": "t", "status": "valid",
             "refs": [{"evidence_id": "E-0001", "quote": "abc"}]}
    raw = {"claims": [claim], "failure_class": "unknown", "stated_probability": 0.9,
           "remediation": json.loads(json.dumps(STRING_REM))}
    notes: list[str] = []
    out = _prepare(raw, notes)
    # nothing outside remediation changes (except the validator-owned claim status being stripped, as before)
    assert out["claims"] == [{k: v for k, v in claim.items() if k != "status"}]
    assert {k: v for k, v in out.items() if k not in ("remediation", "claims")} == \
           {k: v for k, v in raw.items() if k not in ("remediation", "claims")}
    d = DiagnosisDraft.model_validate(out)
    steps = d.remediation.immediate + d.remediation.durable
    assert [s.order for s in d.remediation.durable] == [1, 2] and len(steps) == 3
    for s in steps:
        assert s.mutates and not s.reversible and s.needs_human_review and s.note == COERCED_NOTE
    assert d.remediation.data_loss_possible == "unknown"
    assert len(notes) == 2 and all(COERCED_NOTE in n for n in notes)
    # a model that already said data loss is possible keeps that; object steps are left alone
    raw2 = {"remediation": {**STRING_REM, "data_loss_possible": True,
                            "immediate": [{"order": 1, "action": "a", "target": "t", "mutates": False,
                                           "reversible": True, "verification": "v"}], "durable": []}}
    n2: list[str] = []
    r2 = _prepare(raw2, n2)["remediation"]
    assert n2 == [] and r2["data_loss_possible"] is True and r2["immediate"] == raw2["remediation"]["immediate"]


def test_string_remediation_is_repaired_logged_and_not_fatal(tmp_path, monkeypatch):
    from veritas.reasoning import diagnoser
    monkeypatch.setattr(diagnoser, "INCLUDE_REMEDIATION", True)  # the Level 2 path
    sc = by_category("permissions_failure")
    res, prov, *_ = run_agent("permissions_failure", perm_script(sc, _string_rem_diag(perm_diag)), tmp_path)
    assert not res.diagnosis.abstained and res.diagnosis.root_cause_claim_id == "C-004"
    assert prov.counts["diagnoser"] == 1  # reshaped by code: no extra model call
    step = res.remediation.immediate[0]
    assert step.note == "coerced from free text" and step.needs_human_review and step.mutates
    assert res.remediation.data_loss_possible == "unknown" and res.remediation.executed_by_veritas is False
    ev = [json.loads(l) for l in (tmp_path / "traces" / "inc-test.jsonl").read_text().splitlines()]
    fe = [e for e in ev if e["event"] == "format_error_repaired"]
    assert len(fe) == 1 and fe[0]["role"] == "diagnoser" and "free text" in fe[0]["repairs"][0]
    assert next(e for e in ev if e["event"] == "diagnosis")["format_repairs"] == fe[0]["repairs"]


def test_coerced_step_cannot_make_an_invalid_diagnosis_valid(tmp_path):
    sc = by_category("permissions_failure")

    def fabricate(base):
        def diag(prompt, n):
            d = base(prompt, n)
            d["claims"][3]["refs"] = [{"evidence_id": "E-0999", "quote": "role removed by the platform team"}]
            return d
        return diag

    plain, *_ = run_agent("permissions_failure", perm_script(sc, fabricate(perm_diag)), tmp_path / "a")
    coerced, prov, *_ = run_agent("permissions_failure",
                                  perm_script(sc, _string_rem_diag(fabricate(perm_diag))), tmp_path / "b")
    for r in (plain, coerced):
        assert r.diagnosis.abstained and r.diagnosis.root_cause_claim_id is None
        assert "C-004" not in {c.id for c in r.claims}
    a, b = plain.diagnosis, coerced.diagnosis
    assert (a.confidence, a.confidence_band, a.caps_applied, a.missing_evidence) == \
           (b.confidence, b.confidence_band, b.caps_applied, b.missing_evidence)
    assert [(c.id, c.status) for c in plain.claims] == [(c.id, c.status) for c in coerced.claims]
    assert prov.counts["diagnoser"] == 2  # the citation repair attempt still happened exactly once


# ---- Level 1 diagnoser: simplified output, root pointer derived in code ---------------------------------
def test_level1_ignores_model_remediation_and_model_root_pointer(tmp_path):
    sc = by_category("permissions_failure")

    def diag(prompt, n):
        d = perm_diag(prompt, n)
        d["remediation"] = {"risk": "Low", "addresses_claim_id": None, "immediate": ["x"]}  # would be a format error
        d["root_cause_claim_id"] = "C-001"  # wrong on purpose: code derives it from the root_cause-typed claim
        d["causal_chain"] = ["C-002"]
        return d

    res, prov, *_ = run_agent("permissions_failure", perm_script(sc, diag), tmp_path)
    assert prov.counts["diagnoser"] == 1 and res.remediation is None
    assert res.diagnosis.root_cause_claim_id == "C-004" and not res.diagnosis.abstained
    assert res.diagnosis.causal_chain == ["C-001", "C-002", "C-003"]  # dependencies first, derived from depends_on


def test_two_root_cause_claims_abstain_with_a_reason(tmp_path):
    sc = by_category("permissions_failure")

    def diag(prompt, n):
        d = perm_diag(prompt, n)
        d["claims"].append({**d["claims"][3], "id": "C-005"})
        return d

    res, prov, *_ = run_agent("permissions_failure", perm_script(sc, diag), tmp_path)
    assert res.diagnosis.abstained and res.diagnosis.root_cause_claim_id is None
    assert any("2 claims of type root_cause" in m for m in res.diagnosis.missing_evidence)
    assert prov.counts["diagnoser"] == 1  # abstention, not a repair loop


def test_zero_root_cause_claims_abstain(tmp_path):
    sc = by_category("permissions_failure")

    def diag(prompt, n):
        d = perm_diag(prompt, n)
        d["claims"] = [c for c in d["claims"] if c["type"] != "root_cause"]
        return d

    res, *_ = run_agent("permissions_failure", perm_script(sc, diag), tmp_path)
    assert res.diagnosis.abstained and res.diagnosis.root_cause_claim_id is None and res.diagnosis.missing_evidence


def test_repair_message_names_the_claim_and_the_rule(tmp_path):
    sc = by_category("permissions_failure")

    def diag(prompt, n):
        d = perm_diag(prompt, n)
        if n == 0:
            d["claims"][1]["refs"][0]["quote"] = "x" * 450
            d["claims"][2]["type"] = "cause"
            d["failure_class"] = "Auth"
        return d

    res, prov, *_ = run_agent("permissions_failure", perm_script(sc, diag), tmp_path)
    msg = prov.prompts("diagnoser")[1]
    assert "claim C-002" in msg and "shorter than 200 characters" in msg and "450 characters" in msg
    assert "claim C-003" in msg and "type must be exactly one of" in msg and "'causal_link'" in msg
    assert "failure_class must be exactly one of" in msg
    assert not res.diagnosis.abstained  # the corrected second answer is accepted


def test_diagnosis_prompt_lists_every_allowed_claim_type_and_failure_class(tmp_path):
    from veritas.models import ClaimType, FailureClass
    sc = by_category("permissions_failure")
    _, prov, *_ = run_agent("permissions_failure", perm_script(sc), tmp_path)
    p = prov.prompts("diagnoser")[0]
    assert all(c.value in p for c in ClaimType) and all(f.value in p for f in FailureClass)
    assert "remediation" not in p.lower()


# ---- the "signal is wrong or benign" hypothesis -----------------------------------------------------------
def test_benign_hypothesis_is_always_added_by_code_and_priors_stay_normalised():
    from veritas.models import FailureClass, Hypothesis
    from veritas.reasoning.hypotheses import _check_factory, ensure_benign

    def h(i, cls="pipeline", kind="fault", prior=0.25):
        return Hypothesis(id=f"H-{i}", failure_class=FailureClass(cls), statement="s", mechanism="m",
                          predicted_if_true=["a"], refuted_if=["b"], prior=prior, posterior=prior, kind=kind)

    base = [h(1), h(2, "schema_contract"), h(3, "sql_transform"), h(4, "unknown")]
    out = ensure_benign(base, {"run_history", "volume_vs_baseline", "lineage"})
    b = [x for x in out if x.kind == "benign"]
    assert len(b) == 1 and b[0].id == "H-5" and b[0].failure_class is FailureClass.UNKNOWN
    assert {p.probe for p in b[0].discriminating_probes} == {"run_history", "volume_vs_baseline"}
    assert abs(sum(x.prior for x in out) - 1.0) < 1e-9 and abs(sum(x.posterior for x in out) - 1.0) < 1e-9
    assert ensure_benign(out, set()) == out  # never added twice
    from veritas.models import HypothesisSet
    two = {"hypotheses": [], "injection_notes": []}
    check = _check_factory(set())
    hd = lambda i, kind, cls: {"id": f"H-{i}", "failure_class": cls, "statement": "s", "mechanism": "m",  # noqa: E731
                               "predicted_if_true": ["a"], "refuted_if": ["b"], "prior": 0.2, "kind": kind}
    two["hypotheses"] = [hd(1, "fault", "pipeline"), hd(2, "fault", "schema_contract"), hd(3, "fault", "sql_transform"),
                         hd(4, "fault", "unknown"), hd(5, "benign", "unknown"), hd(6, "benign", "unknown")]
    assert any("at most one" in e for e in check(HypothesisSet.model_validate(two)))
    two["hypotheses"].pop()  # one benign + one fault catch-all, both "unknown": allowed
    assert check(HypothesisSet.model_validate(two)) == []


def _benign_script(sc, verdict):
    script = perm_script(sc)
    SUCCESS = '"status": "success"'

    def steps(prompt, n):
        return {"updates": [{"hypothesis_id": "H-6", "posterior": 0.9, "refs": [ref(prompt, SUCCESS)]},
                            *[{"hypothesis_id": f"H-{i}", "posterior": 0.02, "refs": [ref(prompt, SUCCESS, stance="contradicts")]}
                              for i in range(1, 6)]],
                "action": "stop", "stop_reason": "history is normal"}

    script["step_selector"] = steps
    script["verifier"] = lambda p, n: {"verdict": verdict, "why_not": []}
    return script


def test_cited_benign_hypothesis_can_end_in_no_action_needed(tmp_path):
    sc = by_category("permissions_failure")
    res, prov, *_ = run_agent("permissions_failure", _benign_script(sc, "upheld"), tmp_path)
    assert res.status == "NO_ACTION_NEEDED" and res.diagnosis.is_incident == "no" and res.remediation is None
    assert prov.counts.get("diagnoser", 0) == 0  # never needed a root cause
    assert res.claims[0].status.value in ("valid", "weak") and res.claims[0].refs
    ev = [json.loads(l)["event"] for l in (tmp_path / "traces" / "inc-test.jsonl").read_text().splitlines()]
    assert "benign_verified" in ev and ev[-1] == "run_end"


def test_benign_hypothesis_not_upheld_by_the_verifier_means_investigate_anyway(tmp_path):
    sc = by_category("permissions_failure")
    script = _benign_script(sc, "weakened")
    script["diagnoser"] = no_root_diag  # no probes ran, so the diagnoser honestly has no root cause
    res, prov, *_ = run_agent("permissions_failure", script, tmp_path)
    assert res.status == "PENDING_APPROVAL" and prov.counts["diagnoser"] >= 1  # the investigation went on


# ---- step selector: every posterior update must cite existing evidence -------------------------------------
def _selector_with(first, second=None):
    """step_selector script: reply `first` (a function of prompt), on the repair call reply `second` (or `first`)."""
    calls = {"n": 0}

    def steps(prompt, n):
        calls["n"] += 1
        return (first if calls["n"] == 1 or second is None else second)(prompt)
    return steps


def test_uncited_update_triggers_a_repair_that_names_the_hypothesis(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)
    stop = lambda p, ups: {"updates": ups, "action": "stop", "stop_reason": "enough"}  # noqa: E731
    script["step_selector"] = _selector_with(
        lambda p: stop(p, [{"hypothesis_id": "H-2", "posterior": 0.1, "refs": []},
                           {"hypothesis_id": "H-3", "posterior": 0.1, "refs": [{"evidence_id": "E-0999", "quote": "xyz"}]}]),
        lambda p: stop(p, [{"hypothesis_id": "H-2", "posterior": 0.1, "refs": [ref(p, '"status"', stance="contradicts")]}]))
    script["diagnoser"] = no_root_diag
    res, prov, orch, _ = run_agent("permissions_failure", script, tmp_path)
    msg = prov.prompts("step_selector")[1]
    assert "update for H-2 has no refs" in msg and "update for H-3 cites E-0999, which does not exist" in msg
    assert "existing evidence ids: E-0000, E-0001" in msg
    ev = [json.loads(l) for l in (tmp_path / "traces" / "inc-test.jsonl").read_text().splitlines()]
    step = next(e for e in ev if e["event"] == "step")
    assert step["updates_rejected"] == [] and [a["hypothesis_id"] for a in step["updates_applied"]] == ["H-2"]


def test_still_uncited_after_repair_is_discarded_but_the_run_goes_on(tmp_path):
    sc = by_category("permissions_failure")
    script = perm_script(sc)
    script["step_selector"] = lambda p, n: {"updates": [{"hypothesis_id": "H-2", "posterior": 0.1, "refs": []}],
                                            "action": "stop", "stop_reason": "enough"}
    script["diagnoser"] = no_root_diag
    res, prov, *_ = run_agent("permissions_failure", script, tmp_path)
    assert prov.counts["step_selector"] == 2  # one call plus exactly one repair
    ev = [json.loads(l) for l in (tmp_path / "traces" / "inc-test.jsonl").read_text().splitlines()]
    step = next(e for e in ev if e["event"] == "step")
    assert step["updates_rejected"][0]["reason"] == "update cites no evidence"  # discarded by code, as before
    assert res.status == "PENDING_APPROVAL"  # no abort


def test_step_selector_prompt_states_the_refs_rule_with_an_example():
    from veritas.reasoning.common import template
    t = template("step_selector")
    assert "EVERY posterior update must include at least one ref" in t and "Valid update example" in t
