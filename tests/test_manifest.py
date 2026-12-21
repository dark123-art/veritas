from datetime import datetime, timezone
from pathlib import Path

import pytest

from veritas import __version__
from veritas.core.config import load_config
from veritas.core.manifest import (
    ManifestBuilder, canonical_json, current_git_sha, hash_prompts, sha256_hex,
)
from veritas.models import RunManifest

CONFIG = Path(__file__).resolve().parents[1] / "config" / "models.yaml"
T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
T1 = datetime(2026, 1, 1, 0, 5, tzinfo=timezone.utc)


def builder(**kw):
    return ManifestBuilder("run-1", load_config(CONFIG), git_sha="deadbeef", started_at=T0, **kw)


def test_canonical_json_is_order_independent():
    assert canonical_json({"b": 1, "a": [2, 1]}) == canonical_json({"a": [2, 1], "b": 1})
    assert canonical_json({"a": 1}) == '{"a":1}'


def test_sha256_hex_known_value():
    assert sha256_hex("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    assert sha256_hex("abc") == sha256_hex(b"abc")


def test_hash_prompts(tmp_path):
    (tmp_path / "b.md").write_text("two")
    (tmp_path / "a.md").write_text("one")
    (tmp_path / "ignore.txt").write_text("x")
    hashes = hash_prompts(tmp_path)
    assert list(hashes) == ["a", "b"]
    assert hashes["a"] == sha256_hex(b"one")
    assert hash_prompts(tmp_path / "missing") == {}


def test_git_sha_falls_back_to_unknown(tmp_path):
    assert current_git_sha(tmp_path / "does-not-exist") == "unknown"


def test_finish_builds_manifest_from_config():
    cfg = load_config(CONFIG)
    b = builder(prompt_sha256={"triage": "h"}, probe_versions={"p": "1"}, budget={"calls": 10})
    b.record_tool_call("logs.query", {"q": 1}, evidence_id="E-0001")
    b.record_tool_call("bq.select", {"q": 2}, ok=False)
    b.add_tokens("triage", 100)
    b.add_tokens("triage", 50)
    m = b.finish(finished_at=T1)
    assert isinstance(m, RunManifest)
    assert m.models == cfg.model_ids() and m.sampling == cfg.sampling()
    assert m.config_sha256 == cfg.config_sha256 and m.calibration_version == cfg.calibration_version
    assert m.tool_calls == 2 and m.tokens == {"triage": 150}
    assert m.veritas_version == __version__ and m.git_sha == "deadbeef"
    assert m.tool_mode == "replay" and m.budget == {"calls": 10}


def test_manifest_is_deterministic_and_round_trips():
    def build():
        b = builder()
        b.record_tool_call("t", {"x": 1, "y": 2}, at=T0)
        return b.finish(finished_at=T1)

    a, c = build(), build()
    assert a.model_dump_json() == c.model_dump_json()
    assert RunManifest.model_validate_json(a.model_dump_json()) == a


def test_tool_call_log_records_hash_and_sequence():
    b = builder()
    r1 = b.record_tool_call("t", {"a": 1, "b": 2}, at=T0)
    r2 = b.record_tool_call("t", {"b": 2, "a": 1}, at=T0)
    assert (r1.seq, r2.seq) == (1, 2)
    assert r1.params_sha256 == r2.params_sha256  # key order does not matter
    assert b.tool_call_log == [r1, r2]


def test_negative_tokens_rejected():
    with pytest.raises(ValueError):
        builder().add_tokens("triage", -1)
