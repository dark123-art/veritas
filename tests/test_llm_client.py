import json
import sys
import types

import pytest
import yaml

from veritas.core.config import REQUIRED_ROLES, load_config
from veritas.llm.client import (
    AnthropicProvider, LLMClient, LLMError, MissingApiKey, ReplayMiss, get_env, read_dotenv,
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
    cfg2 = load_config()  # repo config still has PLACEHOLDER model ids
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
    with pytest.raises(ValueError, match="only 'anthropic'"):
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
