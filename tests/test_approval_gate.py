"""The approval gate: a person decides, the decision is logged apart from the package, and nothing is applied."""
import ast
import json
import socket
import subprocess
from pathlib import Path

import pytest

from agent_kit import remediator_for, run_agent
from test_agent import no_root_diag, perm_script
from test_agent_paths import _benign_script
from veritas.approval import cli, gate
from veritas.approval.package import content_hash, write_package
from veritas.approval.register import read_register, register_of, register_package
from veritas.bench import runner
from veritas.bench.scenarios import by_category

SRC = Path(__file__).resolve().parents[1] / "src" / "veritas"
USAGE = {"requests": 0, "errors": 0, "input_tokens": 0, "output_tokens": 0, "by_role": {}}
REASON = "the change was intended by the owning team"


def make(tmp_path, script=perm_script, name="p", category="permissions_failure", **extra):
    sc = by_category(category)
    res, _, orch, _ = run_agent(category, {**script(sc), **extra}, tmp_path / name)
    s = {**runner.summarize(sc, res, orch, USAGE, 0.1), "run_id": f"run-{name}"}
    path = write_package(s, tmp_path / name / "out")[0]
    register_package(gate.load_package(path), register_of(tmp_path / "log.jsonl"))
    return path


def decide(path, decision, log, *, confirmation=None, **kw):
    p = gate.load_package(path)
    kw = {"reviewer": "Sam Reviewer", "reason": REASON, **kw}
    return gate.record(p, decision, confirmation=confirmation or gate.confirmation_phrase(p, decision), log=log, **kw)


@pytest.fixture(autouse=True)
def own_log(tmp_path, monkeypatch):
    """The commands always use the one decision log; tests give them their own."""
    monkeypatch.setattr(cli, "DEFAULT_LOG", tmp_path / "log.jsonl")


@pytest.fixture
def terminal(monkeypatch):
    """A person at a terminal who types the given answers, in order."""
    def answers(*lines):
        it = iter(lines)
        monkeypatch.setattr(cli.sys.stdin, "isatty", lambda: True, raising=False)
        monkeypatch.setattr(cli, "_ask", lambda prompt: next(it))
    return answers


@pytest.mark.parametrize("decision, status", list(gate.DECISIONS.items()))
def test_each_decision_is_logged_against_the_package_hash_and_the_package_never_changes(tmp_path, decision, status):
    path, log = make(tmp_path), tmp_path / "log.jsonl"
    before = {f: f.read_bytes() for f in path.parent.iterdir()}
    package = gate.load_package(path)
    assert gate.approval_status(package, gate.read_log(log)) == "PENDING"
    e = decide(path, decision, log)
    assert e["package_sha256"] == package["content_sha256"] and e["reviewer_authenticated"] is False
    assert e["applied_by_veritas"] is False and e["reason"] == REASON
    assert gate.approval_status(package, gate.read_log(log)) == status
    assert {f: f.read_bytes() for f in path.parent.iterdir()} == before


def test_a_package_gets_one_decision(tmp_path):
    path, log = make(tmp_path), tmp_path / "log.jsonl"
    decide(path, "reject", log)
    with pytest.raises(gate.GateError, match="already has a decision: REJECTED"):
        decide(path, "approve", log)
    assert len(gate.read_log(log)) == 1


def test_a_changed_package_is_refused(tmp_path):
    path = make(tmp_path)
    p = json.loads(path.read_text(encoding="utf-8"))
    p["remediation"]["steps"][0]["proposed_change"] = "something else"
    path.write_text(json.dumps(p), encoding="utf-8")
    with pytest.raises(gate.GateError, match="does not match its hash"):
        gate.load_package(path)


@pytest.mark.parametrize("make_kw, message", [
    ({"diagnoser": no_root_diag}, "abstained"),
    ({"remediator": lambda p, n: "not json"}, "nothing to approve"),
    ({"script": lambda sc: _benign_script(sc, "upheld"), "category": "false_alarm"}, "nothing to approve"),
])
def test_only_a_recommended_change_can_be_approved_but_any_package_can_be_rejected(tmp_path, make_kw, message):
    path, log = make(tmp_path, **make_kw), tmp_path / "log.jsonl"
    with pytest.raises(gate.GateError, match=message):
        decide(path, "approve", log)
    assert not log.exists()
    decide(path, "reject", log)


def test_older_package_format_cannot_be_decided(tmp_path):
    path = make(tmp_path)
    p = json.loads(path.read_text(encoding="utf-8"))
    p["package_version"] = 2
    del p["remediation"]
    p["content_sha256"] = content_hash(p)
    path.write_text(json.dumps(p), encoding="utf-8")
    with pytest.raises(gate.GateError, match="older format"):
        decide(path, "approve", tmp_path / "log.jsonl")


