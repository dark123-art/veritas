from datetime import timedelta

import pytest
from conftest import T0, make_draft

from veritas.core.evidence_store import EvidenceStore
from veritas.models import Claim, ClaimStatus, Observability
from veritas.validator import check_ref, normalize, quote_in, validate_claims

RUN = "run-1"
LOG = ('{"ts": "2026-01-01T10:00:00Z", "message": "Permission denied for sa-ingest on ds_main.orders"}\n'
       '{"ts": "2026-01-01T10:05:00Z", "message": "retry 3 failed"}')
AUDIT = '{"method": "SetIamPolicy", "ts": "2026-01-01T09:00:00Z", "delta": "REMOVE sa-ingest"}'
COMMIT = '{"sha": "ab12", "ts": "2026-01-01T09:30:00Z", "message": "fix: this fixes the permission issue"}'


@pytest.fixture
def store():
    s = EvidenceStore()
    s.append(make_draft(LOG, tool="logs.query"))                                    # E-0000
    s.append(make_draft(AUDIT, tool="audit.query", kind="audit_event"))             # E-0001
    s.append(make_draft(COMMIT, tool="git.log", author_asserted=True))              # E-0002
    s.append(make_draft("NOT FOUND: no schema changes", observability=Observability.NOT_FOUND))  # E-0003
    s.append(make_draft("NOT OBSERVABLE: permission denied reading logs", observability=Observability.NOT_OBSERVABLE))  # E-0004
    s.append(make_draft(LOG, run_id="other-run"))                                   # E-0005
    return s


def C(id, type, text, refs, **kw):
    return Claim(id=id, type=type, text=text, refs=[{"evidence_id": e, "quote": q} for e, q in refs], **kw)


def grade(store, claims, inventory=None):
    return validate_claims(claims, store, RUN, inventory=inventory)


def test_quote_matching_is_verbatim_nfkc_and_ellipsis_ordered():
    assert quote_in("Permission  denied\nfor", "x Permission denied for y")  # whitespace normalised
    assert quote_in("ｆｏｏ", "foo bar")  # NFKC
    assert quote_in("Permission denied…ds_main.orders", LOG)
    assert not quote_in("ds_main.orders…Permission denied", LOG)  # fragments must be in order
    assert not quote_in("permission denied", LOG)  # no case folding
    assert not quote_in("Permission denied for sa-other", LOG)  # no fuzzy matching
    assert normalize("a \u00a0 b") == "a b"


def test_fabricated_evidence_id_and_cross_run_evidence_are_invalid(store):
    r = grade(store, [C("C-001", "observation", "x happened", [("E-0999", "Permission denied")]),
                      C("C-002", "observation", "x happened", [("E-0005", "Permission denied")])])
    assert [c.status for c in r.claims] == [ClaimStatus.INVALID] * 2
    assert "does not exist" in r.results["C-001"].errors[0]
    assert "not this run" in r.results["C-002"].errors[0]
    assert not check_ref(r.claims[0].refs[0], store, RUN).ok


def test_paraphrased_quote_is_invalid(store):
    r = grade(store, [C("C-001", "observation", "access was denied", [("E-0000", "Access was denied for sa-ingest")])])
    assert r.status("C-001") is ClaimStatus.INVALID and "verbatim" in r.results["C-001"].errors[0]


def test_observability_rules(store):
    r = grade(store, [
        C("C-001", "observation", "no schema change", [("E-0003", "NOT FOUND: no schema changes")]),  # needs found
        C("C-002", "negative", "no schema changes", [("E-0003", "NOT FOUND: no schema changes")]),
        C("C-003", "negative", "no logs", [("E-0000", "Permission denied")]),  # found cannot support negative
        C("C-004", "observation", "logs exist", [("E-0004", "NOT OBSERVABLE")]),
        C("C-005", "observation", "could not observe the logs", [("E-0004", "NOT OBSERVABLE: permission denied reading logs")]),
    ])
    st = {c.id: c.status for c in r.claims}
    assert st == {"C-001": ClaimStatus.INVALID, "C-002": ClaimStatus.VALID, "C-003": ClaimStatus.INVALID,
                  "C-004": ClaimStatus.INVALID, "C-005": ClaimStatus.VALID}


