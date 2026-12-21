import hashlib
import sqlite3

import pytest

from veritas.core.evidence_store import EvidenceIntegrityError, EvidenceStore
from veritas.models import Evidence, Observability

from conftest import make_draft


@pytest.fixture
def store():
    with EvidenceStore() as s:
        yield s


def test_ids_are_sequential_from_e_0000(store):
    ids = [store.append(make_draft(f"c{i}")).id for i in range(3)]
    assert ids == ["E-0000", "E-0001", "E-0002"]
    assert len(store) == 3


def test_sha256_assigned_by_store(store):
    ev = store.append(make_draft("héllo"))
    assert ev.content_sha256 == hashlib.sha256("héllo".encode()).hexdigest()


def test_round_trip_get_and_list(store):
    a = store.append(make_draft("one", run_id="r1"))
    b = store.append(make_draft("two", run_id="r2", observability=Observability.NOT_FOUND))
    assert store.get(a.id) == a and store.get(b.id) == b
    assert store.list() == [a, b]
    assert store.list("r2") == [b]
    assert "E-0001" in store and "E-0009" not in store
    assert isinstance(store.get("E-0000"), Evidence)


def test_get_unknown_raises(store):
    with pytest.raises(KeyError):
        store.get("E-9999")


def test_api_has_no_update_or_delete_methods():
    public = {n for n in dir(EvidenceStore) if not n.startswith("_")}
    assert not {n for n in public if n.startswith(("update", "delete", "remove", "set", "clear"))}


def test_raw_update_rejected(store):
    ev = store.append(make_draft("original"))
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        store._conn.execute("UPDATE evidence SET data = 'x' WHERE id = ?", (ev.id,))
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        store._conn.execute("UPDATE evidence SET content_sha256 = 'x'")
    assert store.get(ev.id).content == "original"


def test_raw_delete_rejected(store):
    ev = store.append(make_draft())
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        store._conn.execute("DELETE FROM evidence WHERE id = ?", (ev.id,))
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        store._conn.execute("DELETE FROM evidence")
    assert len(store) == 1


def test_duplicate_id_rejected(store):
    store.append(make_draft())
    with pytest.raises(sqlite3.IntegrityError):
        store._conn.execute(
            "INSERT INTO evidence (seq, id, run_id, content_sha256, data) VALUES (5,'E-0000','r','h','{}')"
        )


def test_failed_append_does_not_burn_an_id(store):
    store.append(make_draft("a"))
    with pytest.raises(Exception):
        store.append(make_draft("b").model_copy(update={"run_id": None}))  # bad draft -> validation error
    assert store.append(make_draft("c")).id == "E-0001"


def test_persists_across_reopen_and_continues_ids(tmp_path):
    path = tmp_path / "ev.db"
    with EvidenceStore(path) as s:
        first = s.append(make_draft("first"))
    with EvidenceStore(path) as s:
        assert s.get(first.id) == first
        assert s.append(make_draft("second")).id == "E-0001"
        # triggers survive reopen
        with pytest.raises(sqlite3.IntegrityError):
            s._conn.execute("DELETE FROM evidence")


def test_verify_passes_on_clean_store(store):
    for i in range(3):
        store.append(make_draft(f"c{i}"))
    store.verify()


def test_verify_detects_tampering_via_dropped_trigger(store):
    ev = store.append(make_draft("original"))
    c = store._conn
    c.execute("DROP TRIGGER evidence_no_update")
    tampered = ev.model_copy(update={"content": "forged"}).model_dump_json()
    c.execute("UPDATE evidence SET data = ? WHERE id = ?", (tampered, ev.id))
    with pytest.raises(EvidenceIntegrityError, match="hash mismatch"):
        store.verify()
