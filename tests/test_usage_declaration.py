import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("usage_declaration", Path(__file__).resolve().parents[1] / "scripts" / "usage_declaration.py")
ud = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ud)


def row(role, i, o, status="ok", model="m-1", cached=False):
    return {"ts": "2026-01-01T00:00:00+00:00", "role": role, "provider": "p", "model": model, "mode": "live",
            "input_tokens": i, "output_tokens": o, "status": status, "error": None if status == "ok" else "LLMError",
            "cached": cached, "latency_ms": 100.0}


def test_numbers_come_straight_from_the_log():
    rows = [row("triage", 100, 10), row("triage", 50, 5), row("diagnoser", 0, 0, status="error")]
    cfg = {"provider": "p", "calibration_version": "c", "roles": {"triage": {"model": "m-1", "temperature": 0.0, "top_p": 1.0, "seed": 1}}}
    md = ud.build(rows, cfg)
    assert "| Logged calls | 3 |" in md and "| Failed | 1 |" in md
    assert "| Input tokens | 150 |" in md and "| Output tokens | 15 |" in md and "| LLMError | 1 |" in md
    assert "Models in the log but not in the current config: none." in md
