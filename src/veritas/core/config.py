"""Loader for config/models.yaml, the ONLY place model IDs are configured."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

REQUIRED_ROLES = ("triage", "hypothesis", "step_selector", "diagnoser", "verifier", "remediator")
PROVIDERS = ("anthropic", "openai_compatible")
_ENV_NAME = re.compile(r"^[A-Z_][A-Z0-9_]{0,63}$")
DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "models.yaml"


class ConfigError(ValueError):
    """Raised when models.yaml is missing, malformed or invalid."""


def is_local_url(url: str) -> bool:
    """True for loopback hosts only (no API key required there, e.g. a local Ollama server)."""
    host = (urlsplit(url).hostname or "").lower()
    return host in ("localhost", "127.0.0.1", "::1") or host.endswith(".localhost")


class RoleConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    model: str = Field(min_length=1)
    temperature: float = Field(ge=0, le=2)
    top_p: float = Field(gt=0, le=1)
    seed: int
    # Per-role provider selection. None -> the top-level `provider` default.
    provider: Literal["anthropic", "openai_compatible"] | None = None
    base_url: str | None = None      # openai_compatible only, e.g. https://api.groq.com/openai/v1
    api_key_env: str | None = None   # NAME of the env var holding the key (never the key itself)
    send_seed: bool = True           # openai_compatible only: set false if the endpoint rejects `seed`
    send_json_mode: bool = True      # openai_compatible only: ask for response_format json_object on JSON roles;
                                     # set false if the endpoint rejects `response_format`

    @field_validator("api_key_env")
    @classmethod
    def _env_name(cls, v: str | None) -> str | None:
        if v is not None and not _ENV_NAME.match(v):
            raise ValueError("api_key_env must be an UPPER_CASE environment variable NAME, not a key")
        return v

    @field_validator("base_url")
    @classmethod
    def _url(cls, v: str | None) -> str | None:
        if v is None:
            return v
        u = urlsplit(v)
        if u.scheme not in ("http", "https") or not u.hostname:
            raise ValueError("base_url must be an http(s) URL")
        if u.username or u.password or u.query or u.fragment:
            raise ValueError("base_url must not contain credentials, a query string or a fragment")
        return v.rstrip("/")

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
    provider: Literal["anthropic", "openai_compatible"] = "anthropic"  # default for roles
    calibration_version: str
    roles: dict[str, RoleConfig]
    config_sha256: str = ""  # filled by load_config; not part of the YAML

    @model_validator(mode="after")
    def _all_roles(self):
        for name, r in self.roles.items():
            eff = r.provider or self.provider
            if eff == "openai_compatible":
                if not r.base_url:
                    raise ValueError(f"role {name!r}: openai_compatible requires base_url")
                if not r.api_key_env and not is_local_url(r.base_url):
                    raise ValueError(f"role {name!r}: api_key_env is required for non-local base_url")
            elif r.base_url or r.api_key_env:
                raise ValueError(f"role {name!r}: base_url/api_key_env only apply to openai_compatible")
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
