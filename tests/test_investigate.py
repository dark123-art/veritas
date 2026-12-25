"""`investigate` runs a user's own incident folder; demo and bench skip folders without ground truth."""
import json
import shutil

import pytest

from agent_kit import ScriptedProvider, make_cfg, triage_incident
from veritas.bench import cli, runner
from veritas.bench.scenarios import (IncidentError, by_category, load_all, load_incident, unobservable_sources)
from veritas.llm.client import LLMClient
from veritas.tools.backend import SOURCE_FILES, FileBackend, SourceUnavailable

ALERT = {"entity": "job_under_test", "onset": "2026-01-31T06:20:00Z", "alert_text": "job_under_test failed"}


def _folder(tmp_path, alert=ALERT, name="my_incident"):
    d = tmp_path / name
    d.mkdir()
    if alert is not None:
        (d / "alert.json").write_text(alert if isinstance(alert, str) else json.dumps(alert), encoding="utf-8")
    return d


@pytest.fixture
def scripted(tmp_path, monkeypatch):
    """Point the CLI at a scripted provider and keep every write inside tmp_path."""
    provider = ScriptedProvider({
        "triage": triage_incident,
        "hypothesis": lambda p, n: "not json",  # the run ends early with an abstention, which is enough here
    })

    class Client(LLMClient):
        class limiter:
            per_minute = 12

    client = Client(make_cfg(tmp_path / "cfg"), mode="live", provider=provider,
                    trace_path=tmp_path / "usage.jsonl", cache_dir=tmp_path / "cache")
    monkeypatch.setattr(cli, "_client", lambda: client)
    monkeypatch.setattr(cli, "SAMPLES_DIR", tmp_path / "samples")
    monkeypatch.setattr(runner, "TRACES", tmp_path / "traces")
    return provider


def test_investigate_with_only_an_alert_reports_every_source_as_not_observable(tmp_path, scripted, capsys):
    d = _folder(tmp_path)
    assert cli.main(["investigate", str(d)]) == 0
    out = capsys.readouterr().out
    for source in set(SOURCE_FILES) - {"alert"}:
        assert f"not observable: {source} - " in out
    assert "=== my_incident  (entity job_under_test)" in out
    assert "ABSTAINED" in out and f"{len(scripted.calls)} requests" in out
    assert len(list((tmp_path / "traces" / "runs").glob("my_incident-*/my_incident.jsonl"))) == 1
    assert not (tmp_path / "samples").exists()


def test_investigate_resolves_a_relative_folder_against_the_callers_directory(tmp_path, scripted, monkeypatch):
    _folder(tmp_path)
    monkeypatch.setenv("VERITAS_CALLER_CWD", str(tmp_path))
    assert cli.main(["investigate", "my_incident"]) == 0


@pytest.mark.parametrize("alert, message", [
    (None, "alert.json not found"),
    ("{not json", "not valid JSON"),
    ("[1]", "must contain a JSON object"),
    ({"onset": ALERT["onset"]}, '"entity"'),
    ({"entity": 5, "onset": ALERT["onset"]}, '"entity"'),
    ({"entity": "x"}, '"onset"'),
    ({"entity": "x", "onset": "yesterday"}, "not an ISO-8601 time"),
])
def test_bad_alert_gives_a_clear_error_and_no_model_call(tmp_path, scripted, capsys, alert, message):
    assert cli.main(["investigate", str(_folder(tmp_path, alert))]) == 2
    err = capsys.readouterr().err
    assert err.startswith("error: ") and message in err and "Traceback" not in err
    assert scripted.calls == []


def test_missing_folder_and_bad_unavailable_file(tmp_path):
    with pytest.raises(IncidentError, match="folder not found"):
        load_incident(tmp_path / "nope")
    d = _folder(tmp_path)
    (d / "unavailable.json").write_text("{", encoding="utf-8")
    with pytest.raises(IncidentError, match="unavailable.json is not valid JSON"):
        load_incident(d)


def test_bom_is_accepted_and_a_malformed_source_is_not_observable(tmp_path):
    d = _folder(tmp_path, "\ufeff" + json.dumps(ALERT))
    (d / "logs.jsonl").write_text('\ufeff{"ts": "2026-01-31T06:00:00Z"}\n', encoding="utf-8")
    (d / "runs.jsonl").write_text("oops\n", encoding="utf-8")
    assert load_incident(d).entity == "job_under_test"
    assert len(FileBackend(d).read("logs")) == 1
    with pytest.raises(SourceUnavailable):
        FileBackend(d).read("runs")
    assert "runs" in unobservable_sources(d) and "logs" not in unobservable_sources(d)


def test_folders_without_ground_truth_are_skipped_with_a_message(tmp_path, capsys):
    sc = by_category("permissions_failure")
    fixtures, truths = tmp_path / "fixtures", tmp_path / "truth"
    truths.mkdir()
    shutil.copytree(sc.path, fixtures / sc.id)
    (truths / f"{sc.id}.json").write_text(sc.truth.model_dump_json(), encoding="utf-8")
    _folder(fixtures, None, name="no_truth")
    assert [s.id for s in load_all(fixtures, truths)] == [sc.id]
    assert "skipping no_truth: no ground truth" in capsys.readouterr().err


@pytest.mark.parametrize("command", ["demo", "bench"])
def test_demo_and_bench_do_not_crash_when_no_folder_has_ground_truth(tmp_path, monkeypatch, scripted, capsys,
                                                                     command):
    _folder(tmp_path / "", name="no_truth")
    monkeypatch.setattr(cli, "load_all", lambda *_: load_all(tmp_path, tmp_path / "truth"))
    assert cli.main([command]) == 0
    assert "skipping no_truth" in capsys.readouterr().err
    assert scripted.calls == []
