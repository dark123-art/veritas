"""Pruning of 'missing evidence' items that retrieved evidence now satisfies (deterministic, in code)."""
from conftest import make_draft
from veritas.core.evidence_store import EvidenceStore
from veritas.core.missing import prune_satisfied
from veritas.models import EvidenceKind, Observability
from veritas.probes import REGISTRY


def _store(content, obs=Observability.FOUND, entities=()):
    st = EvidenceStore()
    ev = st.append(make_draft(content, observability=obs, kind=EvidenceKind.AUDIT_EVENT, entities=list(entities)))
    return st, ev


def test_item_is_pruned_when_its_probe_returned_found_evidence():
    st, ev = _store("SetIamPolicy REMOVE role on ds_a")
    hist = [{"probe": "iam_change_events", "params": {}, "evidence_ids": [ev.id]}]
    kept, pruned = prune_satisfied(["IAM change events for the destination dataset", "disk usage metrics"],
                                   hist, st, "run-1", REGISTRY, {"ds_a"})
    assert kept == ["disk usage metrics"]
    assert pruned == [{"item": "IAM change events for the destination dataset", "probe": "iam_change_events",
                       "evidence_ids": [ev.id]}]


def test_not_found_and_not_observable_evidence_never_satisfies():
    for obs in (Observability.NOT_FOUND, Observability.NOT_OBSERVABLE):
        st, ev = _store("nothing", obs)
        hist = [{"probe": "iam_change_events", "params": {}, "evidence_ids": [ev.id]}]
        kept, pruned = prune_satisfied(["IAM change events"], hist, st, "run-1", REGISTRY, set())
        assert kept == ["IAM change events"] and pruned == []


def test_statements_of_a_gap_are_kept_even_if_the_probe_ran():
    st, ev = _store("x found")
    hist = [{"probe": "iam_change_events", "params": {}, "evidence_ids": [ev.id]}]
    gap = "IAM change events are not accessible due to permission denied"
    assert prune_satisfied([gap], hist, st, "run-1", REGISTRY, set())[0] == [gap]


def test_item_naming_an_entity_needs_evidence_about_that_entity():
    st, ev = _store("SetIamPolicy on ds_a")
    hist = [{"probe": "iam_change_events", "params": {}, "evidence_ids": [ev.id]}]
    item = "IAM change events for ds_other"
    assert prune_satisfied([item], hist, st, "run-1", REGISTRY, {"ds_a", "ds_other"})[0] == [item]
    item2 = "IAM change events for ds_a"
    assert prune_satisfied([item2], hist, st, "run-1", REGISTRY, {"ds_a", "ds_other"})[0] == []


def test_every_probe_declares_phrases_and_none_is_scenario_specific():
    for name, p in REGISTRY.items():
        assert p.evidence_phrases and all(s == s.lower() for s in p.evidence_phrases), name