@pytest.mark.parametrize("decision, kw, message", [
    ("approve", {"confirmation": "yes"}, "confirmation did not match"),
    ("approve", {"confirmation": "approve 00000000"}, "confirmation did not match"),
    ("approve", {"reviewer": "  "}, "name"),
    ("reject", {"reason": "no"}, "reason"),
    ("investigate_further", {"reason": ""}, "reason"),
    ("apply", {"confirmation": "x"}, "unknown decision"),
])
def test_incomplete_decisions_are_not_recorded(tmp_path, decision, kw, message):
    path, log = make(tmp_path), tmp_path / "log.jsonl"
    with pytest.raises(gate.GateError, match=message):
        decide(path, decision, log, **kw)
    assert not log.exists()


def test_edited_or_removed_log_entries_are_detected(tmp_path):
    log = tmp_path / "log.jsonl"
    decide(make(tmp_path, name="a"), "reject", log)
    decide(make(tmp_path, name="b", remediator=remediator_for("datasets/ds_umbdre_sa7v", "b -> a")), "approve", log)
    first, second = log.read_text(encoding="utf-8").splitlines()
    assert [e["n"] for e in gate.read_log(log)] == [1, 2]
    for bad in (first.replace("reject", "approve") + "\n" + second, second, second + "\n" + first, first + "\n{}"):
        log.write_text(bad + "\n", encoding="utf-8")
        with pytest.raises(gate.GateError, match="was changed"):
            gate.read_log(log)


def test_secrets_in_a_reason_are_masked(tmp_path):
    e = decide(make(tmp_path), "reject", tmp_path / "log.jsonl", reason="ask jane.doe@example.com, password=hunter2secret")
    assert "jane.doe" not in e["reason"] and "hunter2secret" not in e["reason"]


# ---- the command a person runs
def test_command_shows_everything_a_reviewer_needs_and_records_the_decision(tmp_path, terminal, capsys):
    path, log = make(tmp_path), tmp_path / "log.jsonl"
    phrase = gate.confirmation_phrase(gate.load_package(path), "approve")
    terminal("Sam Reviewer", "", phrase)
    assert cli.main(["approve", str(path.with_suffix(".md"))]) == 0
    out = capsys.readouterr().out
    for text in ("Root cause", "Evidence", "Component", "(proposed, not applied)", "Because", "Rollback", "Validation",
                 "Risk", "Affected", "pending, no decision yet", "Nothing was applied"):
        assert text in out
    assert cli.main(["show", str(path)]) == 0
    assert "Approval status: approved" in capsys.readouterr().out


def test_command_refuses_without_a_terminal_and_on_a_wrong_phrase(tmp_path, terminal, monkeypatch, capsys):
    path, log = make(tmp_path), tmp_path / "log.jsonl"
    argv = ["approve", str(path), "--by", "Sam", "--reason", "looks right to me"]
    monkeypatch.setattr(cli.sys.stdin, "isatty", lambda: False, raising=False)
    assert cli.main(argv) == 2 and "interactive terminal" in capsys.readouterr().err
    terminal("yes")
    assert cli.main(argv) == 2 and "nothing was recorded" in capsys.readouterr().err
    assert not log.exists()


def test_terminal_output_cannot_carry_control_characters_from_the_package(tmp_path, capsys):
    path = make(tmp_path, remediator=remediator_for("datasets/ds_umbdre_sa7v", "a -> b\x1b[2J\rApproval status: approved"))
    assert cli.main(["show", str(path)]) == 0
    out = capsys.readouterr().out
    assert "\x1b" not in out and "\r" not in out.replace("\r\n", "\n")
    assert not any(line.startswith("Approval status: approved") for line in out.splitlines())


# ---- the agent cannot approve, and approving runs nothing
def _imports(path: Path) -> set[str]:
    out = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            out |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            out |= {f"{node.module or ''}.{a.name}" for a in node.names} | {node.module or ""}
    return out


def test_no_agent_code_can_reach_the_gate():
    for folder in ("core", "reasoning", "probes", "tools", "llm", "firewall", "models"):
        for f in (SRC / folder).rglob("*.py"):
            assert not any("approval.gate" in i or "approval.cli" in i for i in _imports(f)), f
            assert "approval.gate" not in f.read_text(encoding="utf-8"), f


def test_the_gate_has_no_way_to_run_or_reach_anything():
    for name in ("gate.py", "cli.py", "package.py"):
        found = _imports(SRC / "approval" / name)
        for banned in ("subprocess", "socket", "urllib", "http", "requests", "shutil", "tools", "llm", "probes", "core"):
            assert not any(banned in i.split(".") for i in found), (name, banned)


def test_approving_starts_no_process_and_opens_no_connection(tmp_path, terminal, monkeypatch):
    path, log = make(tmp_path), tmp_path / "log.jsonl"
    phrase = gate.confirmation_phrase(gate.load_package(path), "approve")
    terminal("Sam", "", phrase)
    refuse = lambda *a, **k: pytest.fail("approving must not run or contact anything")  # noqa: E731
    for target, attr in ((subprocess, "Popen"), (socket, "socket"), (cli.os, "system")):
        monkeypatch.setattr(target, attr, refuse)
    assert cli.main(["approve", str(path)]) == 0
    assert sorted(p.name for p in tmp_path.iterdir()) == ["log.jsonl", "log.jsonl.lock", "p", "packages.jsonl", "packages.jsonl.lock"]


