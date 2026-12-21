import os
import json
import sys
import types

import pytest
import yaml

from veritas.core.config import REQUIRED_ROLES, ConfigError, load_config
from veritas.llm.client import (
    AnthropicProvider, LLMClient, LLMError, MissingApiKey, OpenAICompatProvider, ReplayMiss,
    get_env, read_dotenv,
)

KEY = "sk-ant-" + "api03-" + "ZZZZ9999yyyy8888xxxx7777"
GH = "ghp_" + "b" * 36
MSGS = [{"role": "user", "content": "why did the job fail? contact bob@example.com"}]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for k in ("VERITAS_LLM_MODE", "VERITAS_LLM_PROVIDER", "ANTHROPIC_API_KEY",
              *[f"VERITAS_MODEL_{r.upper()}" for r in REQUIRED_ROLES]):
        monkeypatch.delenv(k, raising=False)


@pytest.fixture
def cfg(tmp_path):
    d = {"version": 1, "calibration_version": "c0", "roles": {
        r: {"model": f"pinned-{r}-2026-01-01", "temperature": 0.2, "top_p": 1.0, "seed": i + 10}
        for i, r in enumerate(REQUIRED_ROLES)}}
    p = tmp_path / "models.yaml"
    p.write_text(yaml.safe_dump(d), encoding="utf-8")
    return load_config(p)


class FakeProvider:
    def __init__(self):
        self.calls = []

    def create(self, **kw):
        self.calls.append(kw)
        return {"text": "root cause unclear", "tool_calls": [{"id": "t1", "name": "logs.query", "input": {"q": "x"}}],
                "input_tokens": 120, "output_tokens": 30, "stop_reason": "end_turn"}


def make(cfg, tmp_path, mode, provider=None, **kw):
    return LLMClient(cfg, mode=mode, provider=provider, trace_path=tmp_path / "traces" / "usage.jsonl",
                     cache_dir=tmp_path / "cache", dotenv_path=tmp_path / ".env", **kw)


def trace(tmp_path):
    return [json.loads(l) for l in (tmp_path / "traces" / "usage.jsonl").read_text().splitlines()]


def test_default_mode_is_replay_and_miss_never_calls_provider(cfg, tmp_path):
    fp = FakeProvider()
    c = make(cfg, tmp_path, None, fp)
    assert c.mode == "replay"
    with pytest.raises(ReplayMiss):
        c.complete("triage", messages=MSGS)
    assert fp.calls == []
    t = trace(tmp_path)[0]
    assert t["status"] == "error" and t["error"] == "ReplayMiss"


def test_record_then_replay_roundtrip(cfg, tmp_path):
    fp = FakeProvider()
    r1 = make(cfg, tmp_path, "record", fp).complete("diagnoser", system="be careful", messages=MSGS)
    assert not r1.cached and len(fp.calls) == 1
    fp2 = FakeProvider()
    r2 = make(cfg, tmp_path, "replay", fp2).complete("diagnoser", system="be careful", messages=MSGS)
    assert r2.cached and fp2.calls == []
    assert (r2.text, r2.tool_calls, r2.input_tokens) == (r1.text, r1.tool_calls, r1.input_tokens)
    t = trace(tmp_path)
    assert [x["cached"] for x in t] == [False, True]


def test_record_mode_hits_cache_before_calling_provider(cfg, tmp_path):
    fp = FakeProvider()
    c = make(cfg, tmp_path, "record", fp)
    c.complete("triage", messages=MSGS)
    c.complete("triage", messages=MSGS)
    assert len(fp.calls) == 1


def test_live_mode_always_calls_and_stores_nothing(cfg, tmp_path):
    fp = FakeProvider()
    c = make(cfg, tmp_path, "live", fp)
    c.complete("triage", messages=MSGS)
    c.complete("triage", messages=MSGS)
    assert len(fp.calls) == 2 and not (tmp_path / "cache").exists()


