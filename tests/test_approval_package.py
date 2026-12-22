"""Approval packages are built by code from the run result and stored evidence, for every outcome."""
import json

import pytest

from agent_kit import run_agent
from test_agent import no_root_diag, perm_script
from test_agent_paths import _benign_script
from test_investigate import _folder, scripted  # noqa: F401  (fixture)
from veritas.approval.package import NO_QUOTES, NOTICES, build_package, content_hash, render_markdown, write_package
from veritas.bench import cli, runner
from veritas.bench.scenarios import by_category
from veritas.firewall import Masker
from veritas.validator import quote_in

USAGE = {"requests": 0, "errors": 0, "input_tokens": 0, "output_tokens": 0, "by_role": {}}


def _run(script_fn, tmp_path):
    sc = by_category("permissions_failure")
    res, _, orch, _ = run_agent("permissions_failure", script_fn(sc), tmp_path)
    return runner.summarize(sc, res, orch, USAGE, 0.1), orch


def _no_root(sc):
    return {**perm_script(sc), "diagnoser": no_root_diag}


@pytest.mark.parametrize("script, status, label", [
    (perm_script, "PENDING_APPROVAL", "pending approval"),
    (_no_root, "ABSTAINED", "abstained"),
    (lambda sc: _benign_script(sc, "upheld"), "NO_ACTION_NEEDED", "no action needed"),
])
def test_package_states_outcome_and_quotes_only_stored_evidence(tmp_path, script, status, label):
    s, orch = _run(script, tmp_path)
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


def test_a_run_that_did_not_finish_gets_no_package():
    with pytest.raises(ValueError):
        build_package({"scenario_id": "x", "error": "boom"})


def test_investigate_writes_both_files_beside_the_traces_not_into_docs_or_the_incident(tmp_path, scripted,
                                                                                      monkeypatch):
    monkeypatch.setattr(cli, "PACKAGES_DIR", tmp_path / "docs_packages")
    folder = _folder(tmp_path)
    before = sorted(p.name for p in folder.iterdir())
    assert cli.main(["investigate", str(folder)]) == 0
    out = tmp_path / "traces" / "approval_packages" / "investigate"
    package = json.loads((out / f"{folder.name}.json").read_text(encoding="utf-8"))
    assert package["status"] == "ABSTAINED" and (out / f"{folder.name}.md").exists()
    assert not (tmp_path / "docs_packages").exists()
    assert sorted(p.name for p in folder.iterdir()) == before


def test_package_command_uses_saved_results_without_a_model(tmp_path, monkeypatch):
    s = _run(perm_script, tmp_path)[0]
    monkeypatch.setattr(runner, "RESULTS_DIR", tmp_path / "results")
    monkeypatch.setattr(cli, "_client", lambda: pytest.fail("package must not create a model client"))
    runner.save_result("configured", s, root=tmp_path / "results")
    assert cli.main(["package", "--out", str(tmp_path / "out")]) == 0
    assert (tmp_path / "out" / f"{s['scenario_id']}.md").exists()


def test_committed_packages_match_their_hashes():
    paths = sorted(cli.PACKAGES_DIR.glob("*.json"))
    assert paths
    for path in paths:
        p = json.loads(path.read_text(encoding="utf-8"))
        assert p["content_sha256"] == content_hash(p), path.name
