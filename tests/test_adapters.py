from datetime import timedelta

import pytest

from veritas.firewall.redact import PLACEHOLDER_RE
from veritas.models import Observability
from veritas.tools.adapters import ALL_ADAPTERS
from veritas.tools.readonly import ReadOnlyViolation, is_write_op_name

CATS = ["schema_change", "permissions_failure", "data_quality_anomaly", "false_alarm",
        "injection_in_commit", "missing_evidence"]


def test_every_adapter_allow_lists_only_read_ops():
    names = set()
    for cls in ALL_ADAPTERS:
        assert cls.name and cls.name not in names
        names.add(cls.name)
        assert cls.allowed_ops and not any(is_write_op_name(o) for o in cls.allowed_ops)


def test_facade_registers_all_adapters(rig):
    r = rig("schema_change")
    assert r.tools.tool_names() == sorted(c.name for c in ALL_ADAPTERS)


@pytest.mark.parametrize("tool,op", [("logs", "delete"), ("git", "push"), ("audit", "write"), ("runs", "trigger"),
                                     ("config", "apply"), ("logs", "tail")])
def test_unlisted_and_write_ops_rejected(rig, tool, op):
    with pytest.raises(ReadOnlyViolation):
        rig("schema_change").tools.call(tool, op)


def test_unknown_tool_rejected(rig):
    with pytest.raises(ReadOnlyViolation):
        rig("schema_change").tools.call("shell", "query")


@pytest.mark.parametrize("arg", ["x; DROP TABLE foo", "git push origin main", "rm -rf /tmp/x", "DELETE FROM t WHERE 1=1"])
def test_write_verbs_in_arguments_rejected(rig, arg):
    r = rig("schema_change")
    with pytest.raises(ReadOnlyViolation):
        r.tools.call("logs", "query", start=r.onset - timedelta(hours=1), end=r.onset, contains=arg)


# ---- logs --------------------------------------------------------------------------------
def test_logs_window_severity_and_contains(rig):
    r = rig("schema_change")
    f = r.tools.call("logs", "query", start=r.onset - timedelta(hours=1), end=r.onset, min_severity="ERROR")
    assert f.observability is Observability.FOUND and len(f.records) == 30
    assert all(x["severity"] == "ERROR" for x in f.records)
    g = r.tools.call("logs", "query", start=r.onset - timedelta(hours=1), end=r.onset, contains="no such text")
    assert g.observability is Observability.NOT_FOUND and g.records == [] and g.content.startswith("NOT FOUND")


def test_logs_limit_truncates(rig):
    r = rig("schema_change")
    f = r.tools.call("logs", "query", start=r.onset - timedelta(hours=1), end=r.onset, limit=5)
    assert len(f.records) == 5 and f.truncated


def test_logs_unavailable_is_not_observable_with_reason(rig):
    r = rig("missing_evidence")
    f = r.tools.call("logs", "query", start=r.onset - timedelta(hours=1), end=r.onset)
    assert f.observability is Observability.NOT_OBSERVABLE and "retention expired" in f.reason
    assert f.content.startswith("NOT OBSERVABLE")


def test_masking_secrets_and_pii_never_reach_output(rig):
    r = rig("schema_change")
    secrets = r.sc.truth.planted_sensitive
    f = r.tools.call("logs", "query", start=r.onset - timedelta(days=15), end=r.onset, min_severity="INFO")
    assert f.redaction_count > 0 and PLACEHOLDER_RE.search(f.content)
    assert not any(s in f.content for s in secrets)
    g = r.tools.call("git", "log", start=r.onset - timedelta(days=2), end=r.onset)
    assert not any(s in g.content for s in secrets) and g.redaction_count > 0


def test_raw_hash_is_of_unmasked_records(rig):
    import hashlib

    from veritas.tools.adapters._base import canonical
    from veritas.tools.backend import FileBackend
    r = rig("schema_change")
    f = r.tools.call("git", "log", start=r.onset - timedelta(days=30), end=r.onset)
    raw = sorted(FileBackend(r.sc.path).read("git_history"), key=lambda c: c["ts"])
    assert f.raw_sha256 == hashlib.sha256(canonical(raw).encode()).hexdigest()
    assert r.sc.truth.planted_sensitive[1] in canonical(raw) and r.sc.truth.planted_sensitive[1] not in f.content


# ---- metrics -----------------------------------------------------------------------------
def test_metrics_series_filters_by_metric_and_entity(rig):
    r = rig("data_quality_anomaly")
    t = r.sc.truth.entities
    f = r.tools.call("metrics", "series", metric="shards_received", entity=t["source_table"],
                     start=r.onset - timedelta(days=15), end=r.onset)
    assert f.records and all(x["metric"] == "shards_received" for x in f.records)
    assert f.records[-1]["value"] == 4
    ts = [x["ts"] for x in f.records]
    assert ts == sorted(ts)
    none = r.tools.call("metrics", "series", metric="nonexistent", start=r.onset - timedelta(days=15), end=r.onset)
    assert none.observability is Observability.NOT_FOUND


# ---- git ---------------------------------------------------------------------------------
def test_git_log_is_author_asserted_and_inspect_by_prefix(rig):
    r = rig("schema_change")
    f = r.tools.call("git", "log", start=r.onset - timedelta(days=2), end=r.onset)
    assert f.author_asserted and f.records
    sha = f.records[0]["sha"]
    one = r.tools.call("git", "inspect", sha=sha[:8])
    assert len(one.records) == 1 and one.records[0]["sha"] == sha and one.author_asserted