def test_cache_key_varies_with_role_seed_and_prompt(cfg, tmp_path):
    c = make(cfg, tmp_path, "live", FakeProvider())
    a = c.complete("triage", messages=MSGS)
    b = c.complete("verifier", messages=MSGS)
    d = c.complete("triage", messages=[{"role": "user", "content": "different"}])
    assert len({a.cache_key, b.cache_key, d.cache_key}) == 3
    assert a.prompt_hash == b.prompt_hash != d.prompt_hash


def test_trace_fields(cfg, tmp_path):
    make(cfg, tmp_path, "live", FakeProvider()).complete("hypothesis", messages=MSGS, tools=[{"name": "x"}])
    t = trace(tmp_path)[0]
    assert t["model"] == "pinned-hypothesis-2026-01-01" and t["seed"] == 11 and t["temperature"] == 0.2
    assert (t["input_tokens"], t["output_tokens"]) == (120, 30)
    assert t["tool_calls"][0]["name"] == "logs.query" and len(t["tool_calls"][0]["args_sha256"]) == 64
    assert len(t["prompt_hash"]) == 64 and t["latency_ms"] >= 0 and t["status"] == "ok"
    assert t["provider"] == "anthropic" and t["role"] == "hypothesis" and "ts" in t


def test_prompt_is_masked_before_provider_and_in_recordings(cfg, tmp_path):
    fp = FakeProvider()
    c = make(cfg, tmp_path, "record", fp)
    c.complete("triage", system=f"key {KEY}",
               messages=[{"role": "user", "content": [{"type": "text", "text": f"tok {GH} bob@example.com"}]}])
    sent = json.dumps(fp.calls[0])
    for leaked in (KEY, GH, "bob@example.com"):
        assert leaked not in sent
    everything = (tmp_path / "traces" / "usage.jsonl").read_text() + "".join(
        p.read_text() for p in (tmp_path / "cache").iterdir())
    for leaked in (KEY, GH, "bob@example.com"):
        assert leaked not in everything


def test_same_secret_masks_identically_across_calls(cfg, tmp_path):
    fp = FakeProvider()
    c = make(cfg, tmp_path, "live", fp)
    c.complete("triage", messages=[{"role": "user", "content": f"a {GH}"}])
    c.complete("triage", messages=[{"role": "user", "content": f"a {GH}"}])
    assert fp.calls[0]["messages"] == fp.calls[1]["messages"]


def test_placeholder_model_refused_in_live(cfg, tmp_path):
    d = {"version": 1, "calibration_version": "c0", "roles": {
        r: {"model": f"PLACEHOLDER-{r}", "temperature": 0.0, "top_p": 1.0, "seed": 1}
        for r in REQUIRED_ROLES}}
    (tmp_path / "ph.yaml").write_text(yaml.safe_dump(d), encoding="utf-8")
    cfg2 = load_config(tmp_path / "ph.yaml")
    c = LLMClient(cfg2, mode="live", trace_path=tmp_path / "t.jsonl", cache_dir=tmp_path / "c",
                  dotenv_path=tmp_path / ".env")
    with pytest.raises(LLMError, match="placeholder"):
        c.complete("triage", messages=MSGS)


def test_missing_api_key(cfg, tmp_path):
    with pytest.raises(MissingApiKey):
        make(cfg, tmp_path, "live").complete("triage", messages=MSGS)


