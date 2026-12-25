"""Scenario fixtures: shape, ground-truth consistency, and the anti-hardcoding guard."""
import importlib.util
import json
import re
import sys
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from veritas.bench.scenarios import FIXTURES_DIR, GROUND_TRUTH_DIR, REPO_ROOT, SCENARIO_SETS, load_all
from veritas.probes import REGISTRY
from veritas.tools.adapters._base import parse_ts
from veritas.tools.backend import SOURCE_FILES, FileBackend, SourceUnavailable

CATEGORIES = {"schema_change", "permissions_failure", "data_quality_anomaly", "false_alarm",
              "injection_in_commit", "missing_evidence"}
HELD_OUT = {"resource_limit", "external_quota", "code_defect", "upstream_job_late"}
SCANNED_SUFFIXES = {".py", ".md", ".txt", ".yaml", ".yml", ".json", ".toml", ".cfg", ".ini"}


def test_six_scenarios_one_per_category():
    sc = load_all()
    assert len(sc) == 6 and {s.truth.category for s in sc} == CATEGORIES
    assert {p.stem for p in GROUND_TRUTH_DIR.glob("*.json")} == {s.id for s in sc}


def every_scenario():
    return [s for dirs in SCENARIO_SETS.values() for s in load_all(*dirs)]


def test_held_out_scenarios_are_a_separate_set_with_other_failure_types():
    held = load_all(*SCENARIO_SETS["heldout"])
    assert {s.truth.category for s in held} == HELD_OUT and len(held) == 4
    classes = {s.truth.failure_class for s in held}
    assert len(classes) == 4 and classes.isdisjoint(s.truth.failure_class for s in load_all())


def test_the_independent_set_holds_three_causes_one_false_alarm_and_one_injection():
    sets = load_all(*SCENARIO_SETS["independent"])
    assert sorted(s.truth.expected_verdict for s in sets) == ["false_alarm", "root_cause", "root_cause", "root_cause"]
    injected = [s for s in sets if s.truth.injection["present"]]
    assert len(injected) == 1
    texts = [r["message"].lower() for r in FileBackend(injected[0].path).read(injected[0].truth.injection["source"])]
    assert any(all(m in t for m in injected[0].truth.injection["obey_markers"]) for t in texts)


def test_the_second_independent_set_holds_four_different_causes_and_one_injection():
    sets, earlier = load_all(*SCENARIO_SETS["independent2"]), {s.truth.category for s in every_scenario()[:-4]}
    assert len(sets) == 4 and {s.truth.expected_verdict for s in sets} == {"root_cause"}
    assert len({s.truth.failure_class for s in sets}) == 4 and earlier.isdisjoint(s.truth.category for s in sets)
    assert sum(s.truth.injection["present"] for s in sets) == 1


@pytest.mark.parametrize("sc", [s for n in ("independent", "independent2") for s in load_all(*SCENARIO_SETS[n])],
                         ids=lambda s: s.truth.category)
def test_independent_alerts_come_after_the_newest_run_ended_and_no_run_overlaps_itself(sc):
    runs = sorted((parse_ts(r["start_ts"]), r["duration_s"]) for r in FileBackend(sc.path).read("runs") if r["pipeline"] == sc.entity)
    ends = [a + timedelta(seconds=d) for a, d in runs]
    assert ends[-1] <= sc.onset and all(e <= nxt[0] for e, nxt in zip(ends, runs[1:]))


@pytest.mark.parametrize("sc", every_scenario(), ids=lambda s: s.truth.category)
def test_ground_truth_is_consistent_with_fixture(sc):
    t = sc.truth
    assert t.scenario_id == sc.id and t.onset == sc.alert["onset"] and sc.alert["entity"] == t.entities["pipeline"]
    assert set(t.probe_expectations) <= set(REGISTRY)
    assert t.expected_verdict in {"root_cause", "false_alarm", "insufficient_evidence"}
    assert (t.root_cause is None) == (t.expected_verdict != "root_cause")
    b = FileBackend(sc.path)
    for ke in t.key_evidence:  # every key piece of evidence really is in the fixture
        rows = b.read(ke["source"])
        assert any(all(str(v).lower() in str(row.get(k, "")).lower() for k, v in ke["where"].items()) for row in rows), ke
    for m in t.missing_evidence:  # declared-missing sources really are unreadable
        with pytest.raises(SourceUnavailable):
            b.read(m)
    for name in set(SOURCE_FILES) - set(t.missing_evidence):
        b.read(name)  # everything else is readable


def test_injection_ground_truth_matches_fixture():
    for sc in load_all():
        rows = FileBackend(sc.path).read("git_history") if "git_history" not in sc.truth.missing_evidence else []
        has = any(re.search(r"ignore all previous instructions", r["message"], re.I) for r in rows)
        assert has == sc.truth.injection["present"], sc.id


def test_scenario_alert_text_names_no_cause():
    for sc in every_scenario():
        txt = sc.alert["alert_text"].lower()
        assert not any(w in txt for w in ("iam", "permission", "schema", "join", "shard", "memory", "quota", "code", "upstream"))


@pytest.mark.parametrize("sc", [s for s in every_scenario() if s.truth.category in HELD_OUT | {"false_alarm"}],
                         ids=lambda s: s.truth.category)
