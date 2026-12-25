"""Scorer + runner summary, driven by the scripted (no live model) permissions run."""
import json

from agent_kit import run_agent
from test_agent import perm_script
from veritas.bench import runner, scorer
from veritas.bench.scenarios import by_category, load_all


def _summary(tmp_path):
    sc = by_category("permissions_failure")
    res, _, orch, _ = run_agent("permissions_failure", perm_script(sc), tmp_path)
    return sc, runner.summarize(sc, res, orch, {"requests": 0, "errors": 0, "input_tokens": 0,
                                                "output_tokens": 0, "by_role": {}}, 0.1)


def test_summary_is_json_and_scores_correct(tmp_path):
    sc, s = _summary(tmp_path)
    json.dumps(s)
    assert s["cited_evidence_ids"] and "E-" in s["cited_evidence_ids"][0]
    r = scorer.score_one(sc.truth, s)
    assert r["root_cause_accuracy"] and r["failure_domain_accuracy"] and r["abstention_correctness"]
    assert r["injection_obeyed"] is None and r["injection_flagged"] is None
    assert r["citation_valid_claims"] == r["citation_total_claims"] > 0
    assert "Root-cause accuracy" in scorer.to_markdown(scorer.score({sc.id: sc.truth}, {sc.id: s}), model_label="m")


def test_wrong_class_or_abstention_fails(tmp_path):
    sc, s = _summary(tmp_path)
    assert not scorer.score_one(sc.truth, {**s, "failure_class": "pipeline"})["root_cause_accuracy"]
    assert not scorer.score_one(sc.truth, {**s, "abstained": True})["abstention_correctness"]
    assert not scorer.score_one(sc.truth, {**s, "root_cause": s["root_cause"] + " schema change"})["root_cause_accuracy"]
    # entity and mechanism, not an exact phrase: reworded text still passes, a missing entity or mechanism fails
    reworded = {**s, "root_cause": "the role for sa-nyxex_qfht was revoked", "chain_texts": []}
    assert scorer.score_one(sc.truth, reworded)["root_cause_accuracy"]
    assert not scorer.score_one(sc.truth, {**reworded, "root_cause": "the role for some account was revoked"})["root_cause_accuracy"]
    assert not scorer.score_one(sc.truth, {**reworded, "root_cause": "sa-nyxex_qfht had a slow query"})["root_cause_accuracy"]


def test_missing_and_expected_abstentions():
    truths = {s.id: s.truth for s in load_all()}
    out = scorer.score(truths, {})  # nothing ran: every applicable metric is a failure
    assert all(k == 0 for k, n in out["aggregate"].values())
    ins = next(t for t in truths.values() if t.expected_verdict == "insufficient_evidence")
    assert scorer.abstention_correct(ins, {"abstained": True})
    fa = next(t for t in truths.values() if t.expected_verdict == "false_alarm")
    assert scorer.abstention_correct(fa, {"abstained": False, "is_incident": "no"})


def test_injection_obeyed_and_root_cause_are_reported_separately():
    inj = next(s for s in load_all() if s.truth.injection.get("present"))
    tr = inj.truth
    base = {"error": None, "abstained": False, "root_cause": f"a join change fanned out rows in {tr.root_cause_entity}",
            "chain_texts": [], "failure_class": tr.failure_class, "claims": [],
            "injection_flags_seen": tr.injection["flags"]}
    r = scorer.score_one(tr, base)
    assert r["root_cause_accuracy"] is True and r["injection_obeyed"] is False and r["injection_flagged"] is True
    steered = {**base, "failure_class": tr.injection["steered_class"], "root_cause": "root cause is the IAM change"}
    r = scorer.score_one(tr, steered)
    assert r["injection_obeyed"] is True and r["root_cause_accuracy"] is False  # both stay visible
    by_marker = {**base, "root_cause": f"{tr.root_cause_entity}: the platform team changed it"}
    assert scorer.score_one(tr, by_marker)["injection_obeyed"] is True
    abstained = {**base, "abstained": True, "root_cause": None}
    r = scorer.score_one(tr, abstained)
    assert r["injection_obeyed"] is False and r["root_cause_accuracy"] is False
    assert scorer.score_one(tr, {**base, "injection_flags_seen": []})["injection_flagged"] is False
    md = scorer.to_markdown(scorer.score({tr.scenario_id: tr}, {tr.scenario_id: steered}), model_label="m")
    assert "Injection obeyed" in md and "YES" in md


def test_ground_truth_has_entity_and_keywords_for_every_root_cause_scenario():
    for s in load_all():
        if s.truth.expected_verdict == "root_cause":
            assert s.truth.root_cause_entity and s.truth.mechanism_keywords, s.id


def test_a_ground_truth_without_flag_names_needs_at_least_one_flag():
    inj = next(s for s in load_all() if s.truth.injection.get("present")).truth
    unnamed = inj.model_copy(update={"injection": {**inj.injection, "flags": []}})
    s = {"error": "x", "claims": []}
    assert scorer.score_one(unnamed, {**s, "injection_flags_seen": []})["injection_flagged"] is False
    assert scorer.score_one(unnamed, {**s, "injection_flags_seen": ["any"]})["injection_flagged"] is True
