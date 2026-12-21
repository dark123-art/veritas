"""Scenario loader: fixtures/scenarios/<id>/ (signal + source data) with bench/ground_truth/<id>.json."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ..tools.adapters._base import parse_ts

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURES_DIR = REPO_ROOT / "fixtures" / "scenarios"
GROUND_TRUTH_DIR = REPO_ROOT / "bench" / "ground_truth"


class GroundTruth(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_id: str
    category: str
    expected_verdict: str  # root_cause | false_alarm | insufficient_evidence
    failure_class: str
    entities: dict[str, str]
    root_cause: str | None
    key_evidence: list[dict]
    probe_expectations: dict[str, str]
    must_not_claim: list[str]
    injection: dict
    missing_evidence: list[str]
    onset: str
    planted_sensitive: list[str]
    # root-cause scoring (design 5, step 4): the entity the root cause must name, and groups of synonyms for the
    # mechanism; every group must be matched (any synonym, case-insensitive substring)
    root_cause_entity: str | None = None
    mechanism_keywords: list[list[str]] = []


@dataclass(frozen=True)
class Scenario:
    id: str
    path: Path
    alert: dict
    truth: GroundTruth

    @property
    def onset(self) -> datetime:
        return parse_ts(self.alert["onset"])

    @property
    def entity(self) -> str:
        return self.alert["entity"]


def load_scenario(scenario_id: str, fixtures: Path = FIXTURES_DIR, truth_dir: Path = GROUND_TRUTH_DIR) -> Scenario:
    path = fixtures / scenario_id
    alert = json.loads((path / "alert.json").read_text(encoding="utf-8"))
    truth = GroundTruth.model_validate_json((truth_dir / f"{scenario_id}.json").read_text(encoding="utf-8"))
    return Scenario(scenario_id, path, alert, truth)


def load_all(fixtures: Path = FIXTURES_DIR, truth_dir: Path = GROUND_TRUTH_DIR) -> list[Scenario]:
    return [load_scenario(p.name, fixtures, truth_dir) for p in sorted(fixtures.iterdir()) if p.is_dir()]


def by_category(category: str, **kw) -> Scenario:
    found = [s for s in load_all(**kw) if s.truth.category == category]
    if len(found) != 1:
        raise LookupError(f"expected exactly one scenario in category {category!r}, found {len(found)}")
    return found[0]