def test_entity_and_number_matching(store):
    inv = frozenset({"sa-ingest", "ds_main.orders", "sa-unseen"})
    r = grade(store, [
        C("C-001", "observation", "sa-ingest was denied on ds_main.orders at 2026-01-01T10:00:00Z",
          [("E-0000", '"ts": "2026-01-01T10:00:00Z"…Permission denied for sa-ingest on ds_main.orders')]),
        C("C-002", "observation", "sa-unseen was denied", [("E-0000", "Permission denied")]),  # entity not in evidence
        C("C-003", "observation", "retry 3 failed", [("E-0000", "retry 3 failed")]),
        C("C-004", "observation", "retry 4 failed", [("E-0000", "retry 3 failed")]),  # wrong number
        C("C-005", "observation", "denied at 2026-01-01T10:09:00Z", [("E-0000", "Permission denied")]),  # wrong time
    ], inv)
    st = {c.id: c.status for c in r.claims}
    assert st["C-001"] is ClaimStatus.VALID and st["C-003"] is ClaimStatus.VALID
    assert st["C-002"] is ClaimStatus.INVALID and st["C-004"] is ClaimStatus.INVALID and st["C-005"] is ClaimStatus.INVALID


def chain(effect_quote_ev=("E-0000", '"ts": "2026-01-01T10:00:00Z"'), cause=("E-0001", '"ts": "2026-01-01T09:00:00Z"')):
    return [C("C-001", "observation", "the policy changed at 2026-01-01T09:00:00Z", [cause]),
            C("C-002", "observation", "errors started at 2026-01-01T10:00:00Z", [effect_quote_ev]),
            C("C-003", "causal_link", "the policy change explains the errors", [cause, effect_quote_ev],
              depends_on=["C-001", "C-002"]),
            C("C-004", "root_cause", "the policy change broke access", [cause], depends_on=["C-003"])]


def test_valid_chain_and_root_cause(store):
    r = grade(store, chain())
    assert [c.status for c in r.claims] == [ClaimStatus.VALID] * 4
    assert r.results["C-003"].temporal_verified and r.results["C-004"].tools == {"audit.query", "logs.query"}


def test_cause_after_effect_is_invalid_and_propagates_to_the_root_cause(store):
    late = ("E-0001", '"ts": "2026-01-01T09:00:00Z"')
    r = grade(store, chain(effect_quote_ev=("E-0000", '"ts": "2026-01-01T10:00:00Z"'), cause=("E-0000", '"ts": "2026-01-01T10:05:00Z"')))
    assert r.status("C-003") is ClaimStatus.INVALID and r.status("C-004") is ClaimStatus.INVALID
    assert "after effect" in " ".join(r.results["C-003"].errors)


def test_skew_tolerance_allows_small_inversions(store):
    s = EvidenceStore()
    s.append(make_draft('{"ts": "2026-01-01T10:01:00Z", "m": "cause"}'))
    s.append(make_draft('{"ts": "2026-01-01T10:00:00Z", "m": "effect"}'))
    cl = [C("C-001", "observation", "cause at 2026-01-01T10:01:00Z", [("E-0000", '"ts": "2026-01-01T10:01:00Z"')]),
          C("C-002", "observation", "effect at 2026-01-01T10:00:00Z", [("E-0001", '"ts": "2026-01-01T10:00:00Z"')]),
          C("C-003", "causal_link", "cause explains effect", [("E-0000", '"m": "cause"'), ("E-0001", '"m": "effect"')],
            depends_on=["C-001", "C-002"])]
    assert validate_claims(cl, s, RUN).status("C-003") is not ClaimStatus.INVALID


def test_root_cause_needs_a_causal_link_chain(store):
    r = grade(store, [C("C-001", "root_cause", "the policy change broke access", [("E-0001", "SetIamPolicy")])])
    assert r.status("C-001") is ClaimStatus.INVALID and "causal_link" in r.results["C-001"].errors[0]


def test_author_asserted_evidence_alone_cannot_support_a_root_cause(store):
    q = ("E-0002", "this fixes the permission issue")
    cl = [C("C-001", "observation", "a commit changed things at 2026-01-01T09:30:00Z", [("E-0002", '"ts": "2026-01-01T09:30:00Z"')]),
          C("C-002", "observation", "the commit says it fixes the permission issue", [q]),
          C("C-003", "causal_link", "the commit caused the issue", [q], depends_on=["C-001", "C-002"]),
          C("C-004", "root_cause", "the commit caused the issue", [q], depends_on=["C-003"])]
    r = grade(store, cl)
    assert r.status("C-004") is ClaimStatus.INVALID
    assert "not author_asserted" in " ".join(r.results["C-004"].errors)
    assert "author_asserted_only" in r.results["C-003"].weak_reasons


def test_single_source_causal_chain_is_weak(store):
    a = ("E-0000", '"ts": "2026-01-01T10:00:00Z"')
    b = ("E-0000", '"ts": "2026-01-01T10:05:00Z"')
    cl = [C("C-001", "observation", "first at 2026-01-01T10:00:00Z", [a]), C("C-002", "observation", "second at 2026-01-01T10:05:00Z", [b]),
          C("C-003", "causal_link", "first explains second", [a, b], depends_on=["C-001", "C-002"]),
          C("C-004", "root_cause", "first is the cause", [a], depends_on=["C-003"])]
    r = grade(store, cl)
    assert r.status("C-004") is ClaimStatus.WEAK and "single_source" in r.results["C-004"].weak_reasons


