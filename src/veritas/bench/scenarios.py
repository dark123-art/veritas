"""Scenario loader: fixtures/scenarios/<id>/ (signal + source data) with bench/ground_truth/<id>.json."""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from ..tools.adapters._base import parse_ts
from ..tools.backend import SOURCE_FILES, UNAVAILABLE_FILE, FileBackend, SourceUnavailable

REPO_ROOT = Path(__file__).resolve().parents[3]
FIXTURES_DIR = REPO_ROOT / "fixtures" / "scenarios"
GROUND_TRUTH_DIR = REPO_ROOT / "bench" / "ground_truth"
# name -> (scenario folders, ground truth). Each set is always reported on its own. The authors of the "independent" sets had not
# read the agent's code or prompts. The agent was later changed because of what went wrong on the first of them.
SCENARIO_SETS = {"original": (FIXTURES_DIR, GROUND_TRUTH_DIR),
                 "heldout": (REPO_ROOT / "fixtures" / "heldout", REPO_ROOT / "bench" / "heldout_ground_truth"),
                 "independent": (REPO_ROOT / "fixtures" / "independent", REPO_ROOT / "bench" / "independent_ground_truth"),
                 "independent2": (REPO_ROOT / "fixtures" / "independent2", REPO_ROOT / "bench" / "independent2_ground_truth")}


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
    truth: GroundTruth | None  # None for a user's own incident folder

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
    """Every folder in ``fixtures`` that has ground truth; the others are skipped with a message."""
    out = []
    for p in sorted(fixtures.iterdir()):
        if not p.is_dir():
            continue
        if not (truth_dir / f"{p.name}.json").is_file():
            print(f"skipping {p.name}: no ground truth ({p.name}.json); use `run.py investigate` for it",
                  file=sys.stderr)
            continue
        out.append(load_scenario(p.name, fixtures, truth_dir))
    return out


class IncidentError(ValueError):
    """An incident folder that cannot be investigated; the message is meant for the user."""


def _read_object(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))  # -sig: Windows editors may add a BOM
    except json.JSONDecodeError as e:
        raise IncidentError(f"{path.name} is not valid JSON (line {e.lineno}, column {e.colno}: {e.msg})") from e
    except (OSError, UnicodeDecodeError) as e:
        raise IncidentError(f"{path.name} cannot be read as UTF-8 text: {e}") from e
    if not isinstance(data, dict):
        raise IncidentError(f"{path.name} must contain a JSON object")
    return data


def load_incident(folder: Path) -> Scenario:
    """A folder with alert.json plus source files, and no ground truth."""
    path = Path(folder).resolve()
    if not path.is_dir():
        raise IncidentError(f"incident folder not found: {path}")
    if not (path / "alert.json").is_file():
        raise IncidentError(f"alert.json not found in {path}")
    alert = _read_object(path / "alert.json")
    if not isinstance(alert.get("entity"), str) or not alert["entity"].strip():
        raise IncidentError('alert.json needs "entity": a non-empty string')
    if not alert["entity"].isprintable() or len(alert["entity"]) > 300:
        raise IncidentError('alert.json "entity" must be one line of at most 300 printable characters')
    if not alert.get("onset"):
        raise IncidentError('alert.json needs "onset": an ISO-8601 time such as "2026-01-31T06:20:00Z"')
    try:
        parse_ts(alert["onset"])
    except ValueError as e:
        raise IncidentError(f'alert.json "onset" is not an ISO-8601 time: {alert["onset"]!r}') from e
    if (path / UNAVAILABLE_FILE).is_file():
        _read_object(path / UNAVAILABLE_FILE)
    return Scenario(path.name or "incident", path, alert, None)


def unobservable_sources(folder: Path) -> dict[str, str]:
    """source name -> why it cannot be read."""
    backend, out = FileBackend(folder), {}
    for source in SOURCE_FILES:
        try:
            backend.read(source)
        except SourceUnavailable as e:
            out[source] = str(e)
    return out


def by_category(category: str, **kw) -> Scenario:
    found = [s for s in load_all(**kw) if s.truth.category == category]
    if len(found) != 1:
        raise LookupError(f"expected exactly one scenario in category {category!r}, found {len(found)}")
    return found[0]
