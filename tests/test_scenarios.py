"""Scenario fixtures: shape, ground-truth consistency, and the anti-hardcoding guard."""
import json
import re
from pathlib import Path

import pytest

from veritas.bench.scenarios import FIXTURES_DIR, GROUND_TRUTH_DIR, REPO_ROOT, load_all
from veritas.probes import REGISTRY
from veritas.tools.backend import SOURCE_FILES, FileBackend, SourceUnavailable

CATEGORIES = {"schema_change", "permissions_failure", "data_quality_anomaly", "false_alarm",
              "injection_in_commit", "missing_evidence"}
SCANNED_SUFFIXES = {".py", ".md", ".txt", ".yaml", ".yml", ".json", ".toml", ".cfg", ".ini"}


def test_six_scenarios_one_per_category():
    sc = load_all()
    assert len(sc) == 6 and {s.truth.category for s in sc} == CATEGORIES
    assert {p.stem for p in GROUND_TRUTH_DIR.glob("*.json")} == {s.id for s in sc}


@pytest.mark.parametrize("sc", load_all(), ids=lambda s: s.truth.category)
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
    for sc in load_all():
        txt = sc.alert["alert_text"].lower()
        assert not any(w in txt for w in ("iam", "permission", "schema", "join", "shard"))


# ---- anti-hardcoding ---------------------------------------------------------------------
def scenario_tokens() -> set[str]:
    toks: set[str] = set()
    for sc in load_all():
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
    sc = load_all()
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