def test_missing_dependency_and_cycles_are_invalid(store):
    r = grade(store, [C("C-001", "observation", "x", [("E-0000", "retry 3 failed")], depends_on=["C-009"]),
                      C("C-002", "observation", "x", [("E-0000", "retry 3 failed")], depends_on=["C-003"]),
                      C("C-003", "observation", "x", [("E-0000", "retry 3 failed")], depends_on=["C-002"])])
    assert all(c.status is ClaimStatus.INVALID for c in r.claims)


def test_validator_runs_against_masked_stored_text_only(store):
    s = EvidenceStore()
    s.append(make_draft("owner «EMAIL_3f9a» changed the role"))
    ok = Claim(id="C-001", type="observation", text="owner changed the role", refs=[{"evidence_id": "E-0000", "quote": "«EMAIL_3f9a» changed the role"}])
    leak = Claim(id="C-002", type="observation", text="owner changed the role", refs=[{"evidence_id": "E-0000", "quote": "bob@example.com changed the role"}])
    r = validate_claims([ok, leak], s, RUN)
    assert r.status("C-001") is ClaimStatus.VALID and r.status("C-002") is ClaimStatus.INVALID


def test_absent_entity_error_names_evidence_that_contains_it_but_still_rejects(store):
    inv = frozenset({"sa-ingest", "ds_main.orders", "sa-unseen"})
    r = grade(store, [
        C("C-001", "observation", "ds_main.orders was affected", [("E-0001", "SetIamPolicy")]),  # it is in E-0000
        C("C-002", "observation", "sa-unseen was denied", [("E-0000", "Permission denied")]),  # it is nowhere
        C("C-003", "negative", "no changes to ds_main.orders", [("E-0003", "NOT FOUND: no schema changes")]),
    ], inv)
    assert all(c.status is ClaimStatus.INVALID for c in r.claims)
    (one,), (two,), (three,) = (r.results[f"C-00{i}"].errors for i in (1, 2, 3))
    assert "appears in E-0000:" in one and "E-0005" not in one  # E-0005 belongs to another run
    assert "no evidence this claim could cite" in two
    assert "E-0000" not in three  # a negative claim cannot cite found evidence, so it is not suggested


def test_citing_the_suggested_evidence_makes_the_claim_valid(store):
    r = grade(store, [C("C-001", "observation", "ds_main.orders was affected",
                        [("E-0001", "SetIamPolicy"), ("E-0000", "Permission denied")])], frozenset({"ds_main.orders"}))
    assert r.status("C-001") is ClaimStatus.VALID


def test_a_single_plain_word_is_not_a_quote(store):
    bad = C("C-001", "observation", "there was a retry", [("E-0000", "retry")])
    ok = C("C-002", "observation", "the policy was set", [("E-0001", "SetIamPolicy")])
    r = grade(store, [bad, ok])
    assert "single word" in r.results["C-001"].errors[0] and r.status("C-002") is ClaimStatus.VALID


def test_a_quote_without_a_time_uses_the_time_of_its_record(store):
    def link(cause, effect):
        cl = [C("C-001", "observation", "a", [cause]), C("C-002", "observation", "b", [effect]),
              C("C-003", "causal_link", "a led to b", [cause, effect], depends_on=["C-001", "C-002"])]
        return grade(store, cl).results["C-003"]
    change, denied = ("E-0001", '"delta": "REMOVE sa-ingest"'), ("E-0000", "Permission denied for sa-ingest")
    assert link(change, denied).temporal_verified is True
    late = link(("E-0000", "retry 3 failed"), denied)  # 10:05 -> 10:00, but neither quote states a time
    assert late.temporal_verified is False and late.errors == [] and late.status is not ClaimStatus.INVALID


def test_the_time_of_a_record_is_never_the_time_of_something_it_refers_to():
    from veritas.validator import record_time
    from veritas.models import Evidence
    def ev(content, **kw):
        return Evidence(**make_draft(content, **kw).model_dump(), id="E-0001", content_sha256="0" * 64)
    e = ev('{"name": "cfg", "previous_ts": "2025-12-01T00:00:00Z", "ts": "2026-01-01T09:00:00Z"}\n{"name": "other"}')
    assert record_time('"name": "cfg"', e).isoformat() == "2026-01-01T09:00:00+00:00"
    assert record_time('"name": "other"', e) is None  # another record's time is not used