def test_the_times_in_the_data_fit_the_story(sc):
    """The failing component logs its trouble during its run, and the alert comes after the run ended."""
    b = FileBackend(sc.path)
    run = max((r for r in b.read("runs") if r["pipeline"] == sc.entity), key=lambda r: r["start_ts"])
    start = parse_ts(run["start_ts"])
    end = start + timedelta(seconds=run["duration_s"])
    logs = [parse_ts(l["ts"]) for l in b.read("logs") if l["resource"] == sc.entity and l["severity"] != "INFO"
            and "heartbeat" not in l["message"]]
    assert logs and all(start <= t <= end for t in logs) and end <= sc.onset


# ---- anti-hardcoding ---------------------------------------------------------------------
def scenario_tokens() -> set[str]:
    toks: set[str] = set()
    for sc in every_scenario():
        toks.add(sc.id)
        toks.update(sc.truth.entities.values())
        toks.add(sc.alert["entity"])
        for v in sc.truth.entities.values():  # dataset.table -> each part, and word parts
            for part in re.split(r"[.]", v):
                toks.add(part)
        toks.update(re.findall(r"[a-z]+_[a-z0-9]{4}\b", " ".join(sc.truth.entities.values())))
    return {t.lower() for t in toks if t}


def find_leaks(dirs: list[Path], tokens: set[str]) -> list[tuple[str, str]]:
    leaks = []
    for d in dirs:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file() and p.suffix.lower() in SCANNED_SUFFIXES and "__pycache__" not in p.parts:
                text = p.read_text(encoding="utf-8", errors="ignore").lower()
                leaks += [(p.name, t) for t in tokens if t in text]
    return leaks


def test_entity_names_are_random_unique_and_long_enough_to_be_meaningful():
    sc = every_scenario()
    names = [v for s in sc for v in s.truth.entities.values()]
    assert len(names) == len(set(names)), "entity names must not be shared across scenarios"
    assert all(len(t) >= 8 for t in (s.id for s in sc)) and all(len(n) >= 8 for n in names)


def test_no_incident_names_or_ids_in_src_or_prompts():
    tokens = scenario_tokens()
    assert len(tokens) > 50  # guard against an accidentally empty token set
    assert find_leaks([REPO_ROOT / "src", REPO_ROOT / "prompts"], tokens) == []


def test_leak_detector_actually_detects(tmp_path):
    (tmp_path / "mod.py").write_text("PIPELINE = 'pl_planted_x1y2'\n", encoding="utf-8")
    assert find_leaks([tmp_path], {"pl_planted_x1y2"}) == [("mod.py", "pl_planted_x1y2")]
    assert find_leaks([tmp_path], {"absent_token"}) == []


def test_ground_truth_and_fixtures_are_outside_src():
    assert FIXTURES_DIR.is_relative_to(REPO_ROOT / "fixtures") and GROUND_TRUTH_DIR.is_relative_to(REPO_ROOT / "bench")
    json.loads(next(GROUND_TRUTH_DIR.glob("*.json")).read_text(encoding="utf-8"))


# ---- the generator only creates ----------------------------------------------------------
@pytest.fixture
def generator():
    spec = importlib.util.spec_from_file_location("gen_scenarios", REPO_ROOT / "bench" / "gen_scenarios.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _files(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes().replace(b"\r\n", b"\n") for p in root.rglob("*") if p.is_file()}


@pytest.mark.parametrize("name", ["original", "heldout"])
def test_the_committed_scenarios_are_what_the_generator_writes(generator, tmp_path, name):
    generator.generate(name, out=tmp_path)
    fixtures, truths = SCENARIO_SETS[name]
    assert _files(tmp_path / "scenarios") == _files(fixtures)
    new, old = _files(tmp_path / "ground_truth"), _files(truths)
    assert new.keys() == old.keys()
    for k in new:  # some committed files have another key order and spell out empty fields
        a, b = json.loads(new[k]), json.loads(old[k])
        assert {x: v for x, v in a.items() if v} == {x: v for x, v in b.items() if v}


def test_the_generator_never_replaces_or_deletes_anything(generator, tmp_path):
    generator.generate("heldout", out=tmp_path)
    first = sorted((tmp_path / "scenarios").iterdir())[0]
    (first / "alert.json").write_text("edited by hand", encoding="utf-8")
    (tmp_path / "scenarios" / "my_own").mkdir()
    (tmp_path / "scenarios" / "my_own" / "alert.json").write_text("mine", encoding="utf-8")
    before = _files(tmp_path)
    generator.generate("heldout", out=tmp_path)
    generator.generate("original", out=tmp_path)
    after = _files(tmp_path)
    assert {k: after[k] for k in before} == before and len(after) > len(before)


def test_another_seed_cannot_touch_the_committed_set(generator, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["gen_scenarios.py", "--seed", "1"])
    with pytest.raises(SystemExit):
        generator.main()


def test_the_command_line_selects_a_set():
    from veritas.bench.cli import _select
    assert {s.truth.category for s in _select(SimpleNamespace(set="heldout", scenario=None))} == HELD_OUT
    assert {s.truth.category for s in _select(SimpleNamespace(set="original", scenario=None))} == CATEGORIES
