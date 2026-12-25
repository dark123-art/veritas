"""Automatic recent-change checks, and what the planner is told when a check cannot run."""
import json

from agent_kit import copy_scenario, envelopes, run_agent
from test_agent import no_root_diag, perm_script
from veritas.bench.scenarios import by_category

CAT = "permissions_failure"


def _run(tmp_path, first, **kw):
    seen = []

    def steps(prompt, n):
        seen.append(next(e["content"] for e in envelopes(prompt) if e["attrs"]["source"] == "probe_history"))
        return {"updates": [], "action": "probe", "probes": first} if n == 0 else {"updates": [], "action": "stop"}
    script = {**perm_script(by_category(CAT), no_root_diag), "step_selector": steps}
    return seen, run_agent(CAT, script, tmp_path, **kw)


def test_recent_changes_are_checked_for_the_failing_component_and_its_direct_neighbours(tmp_path):
    _, (_, _, orch, sc) = _run(tmp_path, [])
    e = sc.truth.entities
    assert orch.neighbours() == [e["source_table"], e["target_table"]]  # not the dashboard behind the target
    before_first_step = [(h["probe"], h["params"]["entity"]) for h in orch.history][3:6]
    assert before_first_step == [("change_timeline", sc.entity), ("iam_change_events", sc.entity),
                                 ("schema_diff", e["source_table"])]  # the only one of them with recorded snapshots


def test_a_source_that_cannot_be_read_is_asked_once_and_reported(tmp_path):
    sc = by_category(CAT)
    d = copy_scenario(sc, tmp_path / "s")
    (d / "unavailable.json").write_text(json.dumps({"config_snapshots": "access denied"}), encoding="utf-8")
    _, (_, _, orch, _) = _run(tmp_path, [], scenario_dir=d)
    assert [h["params"]["entity"] for h in orch.history if h["probe"] == "schema_diff"] == [sc.entity]


def test_the_planner_is_told_why_a_check_did_not_run_and_which_names_are_valid(tmp_path):
    sc = by_category(CAT)
    e = sc.truth.entities
    dataset = e["dataset"]
    seen, (_, _, orch, _) = _run(tmp_path, [{"probe": "volume_vs_baseline", "params": {"entity": dataset}},
                                            {"probe": "change_timeline", "params": {}},
                                            {"probe": "run_history", "params": {"entity": e["source_table"]}}])
    assert dataset not in orch.inventory  # a dataset is not a component: only its tables are known
    history = json.loads(seen[1])
    refused = {h["probe"]: h["not_run"] for h in history if "not_run" in h}
    assert all(n in refused["volume_vs_baseline"] for n in (e["source_table"], e["target_table"], sc.entity))
    assert "duplicate" in refused["change_timeline"] and "its result is E-" in refused["change_timeline"]
    empty = [h for h in history if h["probe"] == "run_history" and h["params"]["entity"] == e["source_table"]]
    assert "wrong kind of component" in empty[0]["nothing_found"] and sc.entity in empty[0]["nothing_found"]


def test_names_are_offered_for_an_invented_component_too(tmp_path):
    seen, (_, _, orch, sc) = _run(tmp_path, [{"probe": "run_history", "params": {"entity": "no_such_thing"}}])
    assert "not in inventory: ['no_such_thing']. Use a known name instead, such as: " + sc.entity in json.loads(seen[1])[-1]["not_run"]
