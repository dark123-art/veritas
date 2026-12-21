"""Run manifest: reproducibility record built up during a run."""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from .. import __version__
from ..models import RunManifest
from .config import ModelsConfig


def canonical_json(obj: Any) -> str:
    """Deterministic JSON: sorted keys, no whitespace variance."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def sha256_hex(data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def hash_prompts(prompts_dir: str | Path) -> dict[str, str]:
    """sha256 of every *.md template in prompts_dir, keyed by file stem."""
    d = Path(prompts_dir)
    return {p.stem: sha256_hex(p.read_bytes()) for p in sorted(d.glob("*.md"))} if d.is_dir() else {}


def current_git_sha(cwd: str | Path | None = None) -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=cwd, capture_output=True, text=True, timeout=10
        )
        sha = out.stdout.strip()
        return sha if out.returncode == 0 and sha else "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


class ToolCallRecord(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    seq: int
    tool: str
    params_sha256: str
    at: datetime
    ok: bool
    evidence_id: str | None = None


class ManifestBuilder:
    """Collects run facts; `finish()` produces the immutable RunManifest."""

    def __init__(
        self,
        run_id: str,
        config: ModelsConfig,
        *,
        prompt_sha256: dict[str, str] | None = None,
        probe_versions: dict[str, str] | None = None,
        tool_mode: Literal["live", "replay"] = "replay",
        budget: dict[str, float] | None = None,
        git_sha: str | None = None,
        started_at: datetime | None = None,
    ) -> None:
        self.run_id = run_id
        self.config = config
        self.prompt_sha256 = dict(prompt_sha256 or {})
        self.probe_versions = dict(probe_versions or {})
        self.tool_mode = tool_mode
        self.budget = dict(budget or {})
        self.git_sha = git_sha if git_sha is not None else current_git_sha()
        self.started_at = started_at or datetime.now(timezone.utc)
        self.tokens: dict[str, int] = {}
        self.tool_call_log: list[ToolCallRecord] = []

    def record_tool_call(
        self, tool: str, params: dict, *, ok: bool = True, evidence_id: str | None = None,
        at: datetime | None = None,
    ) -> ToolCallRecord:
        rec = ToolCallRecord(
            seq=len(self.tool_call_log) + 1,
            tool=tool,
            params_sha256=sha256_hex(canonical_json(params)),
            at=at or datetime.now(timezone.utc),
            ok=ok,
            evidence_id=evidence_id,
        )
        self.tool_call_log.append(rec)
        return rec

    def add_tokens(self, role: str, n: int) -> None:
        if n < 0:
            raise ValueError("token count must be non-negative")
        self.tokens[role] = self.tokens.get(role, 0) + n

    def finish(self, finished_at: datetime | None = None) -> RunManifest:
        return RunManifest(
            run_id=self.run_id,
            veritas_version=__version__,
            git_sha=self.git_sha,
            models=self.config.model_ids(),
            prompt_sha256=self.prompt_sha256,
            sampling=self.config.sampling(),
            config_sha256=self.config.config_sha256,
            probe_versions=self.probe_versions,
            calibration_version=self.config.calibration_version,
            tool_mode=self.tool_mode,
            started_at=self.started_at,
            finished_at=finished_at or datetime.now(timezone.utc),
            tool_calls=len(self.tool_call_log),
            tokens=dict(self.tokens),
            budget=self.budget,
        )
