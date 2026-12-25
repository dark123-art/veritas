"""One new folder per run: ``traces/runs/<run id>/`` holds that run's trace, result, package and status views.

A run ID is the incident name (with its revision), the UTC start time and a random suffix. The folder must not exist
yet, and the files in it are opened for creation only, so no run can replace what an earlier one wrote.
"""
from __future__ import annotations

import json
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path

RESULT = "result.json"
BENCH_COMMANDS = ("demo", "bench")


def new_run(name: str, root: Path) -> tuple[str, Path]:
    """A fresh run ID and its folder."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f")[:-3] + "Z"
    run_id = f"{name}-{stamp}-{secrets.token_hex(3)}"
    path = Path(root) / run_id
    path.mkdir(parents=True, exist_ok=False)
    return run_id, path


def create_text(path: Path, text: str) -> None:
    """Write a new file. Raises FileExistsError instead of replacing one."""
    with Path(path).open("x", encoding="utf-8", newline="\n") as f:
        f.write(text)


def save_result(summary: dict) -> Path:
    path = Path(summary["run_dir"]) / RESULT
    create_text(path, json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    return path


def _read(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None  # an interrupted run may leave a partial file


def saved_results(tag: str, root: Path, legacy: Path) -> dict[str, dict]:
    """scenario id -> newest result of demo or bench for this model tag. ``legacy`` holds results from before run
    folders existed (one file per scenario); they are read, never written."""
    out = {}
    for p in sorted((Path(legacy) / tag).glob("*.json")):
        s = _read(p)
        if s:
            out[s["scenario_id"]] = s
    runs = [s for p in Path(root).glob(f"*/{RESULT}") if (s := _read(p))]
    for s in sorted(runs, key=lambda s: s["started_at"]):
        if s["command"] in BENCH_COMMANDS and s["model_tag"] == tag:
            out[s["scenario_id"]] = s
    return out


def find_follow_up(stem: str, package_sha256: str, root: Path) -> Path | None:
    """The package of an earlier follow-up to this exact package, if there is one."""
    for p in sorted(Path(root).glob("*/*.json")):
        if re.fullmatch(re.escape(stem) + r"\.json", p.name):
            s = _read(p)
            if s and (s.get("previous_investigation") or {}).get("package_sha256") == package_sha256:
                return p
    return None