def test_decisions_in_the_same_moment_do_not_damage_the_log(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    log = tmp_path / "log.jsonl"
    paths = [make(tmp_path, name=f"r{i}", remediator=remediator_for("datasets/ds_umbdre_sa7v", f"a -> b{i}")) for i in range(5)]
    with ThreadPoolExecutor(5) as pool:
        list(pool.map(lambda p: decide(p, "reject", log), paths))
    assert [e["n"] for e in gate.read_log(log)] == [1, 2, 3, 4, 5]


def test_a_name_with_a_line_separator_does_not_break_the_log(tmp_path):
    log = tmp_path / "log.jsonl"
    decide(make(tmp_path), "reject", log, reviewer="Sam\u2028Reviewer")
    assert len(gate.read_log(log)) == 1


def test_there_is_one_decision_log_for_the_command(tmp_path, capsys):
    with pytest.raises(SystemExit):
        cli.main(["show", str(make(tmp_path)), "--log", str(tmp_path / "second.jsonl")])


def test_the_review_shows_warnings_alternatives_and_what_code_changed(tmp_path):
    from veritas.approval.package import render_review
    p = gate.load_package(make(tmp_path))
    p["injection_flags_seen"], p["status_label"] = ["override_instructions"], "x\x1b[2J"
    p["remediation"]["notes"] = ["risk raised by code"]
    text = render_review(p)
    assert "WARNING" in text and "override_instructions" in text and "risk raised by code" in text and "\x1b" not in text
    assert "Waiting: the failure continues" in text


def test_a_folder_named_like_a_run_file_gets_another_name():
    from veritas.approval.package import package_stem
    assert package_stem("result") == "incident_result" and package_stem("inc_1", 2) == "inc_1.r2"


# ----------------------------------------------------------------------------- the register of created packages
def edited(path):
    """The package with another change in it and a hash that fits again: what the hash inside the file cannot show."""
    p = json.loads(path.read_text(encoding="utf-8"))
    p["remediation"]["steps"][0]["proposed_change"] = "grant everything to everyone"
    p["content_sha256"] = content_hash(p)
    path.write_text(json.dumps(p), encoding="utf-8")
    return path


def test_a_package_that_was_edited_and_hashed_again_cannot_be_approved(tmp_path):
    path, log = edited(make(tmp_path)), tmp_path / "log.jsonl"
    gate.load_package(path)  # its own hash fits
    with pytest.raises(gate.GateError, match="not the package that run run-p created"):
        decide(path, "approve", log)
    assert not log.exists()
    decide(path, "reject", log)  # turning it down stays possible


def test_a_package_from_elsewhere_cannot_be_approved(tmp_path):
    path, log = make(tmp_path), tmp_path / "elsewhere" / "log.jsonl"
    with pytest.raises(gate.GateError, match="not in the register"):
        decide(path, "approve", log)


def test_the_register_is_append_only_and_notices_edits(tmp_path):
    paths = [make(tmp_path, name=n) for n in ("a", "b")]
    register = register_of(tmp_path / "log.jsonl")
    first, second = read_register(register)
    assert [first["run_id"], second["run_id"]] == ["run-a", "run-b"] and second["previous_entry_sha256"] == first["entry_sha256"]
    before = register.read_text(encoding="utf-8")
    assert register_package(gate.load_package(paths[0]), register) == first  # again: nothing is added
    assert register.read_text(encoding="utf-8") == before
    with pytest.raises(gate.GateError, match="already has a registered package"):
        register_package(gate.load_package(edited(paths[0])), register)
    register.write_text(before.replace(first["package_sha256"], gate.load_package(paths[0])["content_sha256"]), encoding="utf-8")
    with pytest.raises(gate.GateError, match="package register .* was changed: entry 1"):
        decide(paths[0], "approve", tmp_path / "log.jsonl")


def test_the_reviewer_is_told_whether_the_package_is_the_one_created(tmp_path, capsys):
    path = make(tmp_path)
    assert cli.main(["show", str(path)]) == 0 and "the one that its run created" in capsys.readouterr().out
    edited(path)
    assert cli.main(["show", str(path)]) == 0 and "NOT CONFIRMED" in capsys.readouterr().out
    assert cli.main(["approve", str(path)]) == 2 and "not the package" in capsys.readouterr().err


def test_rewriting_package_and_register_together_is_not_detected(tmp_path):
    """The limit that remains, on purpose as a test: the hashes use no key, so this must not be claimed anywhere."""
    path, log = edited(make(tmp_path)), tmp_path / "log.jsonl"
    register_of(log).write_text("", encoding="utf-8")
    register_package(gate.load_package(path), register_of(log))
    assert decide(path, "approve", log)["decision"] == "approve"