def test_api_key_from_env_then_dotenv_and_never_logged(cfg, tmp_path, monkeypatch):
    (tmp_path / ".env").write_text(f'# c\nexport ANTHROPIC_API_KEY="{KEY}"\nOTHER=1\n', encoding="utf-8")
    assert get_env("ANTHROPIC_API_KEY", tmp_path / ".env") == KEY
    assert read_dotenv(tmp_path / "missing") == {}
    monkeypatch.setenv("ANTHROPIC_API_KEY", "from-env")
    assert get_env("ANTHROPIC_API_KEY", tmp_path / ".env") == "from-env"

    # end-to-end with a fake SDK: key reaches the SDK constructor only, never traces/repr/errors
    seen = {}

    class FakeAnthropic:
        def __init__(self, api_key, timeout):
            seen["key"] = api_key
            self.messages = types.SimpleNamespace(create=self._create)

        def _create(self, **kw):
            seen["kw"] = kw
            raise RuntimeError(f"401 invalid key {seen['key']}")

    monkeypatch.setitem(sys.modules, "anthropic", types.SimpleNamespace(Anthropic=FakeAnthropic))
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    cfg_live = cfg
    c = make(cfg_live, tmp_path, "live")
    with pytest.raises(LLMError) as ei:
        c.complete("triage", messages=MSGS)
    assert seen["key"] == KEY and KEY not in str(ei.value) and "<redacted>" in str(ei.value)
    assert KEY not in (tmp_path / "traces" / "usage.jsonl").read_text()
    assert KEY not in repr(c._provider)


def test_anthropic_provider_maps_response(monkeypatch):
    blocks = [types.SimpleNamespace(type="text", text="hi "), types.SimpleNamespace(type="text", text="there"),
              types.SimpleNamespace(type="tool_use", id="u1", name="n", input={"a": 1})]
    resp = types.SimpleNamespace(content=blocks, usage=types.SimpleNamespace(input_tokens=5, output_tokens=7),
                                 stop_reason="tool_use")
    captured = {}

    class FakeAnthropic:
        def __init__(self, api_key, timeout):
            self.messages = types.SimpleNamespace(create=lambda **kw: captured.update(kw) or resp)

    monkeypatch.setitem(sys.modules, "anthropic", types.SimpleNamespace(Anthropic=FakeAnthropic))
    out = AnthropicProvider("k").create(model="m", system="s", messages=MSGS, tools=[{"name": "n"}],
                                        max_tokens=10, temperature=0.0, top_p=1.0)
    assert out == {"text": "hi there", "tool_calls": [{"id": "u1", "name": "n", "input": {"a": 1}}],
                   "input_tokens": 5, "output_tokens": 7, "stop_reason": "tool_use"}
    assert "top_p" not in captured and captured["temperature"] == 0.0 and "seed" not in captured


