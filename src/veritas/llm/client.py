"""Single gateway for LLM calls (Anthropic only).

* provider / model / sampling come from config/models.yaml; env vars may override
  (``VERITAS_LLM_PROVIDER``, ``VERITAS_MODEL_<ROLE>``). The effective model is always traced.
* Every prompt is masked (secrets/PII) before it can reach a provider or a recording.
* Every call, including cache hits and failures, appends one line to ``traces/usage.jsonl``.
* Modes (``VERITAS_LLM_MODE`` or ``mode=``): ``replay`` (default, cache only, a miss is an error,
  the network is never touched), ``record`` (cache hit else live call, then store), ``live``
  (always live, nothing stored).
* The API key comes from ``ANTHROPIC_API_KEY`` or a ``.env`` file and is never logged or repr'd.
  The Anthropic API has no sampling-seed parameter: the seed is recorded in the trace and the
  cache key but cannot change provider-side sampling; replay is what makes runs deterministic.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

from veritas.core.config import ModelsConfig, load_config
from veritas.firewall.redact import Masker

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TRACE_PATH = ROOT / "traces" / "usage.jsonl"
DEFAULT_CACHE_DIR = ROOT / "fixtures" / "recordings" / "llm"
MODES = ("replay", "record", "live")


class LLMError(RuntimeError):
    """Base class for client errors."""


class ReplayMiss(LLMError):
    """Replay mode found no recording for this request."""


class MissingApiKey(LLMError):
    pass


@dataclass(frozen=True)
class ToolCall:
    id: str
    name: str
    input: dict[str, Any]


@dataclass
class LLMResponse:
    text: str
    tool_calls: list[ToolCall]
    input_tokens: int
    output_tokens: int
    stop_reason: str | None
    model: str
    prompt_hash: str
    cache_key: str
    cached: bool = False

    def to_json(self) -> dict[str, Any]:
        d = asdict(self)
        d.pop("cached")
        return d

    @classmethod
    def from_json(cls, d: dict[str, Any], *, cached: bool) -> "LLMResponse":
        return cls(
            text=d["text"],
            tool_calls=[ToolCall(**t) for t in d["tool_calls"]],
            input_tokens=d["input_tokens"], output_tokens=d["output_tokens"],
            stop_reason=d.get("stop_reason"), model=d["model"],
            prompt_hash=d["prompt_hash"], cache_key=d["cache_key"], cached=cached,
        )


class Provider(Protocol):
    def create(self, *, model: str, system: str, messages: list[dict], tools: list[dict] | None,
               max_tokens: int, temperature: float, top_p: float) -> dict[str, Any]:
        """Return {text, tool_calls:[{id,name,input}], input_tokens, output_tokens, stop_reason}."""


# ---------------------------------------------------------------- key handling
def read_dotenv(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError:
        return out
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[7:].lstrip()
        k, _, v = line.partition("=")
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        out[k.strip()] = v
    return out


def get_env(name: str, dotenv_path: Path | None = None) -> str | None:
    """Process env wins; falls back to .env in the repo root."""
    v = os.environ.get(name)
    if v:
        return v
    return read_dotenv(dotenv_path or ROOT / ".env").get(name) or None


class AnthropicProvider:
    def __init__(self, api_key: str, timeout: float = 120.0):
        self._api_key = api_key
        self._timeout = timeout
        self._client: Any = None

    def __repr__(self) -> str:
        return "AnthropicProvider(api_key=<hidden>)"

    def _sdk(self) -> Any:
        if self._client is None:
            try:
                import anthropic
            except ImportError as e:  # pragma: no cover
                raise LLMError("the 'anthropic' package is not installed; run `python run.py setup`") from e
            self._client = anthropic.Anthropic(api_key=self._api_key, timeout=self._timeout)
        return self._client

    def create(self, *, model, system, messages, tools, max_tokens, temperature, top_p):
        kw: dict[str, Any] = dict(model=model, messages=messages, max_tokens=max_tokens,
                                  temperature=temperature)
        if system:
            kw["system"] = system
        if tools:
            kw["tools"] = tools
        if top_p < 1.0:  # some models reject temperature+top_p together; only send top_p when it matters
            kw["top_p"] = top_p
        try:
            resp = self._sdk().messages.create(**kw)
        except Exception as e:  # never let the key leak through an SDK error string
            raise LLMError(str(e).replace(self._api_key, "<redacted>")) from None
        text, calls = [], []
        for b in resp.content:
            if getattr(b, "type", None) == "text":
                text.append(b.text)
            elif getattr(b, "type", None) == "tool_use":
                calls.append({"id": b.id, "name": b.name, "input": dict(b.input)})
        return {"text": "".join(text), "tool_calls": calls,
                "input_tokens": resp.usage.input_tokens, "output_tokens": resp.usage.output_tokens,
                "stop_reason": resp.stop_reason}


_CACHE_MASKER = Masker(b"veritas-replay-cache-v1")


def _canon(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str)


def _sha(obj: Any) -> str:
    return hashlib.sha256(_canon(obj).encode("utf-8")).hexdigest()


class LLMClient:
    def __init__(
        self,
        config: ModelsConfig | None = None,
        *,
        mode: str | None = None,
        provider: Provider | None = None,
        trace_path: Path | str | None = None,
        cache_dir: Path | str | None = None,
        masker: Masker | None = None,
        dotenv_path: Path | None = None,
    ):
        self.config = config or load_config()
        self.mode = (mode or os.environ.get("VERITAS_LLM_MODE") or "replay").lower()
        if self.mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}, got {self.mode!r}")
        self.provider_name = (os.environ.get("VERITAS_LLM_PROVIDER") or self.config.provider).lower()
        if self.provider_name != "anthropic":
            raise ValueError(f"unsupported provider {self.provider_name!r}; only 'anthropic'")
        self._provider = provider
        self._dotenv = dotenv_path
        self.trace_path = Path(trace_path) if trace_path else DEFAULT_TRACE_PATH
        self.cache_dir = Path(cache_dir) if cache_dir else DEFAULT_CACHE_DIR
        self.masker = masker or Masker()

    # -- settings
    def role_settings(self, role: str) -> dict[str, Any]:
        if role not in self.config.roles:
            raise KeyError(f"unknown role {role!r}")
        r = self.config.roles[role]
        model = os.environ.get(f"VERITAS_MODEL_{role.upper()}") or r.model
        if any(c.isspace() for c in model) or "latest" in model.lower():
            raise ValueError("model id must be a pinned string")
        return {"model": model, "temperature": r.temperature, "top_p": r.top_p, "seed": r.seed}

    def _live_provider(self, model: str) -> Provider:
        if "PLACEHOLDER" in model.upper():
            raise LLMError(f"model {model!r} is a placeholder; pin a real model id in config/models.yaml")
        if self._provider is None:
            key = get_env("ANTHROPIC_API_KEY", self._dotenv)
            if not key:
                raise MissingApiKey("ANTHROPIC_API_KEY not set in environment or .env")
            self._provider = AnthropicProvider(key)
        return self._provider

    # -- main entry
    def complete(self, role: str, *, system: str = "", messages: list[dict],
                 tools: list[dict] | None = None, max_tokens: int = 4096) -> LLMResponse:
        s = self.role_settings(role)
        system_m = self.masker.mask_text(system)
        messages_m = self.masker.mask_obj(messages)
        # Hash a copy masked with a FIXED key, so recordings stay valid across runs even though the
        # send-time masker uses a fresh per-run key. Only the hash is kept, never this copy.
        prompt_hash = _sha({"system": _CACHE_MASKER.mask_text(system),
                            "messages": _CACHE_MASKER.mask_obj(messages), "tools": tools or []})
        cache_key = _sha({"prompt": prompt_hash, "model": s["model"], "max_tokens": max_tokens,
                          "temperature": s["temperature"], "top_p": s["top_p"], "seed": s["seed"]})
        t0 = time.perf_counter()
        resp: LLMResponse | None = None
        err: BaseException | None = None
        try:
            resp = self._dispatch(s, system_m, messages_m, tools, max_tokens, prompt_hash, cache_key)
            return resp
        except BaseException as e:
            err = e
            raise
        finally:
            self._trace(role, s, prompt_hash, cache_key, resp, err, (time.perf_counter() - t0) * 1000)

    def _dispatch(self, s, system, messages, tools, max_tokens, prompt_hash, cache_key) -> LLMResponse:
        path = self.cache_dir / f"{cache_key}.json"
        if self.mode in ("replay", "record") and path.exists():
            return LLMResponse.from_json(json.loads(path.read_text(encoding="utf-8")), cached=True)
        if self.mode == "replay":
            raise ReplayMiss(f"no recording for request {cache_key[:12]} (prompt {prompt_hash[:12]}); "
                             f"record it with VERITAS_LLM_MODE=record")
        provider = self._live_provider(s["model"])
        raw = provider.create(model=s["model"], system=system, messages=messages, tools=tools,
                              max_tokens=max_tokens, temperature=s["temperature"], top_p=s["top_p"])
        resp = LLMResponse(
            text=raw["text"], tool_calls=[ToolCall(**t) for t in raw["tool_calls"]],
            input_tokens=int(raw["input_tokens"]), output_tokens=int(raw["output_tokens"]),
            stop_reason=raw.get("stop_reason"), model=s["model"], prompt_hash=prompt_hash,
            cache_key=cache_key,
        )
        if self.mode == "record":
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(resp.to_json(), indent=2, ensure_ascii=False), encoding="utf-8")
            tmp.replace(path)
        return resp

    def _trace(self, role, s, prompt_hash, cache_key, resp, err, latency_ms) -> None:
        rec = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "role": role, "provider": self.provider_name, "model": s["model"], "mode": self.mode,
            "prompt_hash": prompt_hash, "cache_key": cache_key, "seed": s["seed"],
            "temperature": s["temperature"], "top_p": s["top_p"],
            "input_tokens": resp.input_tokens if resp else 0,
            "output_tokens": resp.output_tokens if resp else 0,
            "tool_calls": [{"id": t.id, "name": t.name, "args_sha256": _sha(t.input)}
                           for t in (resp.tool_calls if resp else [])],
            "cached": bool(resp and resp.cached),
            "latency_ms": round(latency_ms, 2),
            "status": "error" if err else "ok",
            "error": type(err).__name__ if err else None,
        }
        self.trace_path.parent.mkdir(parents=True, exist_ok=True)
        with self.trace_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
