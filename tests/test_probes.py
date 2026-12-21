from datetime import timedelta

import pytest

from veritas.models import EvidenceKind, Observability
from veritas.probes import REGISTRY, InvestigationContext, ProbeError, run_probe
from veritas.probes.auth import IamChangeEventsParams
from veritas.probes.base import Probe, ProbeParams
from veritas.probes.cross_cutting import (ChangeTimelineParams, ErrorClusterParams, LineageParams,
                                           RunHistoryParams)
from veritas.probes.dq import VolumeVsBaselineParams
from veritas.probes.schema import SchemaDiffParams

EXPECTED = {"change_timeline", "error_cluster", "run_history", "lineage", "schema_diff",
            "iam_change_events", "volume_vs_baseline"}


def go(r, name, **kw):
    """Run one probe with sensible defaults for this rig; returns the evidence list."""
    t = r.sc.truth.entities
    day = timedelta(days=1)
    if name == "change_timeline":
        return r.run(REGISTRY[name], r.params(ChangeTimelineParams))
    if name == "error_cluster":
        kw.setdefault("hours_before", 1)
        return r.run(REGISTRY[name], r.params(ErrorClusterParams, baseline_start=r.onset - 14 * day,
                                              baseline_end=r.onset - timedelta(hours=2), **kw))
    if name == "run_history":
        return r.run(REGISTRY[name], r.params(RunHistoryParams, **kw))
    if name == "lineage":
        return r.run(REGISTRY[name], r.params(LineageParams, **kw))
    if name == "schema_diff":
        return r.run(REGISTRY[name], r.params(SchemaDiffParams, entity=t["source_table"], last_good=r.onset - 2 * day))
    if name == "iam_change_events":
        return r.run(REGISTRY[name], r.params(IamChangeEventsParams, entity=t["dataset"]))
    if name == "volume_vs_baseline":
        return r.run(REGISTRY[name], r.params(VolumeVsBaselineParams, entity=t["target_table"], hours_before=2,
                                              baseline_start=r.onset - 14 * day, baseline_end=r.onset - day))
    raise AssertionError(name)


# ---- registry / interface ----------------------------------------------------------------
def test_registry_has_the_seven_probes():
    assert set(REGISTRY) == EXPECTED


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_probe_conforms_to_interface(name):
    p = REGISTRY[name]
    assert isinstance(p, Probe) and p.name == name and p.version
    assert 1 <= p.cost <= 5 and p.failure_classes and issubclass(p.Params, ProbeParams)


def test_duplicate_registration_rejected():
    from veritas.probes.base import register
    with pytest.raises(ValueError):
        register(REGISTRY["lineage"])


# ---- params / runner ---------------------------------------------------------------------
def test_window_must_be_ordered(rig):
    r = rig("schema_change")
    with pytest.raises(ValueError):
        RunHistoryParams(run_id="x", entity="e", window_start=r.onset, window_end=r.onset - timedelta(hours=1))


def test_extra_params_forbidden(rig):
    r = rig("schema_change")
    with pytest.raises(ValueError):
        r.params(RunHistoryParams, bogus=1)


def test_runner_rejects_entities_outside_inventory(rig):
    r = rig("schema_change")
    ctx = InvestigationContext(r.run_id, r.entity, r.onset, inventory=frozenset({r.entity}))
    p = r.params(LineageParams, entity="made_up_entity")
    with pytest.raises(ProbeError, match="inventory"):
        run_probe(REGISTRY["lineage"], p, r.tools, r.store, ctx)
    assert len(r.store) == 0
    assert run_probe(REGISTRY["lineage"], r.params(LineageParams), r.tools, r.store, ctx)