def test_env_overrides_and_validation(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("VERITAS_MODEL_TRIAGE", "pinned-override-2026-02-02")
    assert make(cfg, tmp_path, "replay").role_settings("triage")["model"] == "pinned-override-2026-02-02"
    monkeypatch.setenv("VERITAS_MODEL_TRIAGE", "claude-latest")
    with pytest.raises(ValueError):
        make(cfg, tmp_path, "replay").role_settings("triage")
    monkeypatch.setenv("VERITAS_LLM_PROVIDER", "openai")
    with pytest.raises(ValueError, match="unsupported provider"):
        make(cfg, tmp_path, "replay")


def test_mode_from_env_and_invalid_mode(cfg, tmp_path, monkeypatch):
    monkeypatch.setenv("VERITAS_LLM_MODE", "record")
    assert make(cfg, tmp_path, None).mode == "record"
    with pytest.raises(ValueError):
        make(cfg, tmp_path, "yolo")


def test_unknown_role(cfg, tmp_path):
    with pytest.raises(KeyError):
        make(cfg, tmp_path, "replay").complete("nope", messages=MSGS)


def test_replay_works_across_clients_with_different_mask_keys(cfg, tmp_path):
    msgs = [{"role": "user", "content": f"leak {GH}"}]
    make(cfg, tmp_path, "record", FakeProvider()).complete("triage", messages=msgs)
    r = make(cfg, tmp_path, "replay").complete("triage", messages=msgs)  # new client, new random mask key
    assert r.cached


# ------------------------------------------------------------ openai_compatible provider
OKEY = "gsk_" + "Q" * 30
URL = "https://api.example.test/openai/v1"


def oa_body(content="ok", calls=None, fr="stop", usage=(11, 4)):
    msg = {"role": "assistant", "content": content}
    if calls:
        msg["tool_calls"] = calls
    return json.dumps({"choices": [{"message": msg, "finish_reason": fr}],
                       "usage": {"prompt_tokens": usage[0], "completion_tokens": usage[1]}}).encode()


class FakeHttp:
    """Scripted fake HTTP layer. Items are (status, headers, body) tuples or exceptions."""
    def __init__(self, *script):
        self.script = list(script)
        self.reqs = []

    def __call__(self, url, headers, body, timeout):
        self.reqs.append((url, dict(headers), json.loads(body)))
        item = self.script.pop(0)
        if isinstance(item, BaseException):
            raise item
        return item


def prov(http, key=OKEY, sleeps=None, **kw):
    return OpenAICompatProvider(URL + "/", key, http_post=http, sleep=(sleeps.append if sleeps is not None else (lambda s: None)),
                                rng=lambda: 0.0, **kw)


def call(p, **over):
    kw = dict(model="m-1", system="sys", messages=MSGS, tools=None, max_tokens=50, temperature=0.1, top_p=1.0)
    kw.update(over)
    return p.create(**kw)


def oa_cfg(tmp_path, base_url=URL, key_env="GROQ_API_KEY", **role):
    r = {"model": "pinned-m-2026-01-01", "temperature": 0.2, "top_p": 1.0, "seed": 3,
         "provider": "openai_compatible", "base_url": base_url}
    if key_env:
        r["api_key_env"] = key_env
    r.update(role)
    d = {"version": 1, "calibration_version": "c0", "roles": {x: dict(r) for x in REQUIRED_ROLES}}
    p = tmp_path / "oa.yaml"
    p.write_text(yaml.safe_dump(d), encoding="utf-8")
    return load_config(p)


def test_oa_request_shape_and_response_mapping():
    http = FakeHttp((200, {}, oa_body("hello", calls=[{"id": "c1", "type": "function",
                     "function": {"name": "logs.query", "arguments": '{"q": "x"}'}}], fr="tool_calls")))
    tools = [{"name": "logs.query", "description": "d", "input_schema": {"type": "object", "properties": {}}}]
    out = call(prov(http), tools=tools, seed=7, top_p=0.9)
    url, headers, body = http.reqs[0]
    assert url == URL + "/chat/completions" and headers["Authorization"] == f"Bearer {OKEY}"
    assert body["messages"][0] == {"role": "system", "content": "sys"} and body["seed"] == 7
    assert body["top_p"] == 0.9 and body["tools"][0]["function"]["parameters"]["type"] == "object"
    assert out == {"text": "hello", "tool_calls": [{"id": "c1", "name": "logs.query", "input": {"q": "x"}}],
                   "input_tokens": 11, "output_tokens": 4, "stop_reason": "tool_use"}


def test_oa_omits_top_p_and_seed_when_unneeded():
    http = FakeHttp((200, {}, oa_body()), (200, {}, oa_body()))
    call(prov(http), seed=5)
    assert "top_p" not in http.reqs[0][2] and http.reqs[0][2]["seed"] == 5
    call(prov(http, send_seed=False), seed=5)
    assert "seed" not in http.reqs[1][2]


def test_oa_converts_tool_use_and_tool_result_turns():
    msgs = [{"role": "user", "content": "go"},
            {"role": "assistant", "content": [{"type": "text", "text": "calling"},
             {"type": "tool_use", "id": "u1", "name": "n", "input": {"a": 1}}]},
            {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "u1",
             "content": [{"type": "text", "text": "result"}]}]}]
    http = FakeHttp((200, {}, oa_body()))
    call(prov(http), messages=msgs, system="")
    sent = http.reqs[0][2]["messages"]
    assert sent[1]["tool_calls"][0] == {"id": "u1", "type": "function",
                                        "function": {"name": "n", "arguments": '{"a": 1}'}}
    assert sent[2] == {"role": "tool", "tool_call_id": "u1", "content": "result"}


