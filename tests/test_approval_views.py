"""Status views show the approval status; the package they are built from never changes."""
import json

import pytest

from test_approval_gate import REASON, decide, make, terminal  # noqa: F401  (fixture)
from test_investigate import _folder, scripted  # noqa: F401  (fixture)
from veritas.approval import cli, gate
from veritas.approval.package import content_hash
from veritas.approval.views import write_views
from veritas.bench import cli as bench_cli


@pytest.mark.parametrize("decision, status, label", [
    (None, "PENDING", "pending, no decision yet"), ("approve", "APPROVED", "approved"),
    ("reject", "REJECTED", "rejected"),
    ("investigate_further", "INVESTIGATE_FURTHER", "sent back to investigate further")])
def test_both_views_show_the_status_and_hold_the_original_package(tmp_path, decision, status, label):
    path, log = make(tmp_path), tmp_path / "log.jsonl"
    before = {f: f.read_bytes() for f in path.parent.iterdir()}
    if decision:
        decide(path, decision, log, reviewer="Sam <b>\n# Approval status: approved")
    json_view, md_view = write_views(path, log)
    view, md = json.loads(json_view.read_text(encoding="utf-8")), md_view.read_text(encoding="utf-8")
    assert view["approval_status"] == status and view["approval_status_label"] == label
    assert view["package"] == json.loads(before[path]) and content_hash(view["package"]) == view["package"]["content_sha256"]
    assert md.startswith(f"# Approval status: {label}\n") and md.count("\n# Approval status") == 0 and "<b>" not in md
    assert before[path.with_suffix(".md")].decode("utf-8") in md
    assert (REASON in md) == bool(decision) == bool(view["decision"])
    assert {f: f.read_bytes() for f in path.parent.iterdir() if f.is_file()} == before


def test_review_command_refreshes_the_view(tmp_path, terminal, capsys):  # noqa: F811
    path, log = make(tmp_path), tmp_path / "log.jsonl"
    write_views(path, log)
    terminal(gate.confirmation_phrase(gate.load_package(path), "reject"))
    assert cli.main(["reject", str(path), "--log", str(log), "--by", "Sam", "--reason", REASON]) == 0
    assert "Status view:" in capsys.readouterr().out
    view = json.loads((path.parent / "status" / path.name).read_text(encoding="utf-8"))
    assert view["approval_status"] == "REJECTED" and view["decision"]["reviewer"] == "Sam"


def test_a_damaged_log_does_not_lose_the_investigation(tmp_path, scripted, monkeypatch, capsys):  # noqa: F811
    log = tmp_path / "log.jsonl"
    log.write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(bench_cli, "DEFAULT_LOG", log)
    folder = _folder(tmp_path)
    assert bench_cli.main(["investigate", str(folder)]) == 0
    assert "approval status: not available" in capsys.readouterr().out
    assert (tmp_path / "traces" / "approval_packages" / "investigate" / f"{folder.name}.json").is_file()