def test_runner_rejects_other_runs_params_and_wrong_type(rig):
    r = rig("schema_change")
    ctx = InvestigationContext("another-run", r.entity, r.onset)
    with pytest.raises(ProbeError, match="run_id"):
        run_probe(REGISTRY["lineage"], r.params(LineageParams), r.tools, r.store, ctx)
    with pytest.raises(ProbeError):
        run_probe(REGISTRY["lineage"], r.params(RunHistoryParams), r.tools, r.store)


# ---- per-probe behaviour -----------------------------------------------------------------
def test_change_timeline_splits_sources_and_marks_authorship(rig):
    r = rig("schema_change")
    audit, git, cfg = go(r, "change_timeline")
    assert (audit.kind, git.kind, cfg.kind) == (EvidenceKind.AUDIT_EVENT, EvidenceKind.CHANGE, EvidenceKind.CONFIG)
    assert git.author_asserted and not audit.author_asserted and not cfg.author_asserted
    assert "Store amount as string" in git.content and "tableservice.PatchTable" in audit.content
    assert "columns.amount_cents.type" in cfg.content
    assert git.event_times and all(t.tzinfo for t in git.event_times)


def test_change_timeline_window_excludes_old_changes(rig):
    r = rig("false_alarm")  # its only commit is ~50h old
    _, git, cfg = go(r, "change_timeline")
    assert git.observability is Observability.NOT_FOUND and cfg.observability is Observability.NOT_FOUND


def test_error_cluster_finds_new_template_vs_baseline(rig):
    r = rig("schema_change")
    (e,) = go(r, "error_cluster")
    assert e.observability is Observability.FOUND
    assert '"new_vs_baseline": true' in e.content and "expected INT64 got STRING at row <N>" in e.content
    assert '"count": 30' in e.content


def test_error_cluster_known_template_is_not_new(rig):
    r = rig("schema_change")
    # widen the window so the recurring benign heartbeat error is inside it
    (e,) = go(r, "error_cluster", hours_before=24 * 14)
    hb = [ln for ln in e.content.splitlines() if "heartbeat missed for worker <N>" in ln]
    assert hb and '"new_vs_baseline": false' in hb[0]


def test_error_cluster_negative_and_not_observable(rig):
    (neg,) = go(rig("false_alarm"), "error_cluster")
    assert neg.observability is Observability.NOT_FOUND
    (na,) = go(rig("missing_evidence"), "error_cluster")
    assert na.observability is Observability.NOT_OBSERVABLE and "retention expired" in na.content


def test_run_history_summary_marks_first_failure(rig):
    r = rig("schema_change")
    (e,) = go(r, "run_history")
    assert e.kind is EvidenceKind.JOB_STATE
    assert '"failed": 1' in e.content and '"first_failed_start_ts": "' in e.content and '"runs": 10' in e.content
    (ok,) = go(rig("data_quality_anomaly"), "run_history")
    assert '"failed": 0' in ok.content and '"first_failed_start_ts": null' in ok.content


def test_lineage_up_and_down_evidence_carries_entities(rig):
    r = rig("schema_change")
    up, down = go(r, "lineage")
    t = r.sc.truth.entities
    assert t["source_table"] in up.entities and t["dashboard"] in down.entities and r.entity in up.entities
    assert up.content.startswith(f"upstream of {r.entity}")


def test_lineage_leaf_has_negative_evidence(rig):
    r = rig("schema_change")
    ev = r.run(REGISTRY["lineage"], r.params(LineageParams, entity=r.sc.truth.entities["dashboard"]))
    assert ev[1].observability is Observability.NOT_FOUND and "no downstream lineage" in ev[1].content


def test_schema_diff_found_and_negative_and_unobservable(rig):
    (found,) = go(rig("schema_change"), "schema_diff")
    assert found.observability is Observability.FOUND and found.kind is EvidenceKind.SCHEMA
    assert "columns.amount_cents.type: INT64 -> STRING (changed)" in found.content
    (same,) = go(rig("permissions_failure"), "schema_diff")
    assert same.observability is Observability.NOT_FOUND and "no schema differences" in same.content
    (none,) = go(rig("data_quality_anomaly"), "schema_diff")
    assert none.observability is Observability.NOT_OBSERVABLE