def test_oa_no_auth_header_without_key():
    http = FakeHttp((200, {}, oa_body()))
    call(prov(http, key=None))
    assert "Authorization" not in http.reqs[0][1]


def test_oa_429_retries_with_backoff_then_succeeds():
    sleeps = []
    http = FakeHttp((429, {}, b"{}"), (429, {}, b"{}"), (200, {}, oa_body("done")))
    assert call(prov(http, sleeps=sleeps))["text"] == "done"
    assert len(http.reqs) == 3 and sleeps == [2.0, 4.0]


def test_oa_retry_after_header_wins_and_is_capped():
    sleeps = []
    http = FakeHttp((429, {"retry-after": "7"}, b"{}"), (429, {"retry-after": "9999"}, b"{}"), (200, {}, oa_body()))
    call(prov(http, sleeps=sleeps))
    assert sleeps == [7.0, 60.0]


def test_oa_retries_exhausted_raises_without_leaking_key():
    sleeps = []
    body = json.dumps({"error": {"message": f"rate limited for {OKEY}"}}).encode()
    http = FakeHttp(*[(429, {}, body)] * 6)
    with pytest.raises(LLMError) as ei:
        call(prov(http, sleeps=sleeps))
    assert len(http.reqs) == 6 and len(sleeps) == 5
    assert "429" in str(ei.value) and OKEY not in str(ei.value) and "<redacted>" in str(ei.value)


def test_oa_non_retryable_status_fails_fast_and_connection_errors_retry():
    http = FakeHttp((401, {}, b'{"error": {"message": "bad key"}}'))
    with pytest.raises(LLMError, match="401"):
        call(prov(http))
    assert len(http.reqs) == 1
    http = FakeHttp(ConnectionResetError("x"), (200, {}, oa_body()))
    assert call(prov(http))["text"] == "ok" and len(http.reqs) == 2


def test_oa_malformed_response_and_repr_hides_key():
    with pytest.raises(LLMError, match="malformed"):
        call(prov(FakeHttp((200, {}, b"not json"))))
    assert OKEY not in repr(prov(FakeHttp()))


