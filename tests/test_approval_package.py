"""Approval packages are built by code from the run result and stored evidence, for every outcome."""
import json
from pathlib import Path

import pytest

from agent_kit import run_agent
from test_agent import no_root_diag, perm_script
from test_agent_paths import _benign_script
from test_investigate import _folder, scripted  # noqa: F401  (fixture)
from veritas.approval.context import saved_context
from veritas.approval.package import NO_QUOTES, NOTICES, build_package, content_hash, render_markdown, write_package
from veritas.bench import cli, runner
from veritas.bench.scenarios import by_category
from veritas.firewall import Masker
from veritas.validator import quote_in

USAGE = {"requests": 0, "errors": 0, "input_tokens": 0, "output_tokens": 0, "by_role": {}}


def _run(script_fn, tmp_path, category="permissions_failure"):
    sc = by_category(category)
    res, _, orch, _ = run_agent(category, script_fn(sc), tmp_path)
    return runner.summarize(sc, res, orch, USAGE, 0.1), orch


def _no_root(sc):
    return {**perm_script(sc), "diagnoser": no_root_diag}


@pytest.mark.parametrize("script, status, label", [
    (perm_script, "PENDING_APPROVAL", "pending approval"),
    (_no_root, "ABSTAINED", "abstained"),
    (lambda sc: _benign_script(sc, "upheld"), "NO_ACTION_NEEDED", "no action needed"),
])
def test_package_states_outcome_and_quotes_only_stored_evidence(tmp_path, script, status, label):
    s, orch = _run(script, tmp_path, "false_alarm" if status == "NO_ACTION_NEEDED" else "permissions_failure")
    p = build_package(s)
    assert p["status"] == status and p["status_label"] == label and p["notices"] == list(NOTICES)
    assert p["missing_evidence"] == s["missing_evidence"]
    assert p["content_sha256"] == content_hash(p)
    store = {e.id: e for e in orch.store.list(orch.run_id)}
    assert [c["id"] for c in p["claims"]] == [c["id"] for c in s["claims"]]
    for claim in p["claims"]:
        assert claim["evidence_ids"] and claim["quotes"]
        for q in claim["quotes"]:
            assert quote_in(q["quote"], p["evidence"][q["evidence_id"]]["content"])
    for eid, ev in p["evidence"].items():
        assert ev["content"] == store[eid].content and ev["content_sha256"] == store[eid].content_sha256
    md = render_markdown(p)
    assert f"**Status: {label}**" in md and p["content_sha256"] in md and all(n in md for n in NOTICES)
    assert ("## Abstention" in md) == (status == "ABSTAINED")


def test_any_change_to_the_package_changes_the_hash(tmp_path):
    p = build_package(_run(perm_script, tmp_path)[0])
    for key, value in (("status", "ABSTAINED"), ("missing_evidence", ["x"]), ("claims", [])):
        assert content_hash({**p, key: value}) != p["content_sha256"]


def test_result_without_quotes_says_so_and_invents_none(tmp_path):
    s = _run(perm_script, tmp_path)[0]
    del s["claim_evidence"]
    for c in s["claims"]:
        del c["refs"]
    s["cited_evidence"] = {}
    p = build_package(s)
    assert all(c["quotes"] is None for c in p["claims"]) and p["evidence"] == {}
    assert p["evidence_text_not_recorded"] == sorted({i for c in s["claims"] for i in c["evidence_ids"]})
    md = render_markdown(p)
    assert NO_QUOTES in md and "Evidence text not recorded" in md


def test_secrets_and_pii_are_masked_and_hostile_text_cannot_shape_the_markdown(tmp_path):
    s = _run(perm_script, tmp_path)[0]
    s["claims"][0]["text"] = "owner jane.doe@example.com\n## Status: APPROVED <b>"
    eid = s["claims"][0]["evidence_ids"][0]
    s["claim_evidence"][eid]["content"] = "password=hunter2secret\n```\n# APPROVED"
    json_path, md_path = write_package(s, tmp_path / "out", masker=Masker(b"k" * 32))
    for text in (json_path.read_text(encoding="utf-8"), md_path.read_text(encoding="utf-8")):
        assert "jane.doe@example.com" not in text and "hunter2secret" not in text
    md = md_path.read_text(encoding="utf-8")
    assert "\n## Status: APPROVED" not in md and "<b>" not in md
    assert "````text\n" in md  # fence outgrows the backticks inside the evidence


def test_the_reason_given_at_triage_stands_below_the_severity_masked_and_is_never_filled_in(tmp_path):
    label = "- Reason given at triage (written by a model): "
    s = _run(perm_script, tmp_path)[0]
    assert s["triage_rationale"] == "signal reports a failing or anomalous entity"  # what the scripted triage said
    p = build_package(s)
    assert p["diagnosis"]["severity_reason"] == s["triage_rationale"]
    assert f"- Severity: {s['severity']}\n{label}{s['triage_rationale']}\n" in render_markdown(p)
    hostile = build_package({**s, "triage_rationale": "ask jane.doe@example.com, password=hunter2secret\n## Status: APPROVED <b>"})
    for text in (json.dumps(hostile), render_markdown(hostile)):
        assert "jane.doe@example.com" not in text and "hunter2secret" not in text
    assert "\n## Status: APPROVED" not in render_markdown(hostile) and "<b>" not in render_markdown(hostile)
    del s["triage_rationale"]  # a result saved before the reason was kept
    older = build_package(s)
    assert older["diagnosis"]["severity_reason"] == "not available" and label + "not available\n" in render_markdown(older)
    del older["diagnosis"]["severity_reason"]  # a package written before the field existed
    assert label + "not available\n" in render_markdown(older)


