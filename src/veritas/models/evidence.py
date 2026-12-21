"""Evidence models (design section 2). IDs are assigned by the store, never by an LLM."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import Field

from .common import _Frozen


class EvidenceKind(str, Enum):
    SIGNAL = "signal"
    LOG = "log"
    METRIC = "metric"
    AUDIT_EVENT = "audit_event"
    JOB_STATE = "job_state"
    SCHEMA = "schema"
    QUERY_RESULT = "query_result"
    CHANGE = "change"
    CONFIG = "config"
    TICKET = "ticket"
    DATA_PROFILE = "data_profile"
    SERVICE_HEALTH = "service_health"


class Observability(str, Enum):
    FOUND = "found"  # source returned matching data
    NOT_FOUND = "not_found"  # source fully queried, nothing matched (negative evidence)
    NOT_OBSERVABLE = "not_observable"  # error / permission denied / retention / sampling


class _EvidenceFields(_Frozen):
    """Fields common to a draft and a stored Evidence."""

    run_id: str
    kind: EvidenceKind
    probe: str  # probe name@version
    tool: str  # adapter method
    request: dict  # exact params (redacted)
    source_uri: str | None = None
    retrieved_at: datetime
    window_start: datetime | None = None
    window_end: datetime | None = None
    event_times: list[datetime] = []  # parsed timestamps inside content (UTC)
    observability: Observability
    content: str  # redacted, normalized; what quotes must match
    raw_sha256: str  # hash of pre-redaction bytes (raw not persisted)
    truncated: bool = False
    redaction_count: int = 0
    entities: list[str] = []  # resolved resource names
    author_asserted: bool = False  # human-written claims: commits, tickets, comments
    injection_flags: list[str] = []
    trust: Literal["untrusted_data"] = "untrusted_data"


class EvidenceDraft(_EvidenceFields):
    """What a probe or ingress hands to the store; has no id and no content hash yet."""


class Evidence(_EvidenceFields):
    id: str = Field(pattern=r"^E-\d{4,}$")  # assigned by the store
    content_sha256: str