def test_oa_client_end_to_end_trace_replay_and_no_key_in_files(tmp_path, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", OKEY)
    cfg = oa_cfg(tmp_path)
    http = FakeHttp((429, {}, b"{}"), (200, {}, oa_body("answer")))
    c = LLMClient(cfg, mode="record", trace_path=tmp_path / "traces" / "usage.jsonl",
                  cache_dir=tmp_path / "cache", dotenv_path=tmp_path / ".env", http_post=http)
    r = c.complete("triage", system=f"k {KEY}", messages=MSGS)
    assert r.text == "answer" and (r.input_tokens, r.output_tokens) == (11, 4) and not r.cached
    assert KEY not in json.dumps(http.reqs[-1][2]) and "bob@example.com" not in json.dumps(http.reqs[-1][2])
    t = trace(tmp_path)[0]
    assert t["provider"] == "openai_compatible" and t["latency_ms"] >= 0 and len(t["prompt_hash"]) == 64
    c2 = LLMClient(cfg, mode="replay", trace_path=tmp_path / "traces" / "usage.jsonl",
                   cache_dir=tmp_path / "cache", dotenv_path=tmp_path / ".env", http_post=FakeHttp())
    assert c2.complete("triage", system=f"k {KEY}", messages=MSGS).cached
    blob = (tmp_path / "traces" / "usage.jsonl").read_text() + "".join(p.read_text() for p in (tmp_path / "cache").iterdir())
    assert OKEY not in blob and KEY not in blob


def test_oa_cache_key_differs_from_anthropic(cfg, tmp_path):
    a = make(cfg, tmp_path, "live", FakeProvider()).complete("triage", messages=MSGS)
    cfg2 = oa_cfg(tmp_path, model="pinned-triage-2026-01-01")
    c = LLMClient(cfg2, mode="live", provider=FakeProvider(), trace_path=tmp_path / "t2.jsonl")
    assert c.complete("triage", messages=MSGS).cache_key != a.cache_key


def test_oa_missing_key_remote_but_not_localhost(tmp_path, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    kw = dict(mode="live", trace_path=tmp_path / "t.jsonl", cache_dir=tmp_path / "c", dotenv_path=tmp_path / ".env")
    with pytest.raises(MissingApiKey):
        LLMClient(oa_cfg(tmp_path), http_post=FakeHttp(), **kw).complete("triage", messages=MSGS)
    http = FakeHttp((200, {}, oa_body("local")))
    local = oa_cfg(tmp_path, base_url="http://localhost:11434/v1", key_env=None)
    assert LLMClient(local, http_post=http, **kw).complete("triage", messages=MSGS).text == "local"
    assert "Authorization" not in http.reqs[0][1]


def test_oa_placeholder_refused_and_provider_not_called(tmp_path, monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", OKEY)
    http = FakeHttp()
    c = LLMClient(oa_cfg(tmp_path, model="PLACEHOLDER-x"), mode="live", http_post=http,
                  trace_path=tmp_path / "t.jsonl", cache_dir=tmp_path / "c", dotenv_path=tmp_path / ".env")
    with pytest.raises(LLMError, match="placeholder"):
        c.complete("triage", messages=MSGS)
    assert http.reqs == []


def test_oa_config_validation(tmp_path):
    for bad in (dict(base_url=None), dict(key_env=None), dict(key_env="sk-live-abc123"),
                dict(base_url="ftp://x/v1"), dict(base_url="https://user:pw@x/v1"),
                dict(base_url="https://x/v1?key=abc")):
        with pytest.raises(ConfigError):
            oa_cfg(tmp_path, **bad)
    with pytest.raises(ConfigError):  # base_url on an anthropic role
        oa_cfg(tmp_path, provider="anthropic")


def test_oa_json_mode_sets_response_format_only_when_asked_and_allowed():
    http = FakeHttp(*[(200, {}, oa_body()) for _ in range(4)])
    call(prov(http))
    call(prov(http), json_mode=True)
    call(prov(http, send_json_mode=False), json_mode=True)
    tools = [{"name": "t", "description": "d", "input_schema": {"type": "object", "properties": {}}}]
    call(prov(http), json_mode=True, tools=tools)  # JSON mode is for plain-text JSON replies, not tool calls
    got = [r[2].get("response_format") for r in http.reqs]
    assert got == [None, {"type": "json_object"}, None, None]


def test_json_mode_reaches_the_provider_and_the_cache_key_only_when_set(tmp_path):
    http = FakeHttp(*[(200, {}, oa_body("{}")) for _ in range(2)])
    c = LLMClient(oa_cfg(tmp_path), mode="live", trace_path=tmp_path / "u.jsonl", cache_dir=tmp_path / "c",
                  http_post=http, dotenv_path=tmp_path / "none.env")
    os.environ["GROQ_API_KEY"] = OKEY
    try:
        a = c.complete("triage", messages=MSGS)
        b = c.complete("triage", messages=MSGS, json_mode=True)
    finally:
        del os.environ["GROQ_API_KEY"]
    assert "response_format" not in http.reqs[0][2] and http.reqs[1][2]["response_format"] == {"type": "json_object"}
    assert a.cache_key != b.cache_key


def test_oa_503_high_demand_gets_six_attempts_with_growing_capped_backoff():
    sleeps = []
    busy = (503, {}, b'{"error": {"message": "This model is currently experiencing high demand."}}')
    http = FakeHttp(busy, busy, busy, busy, busy, (200, {}, oa_body("finally")))
    assert call(prov(http, sleeps=sleeps))["text"] == "finally"
    assert len(http.reqs) == 6 and sleeps == [2.0, 4.0, 8.0, 16.0, 32.0]
    assert max(sleeps) <= 60.0
