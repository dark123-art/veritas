"""Loader for config/models.yaml, the ONLY place model IDs are configured."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

REQUIRED_ROLES = ("triage", "hypothesis", "step_selector", "diagnoser", "verifier")
DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "models.yaml"


class ConfigError(ValueError):
    """Raised when models.yaml is missing, malformed or invalid."""


class RoleConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    model: str = Field(min_length=1)
    temperature: float = Field(ge=0, le=2)
    top_p: float = Field(gt=0, le=1)
    seed: int

    @field_validator("model")
    @classmethod
    def _pinned(cls, v: str) -> str:
        if v.strip() != v or any(c.isspace() for c in v):
            raise ValueError("model id must not contain whitespace")
        if "latest" in v.lower():
            raise ValueError("model id must be a pinned string, not an alias like 'latest'")
        return v


class ModelsConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    version: int
    provider: Literal["anthropic"] = "anthropic"  # only Anthropic is supported
    calibration_version: str
    roles: dict[str, RoleConfig]
    config_sha256: str = ""  # filled by load_config; not part of the YAML

    @model_validator(mode="after")
    def _all_roles(self):
        missing = [r for r in REQUIRED_ROLES if r not in self.roles]
        if missing:
            raise ValueError(f"missing roles in models.yaml: {missing}")
        unknown = [r for r in self.roles if r not in REQUIRED_ROLES]
        if unknown:
            raise ValueError(f"unknown roles in models.yaml: {unknown}")
        return self

    def model_ids(self) -> dict[str, str]:
        return {role: cfg.model for role, cfg in self.roles.items()}

    def sampling(self) -> dict[str, dict]:
        return {
            role: {"temperature": c.temperature, "top_p": c.top_p, "seed": c.seed}
            for role, c in self.roles.items()
        }


def load_config(path: str | Path | None = None) -> ModelsConfig:
    p = Path(path) if path is not None else DEFAULT_CONFIG_PATH
    try:
        raw = p.read_bytes()
    except OSError as e:
        raise ConfigError(f"cannot read config {p}: {e}") from e
    try:
        data = yaml.safe_load(raw)
    except yaml.YAMLError as e:
        raise ConfigError(f"malformed YAML in {p}: {e}") from e
    if not isinstance(data, dict):
        raise ConfigError(f"{p} must contain a mapping at top level")
    if "config_sha256" in data:
        raise ConfigError("config_sha256 is computed, not configured")
    data["config_sha256"] = hashlib.sha256(raw).hexdigest()
    try:
        return ModelsConfig.model_validate(data)
    except ValueError as e:
        raise ConfigError(f"invalid config {p}: {e}") from e