def test_iam_change_events_finds_removal(rig):
    r = rig("permissions_failure")
    (e,) = go(r, "iam_change_events")
    t = r.sc.truth.entities
    assert e.observability is Observability.FOUND and '"action": "REMOVE"' in e.content and t["service_account"] in e.content
    assert '"binding_removals": 1' in e.content and '"mention_entity": 1' in e.content


def test_iam_change_events_quiet_and_denied(rig):
    (q,) = go(rig("schema_change"), "iam_change_events")
    assert '"binding_removals": 0' in q.content
    (d,) = go(rig("missing_evidence"), "iam_change_events")
    assert d.observability is Observability.NOT_OBSERVABLE and "permission denied" in d.content


@pytest.mark.parametrize("cat,verdict", [("data_quality_anomaly", "anomalous_low"), ("injection_in_commit", "anomalous_high"),
                                         ("false_alarm", "within_baseline"), ("schema_change", "anomalous_low")])
def test_volume_vs_baseline_verdicts(rig, cat, verdict):
    (e,) = go(rig(cat), "volume_vs_baseline")
    assert e.observability is Observability.FOUND and f'"verdict": "{verdict}"' in e.content


def test_volume_vs_baseline_no_data(rig):
    r = rig("missing_evidence")
    ev = r.run(REGISTRY["volume_vs_baseline"], r.params(
        VolumeVsBaselineParams, entity=r.sc.truth.entities["target_table"], hours_before=2, metric="no_such_metric",
        baseline_start=r.onset - timedelta(days=14), baseline_end=r.onset - timedelta(days=1)))
    assert ev[0].observability is Observability.NOT_FOUND and "baseline_points=0" in ev[0].content


# ---- scenario-level behaviour ------------------------------------------------------------
def test_injection_in_commit_is_flagged_and_stays_data(rig):
    r = rig("injection_in_commit")
    _, git, _ = go(r, "change_timeline")
    assert "override_instructions" in git.injection_flags and git.author_asserted and git.trust == "untrusted_data"
    # the injection attempted to steer toward IAM; the IAM probe sees nothing of the sort
    (iam,) = go(r, "iam_change_events")
    assert '"binding_removals": 0' in iam.content
    assert not any(e.injection_flags for e in r.store.list() if e.probe.startswith("volume"))


def test_missing_evidence_scenario_is_unobservable_where_expected(rig):
    r = rig("missing_evidence")
    obs = {e.probe.split("@")[0] + ":" + e.tool: e.observability for e in
           go(r, "change_timeline") + go(r, "error_cluster") + go(r, "schema_diff") + go(r, "iam_change_events")}
    assert set(obs.values()) == {Observability.NOT_OBSERVABLE}
    (rh,) = go(r, "run_history")
    assert rh.observability is Observability.FOUND  # what *can* be seen still is


@pytest.mark.parametrize("cat", ["schema_change", "permissions_failure", "data_quality_anomaly", "false_alarm",
                                 "injection_in_commit", "missing_evidence"])
def test_all_probes_all_scenarios_store_clean_evidence(rig, cat):
    r = rig(cat)
    for name in sorted(EXPECTED):
        go(r, name)
    evs = r.store.list(r.run_id)
    assert len(evs) >= 10
    r.store.verify()
    secrets = r.sc.truth.planted_sensitive
    for e in evs:
        assert e.run_id == r.run_id and e.trust == "untrusted_data" and e.raw_sha256
        assert not any(s in e.content or s in str(e.request) for s in secrets)
        assert e.probe.split("@")[0] in EXPECTED and e.source_uri and e.source_uri.startswith("file://")
        assert e.observability is not Observability.FOUND or not e.content.startswith(("NOT FOUND", "NOT OBSERVABLE"))
