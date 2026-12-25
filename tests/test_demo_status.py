"""The demo's status line reflects the actual outcome, never the planner's free-text stop reason."""
import json

from agent_kit import run_agent
from test_agent import no_root_diag, perm_script
from test_agent_paths import _benign_script
from veritas.bench import runner
from veritas.bench.scenarios import by_category

POISON = "Top hypothesis H-3 (broader platform authentication) reached posterior 0.95 with a clear margin"
USAGE = {"requests": 0, "errors": 0, "input_tokens": 0, "output_tokens": 0, "by_role": {}}


def _run(script_fn, tmp_path, category="permissions_failure"):
    sc = by_category(category)
    res, _, orch, _ = run_agent(category, script_fn(sc), tmp_path)
    s = runner.summarize(sc, res, orch, USAGE, 0.1)
    s["stop_reason"] = POISON  # what the planner said when the loop stopped; must never reach the status
    trace = [json.loads(l) for l in (tmp_path / "traces" / "inc-test.jsonl").read_text().splitlines()]
    return res, s, runner.format_summary(s), next(e for e in trace if e["event"] == "run_end")


def _status_block(out: str) -> str:
    return out[out.index("  status"):out.index("  usage")]


def test_diagnosed_run_is_pending_approval_and_names_confidence_and_evidence(tmp_path):
    res, s, out, end = _run(perm_script, tmp_path)
    assert res.outcome == "PENDING_APPROVAL" and end["outcome"] == "PENDING_APPROVAL" and not res.diagnosis.abstained
    block = _status_block(out)
    assert "PENDING_APPROVAL - awaiting a human decision" in block
    assert f"confidence {s['confidence']:.2f} ({s['confidence_band']})" in block
    assert all(i in block for i in s["cited_evidence_ids"]) and s["cited_evidence_ids"]
    assert "H-3" not in out and "posterior" not in out and "platform authentication" not in out


def test_abstained_run_says_abstained_with_reason_and_missing_evidence(tmp_path):
    def script(sc):
        d = perm_script(sc)
        d["diagnoser"] = no_root_diag
        return d

    res, s, out, end = _run(script, tmp_path)
    assert res.diagnosis.abstained and res.status == "PENDING_APPROVAL"  # the gate status itself is unchanged
    assert res.outcome == "ABSTAINED" and end["outcome"] == "ABSTAINED"
    block = _status_block(out)
    assert block.splitlines()[0].startswith("  status         : ABSTAINED - ")
    assert s["abstention_reason"].splitlines()[0] in block
    assert "missing evidence:" in block and s["missing_evidence"][0].splitlines()[0][:40] in block
    assert "PENDING_APPROVAL" not in block and "posterior" not in out and "H-3" not in out


def test_no_action_needed_run_says_so(tmp_path):
    res, s, out, end = _run(lambda sc: _benign_script(sc, "upheld"), tmp_path, "false_alarm")
    assert res.status == "NO_ACTION_NEEDED" and res.outcome == "NO_ACTION_NEEDED" and end["outcome"] == "NO_ACTION_NEEDED"
    block = _status_block(out)
    assert "NO_ACTION_NEEDED - a benign explanation was cited and upheld by the verifier" in block
    assert "ABSTAINED" not in block and "posterior" not in out and "H-3" not in out


def test_results_saved_before_outcome_existed_still_display_correctly():
    base = {"scenario_id": "x", "category": "c", "entity": "e", "error": None, "triage_verdict": "incident",
            "is_incident": "yes", "severity": "sev2", "failure_class": "unknown", "root_cause": None, "confidence": 0.0,
            "confidence_band": "abstain", "abstained": True, "abstention_reason": "no root cause claim",
            "cited_evidence_ids": [], "missing_evidence": ["more logs"], "status": "PENDING_APPROVAL",
            "stop_reason": POISON, "claims": [], "usage": USAGE, "seconds": 1, "trace_path": "t"}
    assert runner.outcome_of_summary(base) == "ABSTAINED"
    assert "status         : ABSTAINED - no root cause claim" in runner.format_summary(base)
    assert runner.outcome_of_summary({**base, "abstained": False}) == "PENDING_APPROVAL"
    assert runner.outcome_of_summary({**base, "status": "NO_ACTION_NEEDED"}) == "NO_ACTION_NEEDED"
