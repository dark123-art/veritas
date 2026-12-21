"""Single gateway for LLM calls (Anthropic, or any OpenAI-compatible chat-completions endpoint).

* provider / model / sampling come from config/models.yaml, per role (``provider: anthropic`` or
  ``openai_compatible`` with ``base_url`` + ``api_key_env``); env vars may override
  (``VERITAS_LLM_PROVIDER`` = the default provider, ``VERITAS_MODEL_<ROLE>``). The effective model is always traced.
* Every prompt is masked (secrets/PII) before it can reach a provider or a recording.
* Every call, including cache hits and failures, appends one line to ``traces/usage.jsonl``.
* Modes (``VERITAS_LLM_MODE`` or ``mode=``): ``replay`` (default, cache only, a miss is an error,
  the network is never touched), ``record`` (cache hit else live call, then store), ``live``
  (always live, nothing stored).
* API keys come from the process env or a ``.env`` file (``ANTHROPIC_API_KEY``, or the role's
  ``api_key_env``) and are never logged or repr'd. Loopback endpoints (local Ollama) need no key.
  The Anthropic API has no sampling-seed parameter: the seed is recorded in the trace and the
  cache key but cannot change provider-side sampling; replay is what makes runs deterministic.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Protocol

from veritas.core.config import PROVIDERS, ModelsConfig, is_local_url, load_config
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
               max_tokens: int, temperature: float, top_p: float,
               seed: int | None = None) -> dict[str, Any]:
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

    def create(self, *, model, system, messages, tools, max_tokens, temperature, top_p, seed=None):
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


# ------------------------------------------------- OpenAI-compatible chat completions
HttpPost = Callable[[str, dict, bytes, float], "tuple[int, dict, bytes]"]
RETRY_STATUS = (429, 502, 503, 504)
# Transient provider errors (rate limit, "high demand" 503) get 6 attempts with exponential backoff
# (2, 4, 8, 16, 32 s plus jitter, each capped at 60 s); a Retry-After header, if sent, is honoured up to 60 s.
MAX_ATTEMPTS = 6
BACKOFF_BASE = 2.0
BACKOFF_CAP = 60.0
_STOP_MAP = {"stop": "end_turn", "tool_calls": "tool_use", "length": "max_tokens"}


def urllib_post(url: str, headers: dict, body: bytes, timeout: float) -> tuple[int, dict, bytes]:
    """Default HTTP layer: returns (status, lower-cased headers, body) for any HTTP status."""
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 (scheme validated in config)
            return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read()


def _text_of(content: Any) -> str:
    if isinstance(content, str):
        return content
    return "".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")


def to_openai_messages(system: str, messages: list[dict]) -> list[dict]:
    """Convert Anthropic-style messages (text / tool_use / tool_result blocks) to chat-completions."""
    out: list[dict] = [{"role": "system", "content": system}] if system else []
    for m in messages:
        c = m["content"]
        if isinstance(c, str):
            out.append({"role": m["role"], "content": c})
            continue
        if m["role"] == "assistant":
            calls = [{"id": b["id"], "type": "function",
                      "function": {"name": b["name"], "arguments": json.dumps(b.get("input", {}))}}
                     for b in c if isinstance(b, dict) and b.get("type") == "tool_use"]
            msg: dict[str, Any] = {"role": "assistant", "content": _text_of(c) or None}
            if calls:
                msg["tool_calls"] = calls
            out.append(msg)
            continue
        for b in c:  # user turn: tool results become role=tool messages, in order
            if isinstance(b, dict) and b.get("type") == "tool_result":
                out.append({"role": "tool", "tool_call_id": b["tool_use_id"],
                            "content": _text_of(b.get("content", ""))})
        text = _text_of(c)
        if text:
            out.append({"role": "user", "content": text})
    return out


def to_openai_tools(tools: list[dict]) -> list[dict]:
    return [t if t.get("type") == "function" else
            {"type": "function", "function": {"name": t["name"], "description": t.get("description", ""),
                                              "parameters": t.get("input_schema", {"type": "object"})}}
            for t in tools]


class OpenAICompatProvider:
    """POST {base_url}/chat/completions. Works with Groq, OpenRouter, Gemini's compat endpoint, Ollama."""

    accepts_seed = True  # the client passes the role seed only to providers that opt in
    accepts_json_mode = True  # ... and json_mode likewise

    def __init__(self, base_url: str, api_key: str | None = None, *, timeout: float = 120.0,
                 send_seed: bool = True, send_json_mode: bool = True, max_attempts: int = MAX_ATTEMPTS,
                 http_post: HttpPost | None = None,
                 sleep: Callable[[float], None] = time.sleep,
                 rng: Callable[[], float] = random.random):
        self._url = base_url.rstrip("/") + "/chat/completions"
        self._api_key = api_key or None
        self._timeout = timeout
        self._send_seed = send_seed
        self._send_json_mode = send_json_mode
        self._max_attempts = max(1, max_attempts)
        self._post = http_post or urllib_post
        self._sleep = sleep
        self._rng = rng

    def __repr__(self) -> str:
        return f"OpenAICompatProvider(url={self._url!r}, api_key={'<hidden>' if self._api_key else None})"

    def _scrub(self, text: str) -> str:
        return text.replace(self._api_key, "<redacted>") if self._api_key else text

    def _delay(self, attempt: int, headers: dict) -> float:
        ra = headers.get("retry-after")
        try:
            if ra is not None:
                return min(max(float(ra), 0.0), 60.0)
        except ValueError:
            pass
        base = min(BACKOFF_BASE * 2 ** attempt, BACKOFF_CAP)
        return base * (1 + 0.25 * self._rng())

    def create(self, *, model, system, messages, tools, max_tokens, temperature, top_p, seed=None,
               json_mode=False):
        payload: dict[str, Any] = {"model": model, "messages": to_openai_messages(system, messages),
                                   "max_tokens": max_tokens, "temperature": temperature}
        if tools:
            payload["tools"] = to_openai_tools(tools)
        if top_p < 1.0:
            payload["top_p"] = top_p
        if self._send_seed and seed is not None:
            payload["seed"] = seed
        if json_mode and self._send_json_mode and not tools:
            payload["response_format"] = {"type": "json_object"}
        body = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        status, rh, data = 0, {}, b""
        for attempt in range(self._max_attempts):
            try:
                status, rh, data = self._post(self._url, headers, body, self._timeout)
            except OSError as e:  # connection reset / timeout / DNS: treat as transient
                status, rh, data = 0, {}, self._scrub(type(e).__name__).encode()
            if status == 200:
                break
            if (status in RETRY_STATUS or status == 0) and attempt + 1 < self._max_attempts:
                self._sleep(self._delay(attempt, rh))
                continue
            break
        if status != 200:
            raise LLMError(f"HTTP {status or 'connection error'} from {urlsplit(self._url).netloc}: "
                           f"{self._scrub(self._error_message(data))}")
        return self._parse(data)

    @staticmethod
    def _error_message(data: bytes) -> str:
        try:
            e = json.loads(data).get("error")
            msg = e.get("message") if isinstance(e, dict) else e
        except (ValueError, AttributeError):
            msg = None
        return str(msg if msg else data.decode("utf-8", "replace"))[:200]

    def _parse(self, data: bytes) -> dict[str, Any]:
        try:
            d = json.loads(data)
            choice = d["choices"][0]
            msg = choice["message"]
            calls = [{"id": c["id"], "name": c["function"]["name"],
                      "input": json.loads(c["function"].get("arguments") or "{}")}
                     for c in msg.get("tool_calls") or []]
            u = d.get("usage") or {}
            fr = choice.get("finish_reason")
            return {"text": msg.get("content") or "", "tool_calls": calls,
                    "input_tokens": int(u.get("prompt_tokens") or 0),
                    "output_tokens": int(u.get("completion_tokens") or 0),
                    "stop_reason": _STOP_MAP.get(fr, fr)}
        except (ValueError, KeyError, IndexError, TypeError, AttributeError) as e:
            raise LLMError(f"malformed chat-completions response ({type(e).__name__})") from None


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
        http_post: HttpPost | None = None,
    ):
        self.config = config or load_config()
        self.mode = (mode or os.environ.get("VERITAS_LLM_MODE") or "replay").lower()
        if self.mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}, got {self.mode!r}")
        self.provider_name = (os.environ.get("VERITAS_LLM_PROVIDER") or self.config.provider).lower()
        if self.provider_name not in PROVIDERS:
            raise ValueError(f"unsupported provider {self.provider_name!r}; one of {PROVIDERS}")
        self._provider = provider  # injected (tests): used for every role
        self._providers: dict[tuple, Provider] = {}
        self._http_post = http_post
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
        provider = r.provider or self.provider_name
        if provider not in PROVIDERS:
            raise ValueError(f"unsupported provider {provider!r}; one of {PROVIDERS}")
        if provider == "openai_compatible" and not r.base_url:
            raise ValueError(f"role {role!r}: openai_compatible requires base_url in models.yaml")
        return {"model": model, "temperature": r.temperature, "top_p": r.top_p, "seed": r.seed,
                "provider": provider, "base_url": r.base_url if provider == "openai_compatible" else None,
                "api_key_env": r.api_key_env, "send_seed": r.send_seed,
                "send_json_mode": r.send_json_mode}

    def _live_provider(self, s: dict[str, Any]) -> Provider:
        model = s["model"]
        if "PLACEHOLDER" in model.upper():
            raise LLMError(f"model {model!r} is a placeholder; pin a real model id in config/models.yaml")
        if self._provider is not None:
            return self._provider
        ident = (s["provider"], s["base_url"], s["api_key_env"], s["send_seed"], s["send_json_mode"])
        if ident in self._providers:
            return self._providers[ident]
        if s["provider"] == "openai_compatible":
            env = s["api_key_env"]
            key = get_env(env, self._dotenv) if env else None
            if not key and not is_local_url(s["base_url"]):
                raise MissingApiKey(f"{env or 'api_key_env'} not set in environment or .env")
            p: Provider = OpenAICompatProvider(s["base_url"], key, send_seed=s["send_seed"],
                                               send_json_mode=s["send_json_mode"], http_post=self._http_post)
        else:
            key = get_env("ANTHROPIC_API_KEY", self._dotenv)
            if not key:
                raise MissingApiKey("ANTHROPIC_API_KEY not set in environment or .env")
            p = AnthropicProvider(key)
        self._providers[ident] = p
        return p

    # -- main entry
    def complete(self, role: str, *, system: str = "", messages: list[dict],
                 tools: list[dict] | None = None, max_tokens: int = 4096, json_mode: bool = False) -> LLMResponse:
        s = self.role_settings(role)
        system_m = self.masker.mask_text(system)
        messages_m = self.masker.mask_obj(messages)
        # Hash a copy masked with a FIXED key, so recordings stay valid across runs even though the
        # send-time masker uses a fresh per-run key. Only the hash is kept, never this copy.
        prompt_hash = _sha({"system": _CACHE_MASKER.mask_text(system),
                            "messages": _CACHE_MASKER.mask_obj(messages), "tools": tools or []})
        ck = {"prompt": prompt_hash, "model": s["model"], "max_tokens": max_tokens,
              "temperature": s["temperature"], "top_p": s["top_p"], "seed": s["seed"]}
        if s["provider"] != "anthropic":  # anthropic keys stay unchanged so old recordings remain valid
            ck["provider"] = s["provider"]
            ck["host"] = urlsplit(s["base_url"] or "").netloc
            if json_mode and s["send_json_mode"]:  # only when set, so earlier recordings stay valid
                ck["json_mode"] = True
        cache_key = _sha(ck)
        t0 = time.perf_counter()
        resp: LLMResponse | None = None
        err: BaseException | None = None
        try:
            resp = self._dispatch(s, system_m, messages_m, tools, max_tokens, prompt_hash, cache_key,
                                  json_mode=json_mode)
            return resp
        except BaseException as e:
            err = e
            raise
        finally:
            self._trace(role, s, prompt_hash, cache_key, resp, err, (time.perf_counter() - t0) * 1000)

    def _dispatch(self, s, system, messages, tools, max_tokens, prompt_hash, cache_key,
                  json_mode=False) -> LLMResponse:
        path = self.cache_dir / f"{cache_key}.json"
        if self.mode in ("replay", "record") and path.exists():
            return LLMResponse.from_json(json.loads(path.read_text(encoding="utf-8")), cached=True)
        if self.mode == "replay":
            raise ReplayMiss(f"no recording for request {cache_key[:12]} (prompt {prompt_hash[:12]}); "
                             f"record it with VERITAS_LLM_MODE=record")
        provider = self._live_provider(s)
        extra = {"seed": s["seed"]} if getattr(provider, "accepts_seed", False) else {}
        if json_mode and getattr(provider, "accepts_json_mode", False):
            extra["json_mode"] = True
        raw = provider.create(model=s["model"], system=system, messages=messages, tools=tools,
                              max_tokens=max_tokens, temperature=s["temperature"], top_p=s["top_p"],
                              **extra)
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
            "role": role, "provider": s["provider"], "model": s["model"], "mode": self.mode,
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