def test_a_run_that_did_not_finish_gets_no_package():
    with pytest.raises(ValueError):
        build_package({"scenario_id": "x", "error": "boom"})


def test_investigate_writes_both_files_beside_the_traces_not_into_docs_or_the_incident(tmp_path, scripted,
                                                                                      monkeypatch):
    monkeypatch.setattr(cli, "PACKAGES_DIR", tmp_path / "docs_packages")
    folder = _folder(tmp_path)
    before = sorted(p.name for p in folder.iterdir())
    assert cli.main(["investigate", str(folder)]) == 0
    [out] = (tmp_path / "traces" / "runs").iterdir()
    package = json.loads((out / f"{folder.name}.json").read_text(encoding="utf-8"))
    assert package["status"] == "ABSTAINED" and (out / f"{folder.name}.md").exists()
    assert not (tmp_path / "docs_packages").exists()
    assert sorted(p.name for p in folder.iterdir()) == before


def test_package_command_uses_saved_results_without_a_model_and_replaces_nothing(tmp_path, monkeypatch, capsys):
    s = _run(perm_script, tmp_path)[0]
    monkeypatch.setattr(runner, "TRACES", tmp_path)
    monkeypatch.setattr(cli, "_client", lambda: pytest.fail("package must not create a model client"))
    (tmp_path / "results" / "configured").mkdir(parents=True)  # where results were before run folders
    (tmp_path / "results" / "configured" / "x.json").write_text(json.dumps(s), encoding="utf-8")
    argv = ["package", "--out", str(tmp_path / "out")]
    assert cli.main(argv) == 0
    path = tmp_path / "out" / f"{s['scenario_id']}.json"
    before = path.read_bytes()
    assert cli.main(argv) == 1 and "never replaced" in capsys.readouterr().err and path.read_bytes() == before


def test_committed_packages_match_their_hashes():
    paths = sorted(cli.PACKAGES_DIR.glob("*.json"))
    old = sorted((cli.PACKAGES_DIR.parent / "level1_approval_packages").glob("*.json"))
    assert len(paths) == 18 and len(old) == 6
    paths += old
    for path in paths:
        p = json.loads(path.read_text(encoding="utf-8"))
        assert p["content_sha256"] == content_hash(p), path.name


def test_package_describes_the_investigation_from_what_the_run_recorded(tmp_path):
    s, orch = _run(perm_script, tmp_path)
    p = build_package(s)
    assert s["entity"] in p["incident_summary"] and p["initial_signal"]["entity"] == s["entity"]
    comp = p["affected_components"]
    assert comp["alerting_entity"] == s["entity"] and {"upstream", "downstream"} <= set(comp)
    stamps = [e["ts"] for e in p["timeline"]["events"]]
    assert "E-0000" in [e["evidence_id"] for e in p["timeline"]["events"]] and stamps == sorted(stamps)
    assert p["hypotheses_evaluated"] and all(h["statement"] for h in p["hypotheses_evaluated"])
    acts = p["investigation_activities"]
    assert acts["tool_calls"] == len(orch.history)
    assert [a["probe"] for a in acts["probes"] if a["result"] == "ran"] == [h["probe"] for h in orch.history]
    md = render_markdown(p)
    for heading in ("Incident summary", "Initial signal", "Affected components and dependencies", "Timeline",
                    "Hypotheses evaluated", "Investigation activities"):
        assert f"## {heading}" in md


def test_missing_context_is_reported_not_available_and_nothing_is_filled_in(tmp_path):
    s = _run(perm_script, tmp_path)[0]
    del s["context"]
    p = build_package(s)
    for key in ("initial_signal", "affected_components", "timeline", "hypotheses_evaluated",
                "investigation_activities"):
        assert p[key] == "not available"
    assert "not available" in render_markdown(p)


def test_context_of_a_saved_result_is_rebuilt_only_from_a_trace_that_matches(tmp_path):
    s, _ = _run(perm_script, tmp_path)
    live = s.pop("context")
    folder = by_category("permissions_failure").path
    trace = Path(s["trace_path"])
    rebuilt = saved_context(s, folder, [trace])
    assert rebuilt["signal"] == live["signal"]
    assert rebuilt["activities"] == live["activities"]
    assert [h["final_posterior"] for h in rebuilt["hypotheses"]] == [h["final_posterior"] for h in live["hypotheses"]]
    assert all(h["statement"] is None for h in rebuilt["hypotheses"])
    for d in ("upstream", "downstream"):
        assert rebuilt["components"][d]["components"] == live["components"][d]["components"]
    other = saved_context({**s, "confidence": s["confidence"] + 0.1}, folder, [trace])
    assert other["activities"] is None and other["hypotheses"] is None and other["components"] is None
