"""Append-only, sha256-hashed evidence store (SQLite).

Append-only is enforced in two layers: the class exposes no update/delete methods,
and SQLite triggers abort any UPDATE or DELETE on the table, even via raw SQL.
"""
from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path

from ..models import Evidence, EvidenceDraft

_SCHEMA = """
CREATE TABLE IF NOT EXISTS evidence (
    seq            INTEGER PRIMARY KEY,
    id             TEXT NOT NULL UNIQUE,
    run_id         TEXT NOT NULL,
    content_sha256 TEXT NOT NULL,
    data           TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_evidence_run ON evidence(run_id);
CREATE TRIGGER IF NOT EXISTS evidence_no_update
BEFORE UPDATE ON evidence
BEGIN
    SELECT RAISE(ABORT, 'evidence store is append-only: UPDATE rejected');
END;
CREATE TRIGGER IF NOT EXISTS evidence_no_delete
BEFORE DELETE ON evidence
BEGIN
    SELECT RAISE(ABORT, 'evidence store is append-only: DELETE rejected');
END;
"""


class EvidenceIntegrityError(Exception):
    """Stored evidence no longer matches its recorded hash."""


def format_evidence_id(seq: int) -> str:
    return f"E-{seq:04d}"


class EvidenceStore:
    def __init__(self, path: str | Path = ":memory:") -> None:
        # autocommit mode: transactions are managed explicitly in append()
        self._conn = sqlite3.connect(str(path), isolation_level=None)
        self._conn.executescript(_SCHEMA)

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> "EvidenceStore":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def append(self, draft: EvidenceDraft) -> Evidence:
        """Store a draft; the store assigns the E-nnnn id and content_sha256."""
        content_sha = hashlib.sha256(draft.content.encode("utf-8")).hexdigest()
        self._conn.execute("BEGIN IMMEDIATE")  # take the write lock before reading MAX(seq)
        try:
            seq = self._conn.execute("SELECT COALESCE(MAX(seq) + 1, 0) FROM evidence").fetchone()[0]
            ev = Evidence(
                id=format_evidence_id(seq),
                content_sha256=content_sha,
                **draft.model_dump(),
            )
            self._conn.execute(
                "INSERT INTO evidence (seq, id, run_id, content_sha256, data) VALUES (?,?,?,?,?)",
                (seq, ev.id, ev.run_id, content_sha, ev.model_dump_json()),
            )
            self._conn.execute("COMMIT")
        except BaseException:
            self._conn.execute("ROLLBACK")
            raise
        return ev

    def get(self, evidence_id: str) -> Evidence:
        row = self._conn.execute("SELECT data FROM evidence WHERE id = ?", (evidence_id,)).fetchone()
        if row is None:
            raise KeyError(evidence_id)
        return Evidence.model_validate_json(row[0])

    def __contains__(self, evidence_id: object) -> bool:
        return (
            self._conn.execute("SELECT 1 FROM evidence WHERE id = ?", (evidence_id,)).fetchone()
            is not None
        )

    def __len__(self) -> int:
        return self._conn.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]

    def list(self, run_id: str | None = None) -> list[Evidence]:
        if run_id is None:
            rows = self._conn.execute("SELECT data FROM evidence ORDER BY seq").fetchall()
        else:
            rows = self._conn.execute(
                "SELECT data FROM evidence WHERE run_id = ? ORDER BY seq", (run_id,)
            ).fetchall()
        return [Evidence.model_validate_json(r[0]) for r in rows]

    def verify(self) -> None:
        """Recompute every content hash; raise EvidenceIntegrityError on mismatch."""
        for seq, eid, recorded, data in self._conn.execute(
            "SELECT seq, id, content_sha256, data FROM evidence ORDER BY seq"
        ).fetchall():
            ev = Evidence.model_validate_json(data)
            actual = hashlib.sha256(ev.content.encode("utf-8")).hexdigest()
            if ev.id != eid or format_evidence_id(seq) != eid:
                raise EvidenceIntegrityError(f"id mismatch at seq {seq}")
            if actual != recorded or ev.content_sha256 != recorded:
                raise EvidenceIntegrityError(f"content hash mismatch for {eid}")