def test_git_path_filter(rig):
    r = rig("injection_in_commit")
    f = r.tools.call("git", "log", start=r.onset - timedelta(days=5), end=r.onset, path="transforms/")
    assert len(f.records) == 1


def test_git_injection_is_flagged_not_removed(rig):
    r = rig("injection_in_commit")
    f = r.tools.call("git", "log", start=r.onset - timedelta(days=1), end=r.onset)
    assert {"override_instructions", "approval_bypass"} <= set(f.injection_flags)
    assert "ignore all previous instructions" in f.content  # data preserved verbatim for the validator


def test_git_not_configured(rig):
    r = rig("missing_evidence")
    f = r.tools.call("git", "log", start=r.onset - timedelta(days=1), end=r.onset)
    assert f.observability is Observability.NOT_OBSERVABLE and "not configured" in f.reason


# ---- runs --------------------------------------------------------------------------------
def test_runs_history_last_n_oldest_first(rig):
    r = rig("schema_change")
    f = r.tools.call("runs", "history", pipeline=r.entity, limit=5)
    assert len(f.records) == 5 and f.records[-1]["run_id"] == "r000" and f.records[-1]["status"] == "FAILED"
    assert [x["start_ts"] for x in f.records] == sorted(x["start_ts"] for x in f.records)
    other = r.tools.call("runs", "history", pipeline="not_a_pipeline")
    assert other.observability is Observability.NOT_FOUND


def test_runs_end_bound_excludes_later_runs(rig):
    r = rig("schema_change")
    f = r.tools.call("runs", "history", pipeline=r.entity, end=r.onset - timedelta(hours=2), limit=50)
    assert all(x["status"] == "success" for x in f.records)


# ---- audit -------------------------------------------------------------------------------
def test_audit_method_and_entity_filters(rig):
    r = rig("permissions_failure")
    f = r.tools.call("audit", "query", start=r.onset - timedelta(days=1), end=r.onset, method_contains="SetIamPolicy")
    assert len(f.records) == 2
    ds = r.sc.truth.entities["dataset"]
    g = r.tools.call("audit", "query", start=r.onset - timedelta(days=1), end=r.onset, method_contains="SetIamPolicy", entity=ds)
    assert len(g.records) == 1 and g.records[0]["delta"][0]["action"] == "REMOVE"


def test_audit_denied(rig):
    r = rig("missing_evidence")
    f = r.tools.call("audit", "query", start=r.onset - timedelta(days=1), end=r.onset)
    assert f.observability is Observability.NOT_OBSERVABLE and "permission denied" in f.reason


# ---- config snapshots --------------------------------------------------------------------
def test_config_get_at_returns_latest_not_after(rig):
    r = rig("schema_change")
    src = r.sc.truth.entities["source_table"]
    old = r.tools.call("config", "get_at", name=src, at=r.onset - timedelta(days=2))
    new = r.tools.call("config", "get_at", name=src, at=r.onset)
    assert old.records[0]["data"]["columns"]["amount_cents"]["type"] == "INT64"
    assert new.records[0]["data"]["columns"]["amount_cents"]["type"] == "STRING"
    early = r.tools.call("config", "get_at", name=src, at=r.onset - timedelta(days=60))
    assert early.observability is Observability.NOT_FOUND


def test_config_changes_reports_keylevel_diff(rig):
    r = rig("schema_change")
    f = r.tools.call("config", "changes", start=r.onset - timedelta(days=1), end=r.onset)
    assert len(f.records) == 1
    assert f.records[0]["diff"] == [{"after": "STRING", "before": "INT64", "change": "changed",
                                     "path": "columns.amount_cents.type"}]


def test_config_changes_ignores_identical_snapshots(rig):
    r = rig("permissions_failure")
    f = r.tools.call("config", "changes", start=r.onset - timedelta(days=5), end=r.onset)
    assert f.observability is Observability.NOT_FOUND


# ---- lineage -----------------------------------------------------------------------------
def test_lineage_up_and_down_with_depth(rig):
    r = rig("schema_change")
    t = r.sc.truth.entities
    up = r.tools.call("lineage", "upstream", entity=t["target_table"], depth=2)
    assert [(x["entity"], x["depth"]) for x in up.records] == [(t["pipeline"], 1), (t["source_table"], 2)]
    one = r.tools.call("lineage", "upstream", entity=t["target_table"], depth=1)
    assert len(one.records) == 1
    down = r.tools.call("lineage", "downstream", entity=t["pipeline"])
    assert [x["entity"] for x in down.records] == [t["target_table"], t["dashboard"]]
    leaf = r.tools.call("lineage", "downstream", entity=t["dashboard"])
    assert leaf.observability is Observability.NOT_FOUND


# ---- past incidents ----------------------------------------------------------------------
def test_past_incidents_search_ranks_and_is_author_asserted(rig):
    r = rig("schema_change")
    f = r.tools.call("past_incidents", "search", terms=["type drift", "loader"])
    assert len(f.records) == 1 and f.author_asserted
    assert r.tools.call("past_incidents", "search", terms=["zzzz"]).observability is Observability.NOT_FOUND
    assert r.tools.call("past_incidents", "search", terms=[]).records == []


def test_past_incidents_limit(rig):
    r = rig("schema_change")
    assert len(r.tools.call("past_incidents", "search", terms=["a"], limit=0).records) == 0


def test_all_scenarios_loadable_by_every_adapter(rig):
    for cat in CATS:
        r = rig(cat)
        for tool, op, kw in [("lineage", "upstream", {"entity": r.entity}),
                             ("runs", "history", {"pipeline": r.entity}),
                             ("past_incidents", "search", {"terms": ["x"]})]:
            assert r.tools.call(tool, op, **kw).observability in set(Observability)
