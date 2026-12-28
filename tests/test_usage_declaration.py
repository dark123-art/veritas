import importlib.util
import json
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("usage_declaration", Path(__file__).resolve().parents[1] / "scripts" / "usage_declaration.py")
ud = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ud)


def row(role, i, o, status="ok", model="m-1", cached=False):
    return {"ts": "2026-01-01T00:00:00+00:00", "role": role, "provider": "p", "model": model, "mode": "live",
            "input_tokens": i, "output_tokens": o, "status": status, "error": None if status == "ok" else "LLMError",
            "cached": cached, "latency_ms": 100.0}


def test_numbers_come_straight_from_the_log():
    rows = [row("triage", 100, 10), row("triage", 50, 5), row("diagnoser", 0, 0, status="error")]
    cfg = {"provider": "p", "calibration_version": "c", "roles": {"triage": {"model": "m-1", "temperature": 0.0, "top_p": 1.0, "seed": 1}}}
    md = ud.build(rows, cfg)
    assert "| Logged calls | 3 |" in md and "| Failed | 1 |" in md
    assert "| Input tokens | 150 |" in md and "| Output tokens | 15 |" in md and "| LLMError | 1 |" in md
    assert "Models in the log but not in the current config: none." in md


CFG = {"provider": "p", "calibration_version": "c", "roles": {"triage": {
    "model": "m-1", "temperature": 0.0, "top_p": 1.0, "seed": 1, "base_url": "https://api.example.test/v1"}}}


def test_per_incident_figures_come_from_the_saved_result_and_its_trace(tmp_path):
    results, traces = [], tmp_path / "traces"
    traces.mkdir()
    usage = {"requests": 3, "errors": 1, "input_tokens": 1200, "output_tokens": 30}
    base = {"seconds": 4.5, "usage": usage, "claims": [], "outcome": "ABSTAINED", "error": None}
    for name in ("a", "b"):
        results.append({**base, "scenario_id": name})
    events = [{"event": "baseline_probe", "ts": "t", "probe": "lineage", "ok": True},
              {"event": "run_end", "ts": "t", "outcome": "ABSTAINED"}]
    (traces / "a.jsonl").write_text("\n".join(map(json.dumps, events)), encoding="utf-8")
    incidents = ud.load_incidents(results, [traces])
    md = ud.build([row("triage", 1, 1)], CFG, incidents)
    assert "| a | 4.5 s | 3 | 1 | 1 | 1,200 | 30 | 1,230 |" in md
    assert "| b | 4.5 s | 3 | 1 | not available | 1,200 | 30 | 1,230 |" in md  # no trace: nothing is filled in
    # a column with a missing value has no total
    assert "| **Total (2 runs)** | **9.0 s** | **6** | **2** | **not available** | **2,400** | **60** | **2,460** |" in md
    assert "| **Total (1 runs)** | **4.5 s** | **3** | **1** | **1** |" in ud.build([row("triage", 1, 1)], CFG, incidents[:1])
    assert "api.example.test" in md and "Hardware used for the logged runs (CPU, memory): not available" in md


def test_benchmark_tool_calls_are_counted_from_the_packages_of_that_version_only(tmp_path):
    def package(run, version, calls):
        (tmp_path / run / "status").mkdir(parents=True)
        text = json.dumps({"agent_version": version, "investigation_activities": {"tool_calls": calls}})
        (tmp_path / run / "inc.json").write_text(text, encoding="utf-8")
        (tmp_path / run / "status" / "inc.json").write_text(text, encoding="utf-8")  # the view repeats the package
    package("r1", "v1", 7), package("r2", "v1", 5), package("r3", "v2", 100)
    assert ud.benchmark_tool_calls(tmp_path, "v1") == (2, 12)
    package("r4", "v1", None)
    assert ud.benchmark_tool_calls(tmp_path, "v1") is None and ud.benchmark_tool_calls(tmp_path / "none", "v1") is None
    assert "Tool calls of the final benchmark: not available." in ud.build([row("triage", 1, 1)], CFG)


def test_the_published_benchmark_has_36_runs_and_275_tool_calls():
    found = ud.benchmark_tool_calls(ud.ROOT / "docs" / "sample_runs")
    assert found == (36, 275)
    assert "Tool calls of the final benchmark: **275** in its 36 runs" in ud.build([row("triage", 1, 1)], CFG, [], found)


def test_roles_that_never_ran_and_commands_without_a_model_are_declared():
    cfg = {**CFG, "roles": {**CFG["roles"], "remediator": CFG["roles"]["triage"]}}
    md = ud.build([row("triage", 1, 1)], cfg)
    assert "Configured roles with no logged call: `remediator`." in md
    assert "`review` (the approval gate)" in md
    assert "Configured roles with no logged call: none." in ud.build([row("triage", 1, 1)], CFG)


def test_no_saved_results_is_stated():
    assert "Per-incident figures: not available" in ud.build([row("triage", 1, 1)], CFG)


def test_development_assistance_is_declared_without_token_figures():
    md = ud.build([row("triage", 1, 1)], CFG)
    section = md.split("## Development assistance")[1].split("\n## ")[0]
    assert "Claude Code was used to write and review the code" in section
    assert "no token figures are given" in section and not any(ch.isdigit() for ch in section)


def test_without_a_log_the_command_says_so_and_keeps_the_committed_file(tmp_path, monkeypatch):
    out = tmp_path / "usage.md"
    out.write_text("committed", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["usage_declaration.py", "--usage", str(tmp_path / "none.jsonl"), "--out", str(out)])
    with pytest.raises(SystemExit, match="no usage log"):
        ud.main()
    assert out.read_text(encoding="utf-8") == "committed"
