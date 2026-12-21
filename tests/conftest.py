from datetime import datetime, timezone

import pytest

from veritas.models import EvidenceDraft, EvidenceKind, Observability

T0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)


def make_draft(content: str = "job failed with exit code 1", **over) -> EvidenceDraft:
    fields = dict(
        run_id="run-1",
        kind=EvidenceKind.LOG,
        probe="error_cluster@1",
        tool="logs.query",
        request={"filter": "severity>=ERROR"},
        retrieved_at=T0,
        observability=Observability.FOUND,
        content=content,
        raw_sha256="0" * 64,
    )
    fields.update(over)
    return EvidenceDraft(**fields)


@pytest.fixture
def draft():
    return make_draft
