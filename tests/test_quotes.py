"""Quotes that differ from the source only in form get the stored text. Paraphrases never do."""
import pytest

from conftest import make_draft
from veritas.core.evidence_store import EvidenceStore
from veritas.models import EvidenceRef
from veritas.reasoning.quotes import align, drop_malformed_refs
from veritas.validator import check_ref

COMMIT = r'{"message": "Fix join ordering.\n\nSee \"notes\"", "sha": "ab12"}'
LOG = '{"message": "Disk   full on /var/lib/x", "code": 28}\n{"message": "retry 3 failed"}'


@pytest.fixture
def store():
    s = EvidenceStore()
    s.append(make_draft(COMMIT))  # E-0000
    s.append(make_draft(LOG))  # E-0001
    s.append(make_draft("the job on worker 7 was stopped", run_id="other"))  # E-0002
    return s


def ref(i, quote):
    return EvidenceRef(evidence_id=f"E-{i:04d}", quote=quote)


@pytest.mark.parametrize("i,quote,stored", [
    (0, "FIX join ordering", "Fix join ordering"),
    (0, 'join ordering.\n\nSee "notes"', r'join ordering.\n\nSee \"notes\"'),
    (1, "disk full on /VAR/lib/x", "Disk   full on /var/lib/x"),
    (1, "DISK FULL…retry 3 Failed", "Disk   full…retry 3 failed"),
])
def test_same_characters_in_another_form_become_the_stored_text(store, i, quote, stored):
    out = align(ref(i, quote), store, "run-1")
    assert (out.evidence_id, out.quote) == (f"E-{i:04d}", stored) and check_ref(out, store, "run-1").ok


def test_a_quote_that_is_already_exact_is_left_alone(store):
    r = ref(1, "retry 3 failed")
    assert align(r, store, "run-1") is r


@pytest.mark.parametrize("quote", ["the disk was full", "retry 4 failed", "Disk full on /var/lib/y", "retry 3 failed…Disk full"])
def test_paraphrases_and_changed_facts_stay_wrong(store, quote):
    r = ref(1, quote)
    assert align(r, store, "run-1") == r and not check_ref(r, store, "run-1").ok


def test_a_wrong_id_is_corrected_only_when_one_other_evidence_has_the_text(store):
    assert align(ref(0, "Disk full on /var/lib/x"), store, "run-1").evidence_id == "E-0001"
    assert align(ref(9, "Disk full on /var/lib/x"), store, "run-1").evidence_id == "E-0001"
    assert align(ref(0, "retry 3 failed"), store, "run-1").evidence_id == "E-0000"  # too short to tell
    assert align(ref(0, "the job on worker 7 was stopped"), store, "run-1").evidence_id == "E-0000"  # another run's
    store.append(make_draft(LOG))
    assert align(ref(0, "Disk full on /var/lib/x"), store, "run-1").evidence_id == "E-0000"  # in two places


def test_stance_is_kept(store):
    r = EvidenceRef(evidence_id="E-0001", quote="RETRY 3 failed", stance="contradicts")
    assert align(r, store, "run-1").stance == "contradicts"


def test_malformed_refs_are_removed_and_their_items_stay():
    good = {"evidence_id": "E-0001", "quote": "retry 3"}
    raw = {"why_not": [{"text": "a", "refs": [good, {"evidence_id": "E-1", "quote": "abc"}, None]}, "odd", {"refs": "x"}], "k": 1}
    assert drop_malformed_refs(raw, "why_not", "absent") == {"why_not": [{"text": "a", "refs": [good]}, "odd", {"refs": "x"}], "k": 1}
