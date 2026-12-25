"""Every run has its own ID and folder. Nothing an earlier run or a reviewer wrote is ever replaced."""
import json

import pytest

from agent_kit import ScriptedProvider, make_cfg
from test_agent import perm_script
from veritas.approval import gate
from veritas.approval.package import write_package
from veritas.approval.register import register_of
from veritas.bench import cli, runner, runs
from veritas.bench.scenarios import by_category
from veritas.core.orchestrator import Tracer
from veritas.firewall import Firewall, Masker
from veritas.llm.client import LLMClient


@pytest.fixture
def sc(tmp_path, monkeypatch):
    sc = by_category("permissions_failure")

    def client():
        c = LLMClient(make_cfg(tmp_path / "cfg"), mode="live", provider=ScriptedProvider(perm_script(sc)),
                      trace_path=tmp_path / "usage.jsonl", cache_dir=tmp_path / "cache")
        c.limiter = type("L", (), {"per_minute": 12})()
        return c
    monkeypatch.setattr(cli, "_client", client)
    monkeypatch.setattr(runner, "TRACES", tmp_path / "traces")
    monkeypatch.setattr(cli, "SAMPLE_RUNS_DIR", tmp_path / "samples")
    return sc


def files(root):
    return {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}


@pytest.mark.parametrize("command", ["investigate", "demo", "bench"])
def test_running_the_same_incident_again_leaves_every_earlier_file_and_decision_as_it_was(tmp_path, sc, command):
    argv = ["investigate", str(sc.path)] if command == "investigate" else [command, "--scenario", sc.id]
    argv += ["--samples"] if command == "demo" else []
    assert cli.main(argv) == 0
    [first] = runner.runs_dir().iterdir()
    package = gate.load_package(first / f"{sc.id}.json")
    assert {p.name for p in first.iterdir()} == {f"{sc.id}.jsonl", f"{sc.id}.json", f"{sc.id}.md", runs.RESULT, "status"}
    gate.record(package, "approve", reviewer="Sam", reason="", log=cli.DEFAULT_LOG,
                confirmation=gate.confirmation_phrase(package, "approve"))
    before = files(tmp_path)

    assert cli.main(argv) == 0
    after = files(tmp_path)
    changed = {p for p in before if after.get(p) != before[p]}
    register = register_of(cli.DEFAULT_LOG)
    assert changed <= {tmp_path / "usage.jsonl", tmp_path / "cfg" / "models.yaml", register}
    for grows in (tmp_path / "usage.jsonl", register):  # these two are only added to
        assert after[grows].startswith(before[grows]) and len(after[grows]) > len(before[grows])
    assert len(list(runner.runs_dir().iterdir())) == 2
    second = gate.load_package(next(d for d in runner.runs_dir().iterdir() if d != first) / f"{sc.id}.json")
    assert second["run_id"] != package["run_id"] == first.name
    entries = gate.read_log(cli.DEFAULT_LOG)
    assert entries[0]["run_id"] == first.name
    assert gate.approval_status(package, entries) == "APPROVED" and gate.approval_status(second, entries) == "PENDING"


def test_writers_refuse_to_replace_a_file(tmp_path, sc):
    s = runner.run_scenario(sc, client=cli._client())
    write_package(s, tmp_path / "out")
    before = files(tmp_path)
    for write in (lambda: write_package(s, tmp_path / "out"), lambda: runs.save_result(s),
                  lambda: Tracer(runs.Path(s["trace_path"]), Firewall(Masker(b"k" * 32)))):
        with pytest.raises(FileExistsError):
            write()
    assert files(tmp_path) == before


def test_run_ids_differ_even_within_one_moment(tmp_path):
    ids = [runs.new_run("inc", tmp_path)[0] for _ in range(50)]
    assert len(set(ids)) == 50 and all(i.startswith("inc-") for i in ids)


def test_a_failed_run_keeps_its_folder_and_an_earlier_result_still_counts(tmp_path, sc, monkeypatch):
    assert cli.main(["demo", "--scenario", sc.id]) == 0
    good = runner.saved_results("configured")[sc.id]
    assert cli.main(["investigate", str(sc.path)]) == 0
    assert runner.saved_results("configured")[sc.id]["run_id"] == good["run_id"]  # only demo and bench runs are scored
    monkeypatch.setattr(runner.Orchestrator, "investigate", lambda *a, **k: 1 / 0)
    assert cli.main(["demo", "--scenario", sc.id]) == 1
    newest = runner.saved_results("configured")[sc.id]
    assert "ZeroDivisionError" in newest["error"] and (runs.Path(newest["run_dir"]) / runs.RESULT).is_file()
    assert json.loads((runs.Path(good["run_dir"]) / runs.RESULT).read_text(encoding="utf-8")) == good
