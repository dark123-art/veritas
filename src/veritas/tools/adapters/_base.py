"""Shared plumbing for backend-driven adapters.

Every adapter result is a ``Fetched``: records already passed through the existing
``Firewall`` (masked, scanned for injection phrases). Probes only ever see ``Fetched``, so
unmasked source text cannot reach evidence, a prompt or a log.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Iterable

from ...firewall import Firewall
from ...firewall.redact import PLACEHOLDER_RE, fit
from ...models import Observability
from ..backend import Backend, SourceUnavailable
from ..base import Tool

DEFAULT_LIMIT = 200


def parse_ts(value: Any) -> datetime:
    """Parse an ISO-8601 string or datetime into an aware UTC datetime."""
    if isinstance(value, datetime):
        dt = value
    else:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(", ", ": "), default=str)


@dataclass(frozen=True)
class Fetched:
    """Masked adapter output plus the provenance an EvidenceDraft needs."""

    tool: str  # "<adapter>.<op>"
    source: str
    request: dict[str, Any]
    source_uri: str
    records: list[dict[str, Any]]  # masked
    observability: Observability
    reason: str | None = None
    raw_sha256: str = ""  # sha256 of the pre-mask canonical records
    redaction_count: int = 0
    injection_flags: list[str] = field(default_factory=list)
    author_asserted: bool = False
    truncated: bool = False

    @property
    def content(self) -> str:
        """Deterministic text rendering; evidence quotes are verbatim substrings of this."""
        if self.observability is Observability.NOT_OBSERVABLE:
            return f"NOT OBSERVABLE: {self.source}: {self.reason}"
        if not self.records:
            return f"NOT FOUND: no {self.source} records matched {canonical(self.request)}"
        return "\n".join(canonical(r) for r in self.records)


class BackedTool(Tool):
    """Intermediate base: holds the backend and firewall. Not itself registrable (no name/ops)."""

    source: str = ""
    author_asserted: bool = False

    def __init__(self, backend: Backend, firewall: Firewall | None = None):
        self.backend = backend
        self.firewall = firewall or Firewall()

    def _load(self) -> list[dict[str, Any]] | dict[str, Any]:
        return self.backend.read(self.source)

    def _fetch(
        self,
        op: str,
        request: dict[str, Any],
        select: Callable[[Any], Iterable[dict[str, Any]]],
        *,
        limit: int = DEFAULT_LIMIT,
        author_asserted: bool | None = None,
        newest: bool = False,
    ) -> Fetched:
        """``newest``: of rows in time order, a cut keeps the last ones."""
        tool = f"{self.name}.{op}"
        uri = self.backend.uri(self.source)
        req = self.firewall.masker.mask_obj({k: _jsonable(v) for k, v in request.items()})
        try:
            data = self._load()
        except SourceUnavailable as exc:
            reason = self.firewall.masker.mask_text(str(exc))
            return Fetched(tool, self.source, req, uri, [], Observability.NOT_OBSERVABLE, reason)
        rows = list(select(data))
        truncated = len(rows) > limit
        rows = (rows[-limit:] if newest else rows[:limit]) if truncated else rows
        raw = canonical(rows)
        asserted = self.author_asserted if author_asserted is None else author_asserted
        masked_rows: list[dict[str, Any]] = []
        count = 0
        flags: set[str] = set()
        for row in rows:
            ing = self.firewall.ingest(canonical(fit(self.firewall.masker.mask_obj(row))), self.source, author_asserted=asserted)
            masked_rows.append(json.loads(ing.masked))
            count += len(PLACEHOLDER_RE.findall(ing.masked))
            flags.update(f.pattern for f in ing.injection_flags)
        bad = getattr(self.backend, "unreadable", {}).get(self.source, 0)
        why = f"{bad} line(s) of this source could not be read" if bad else None
        if bad and not masked_rows:  # what is missing may have been in those lines
            return Fetched(tool, self.source, req, uri, [], Observability.NOT_OBSERVABLE, why)
        return Fetched(
            tool=tool, source=self.source, request=req, source_uri=uri, records=masked_rows, reason=why,
            observability=Observability.FOUND if masked_rows else Observability.NOT_FOUND,
            raw_sha256=hashlib.sha256(raw.encode("utf-8")).hexdigest(),
            redaction_count=count, injection_flags=sorted(flags),
            author_asserted=asserted, truncated=truncated or bool(bad),
        )


def _jsonable(v: Any) -> Any:
    if isinstance(v, datetime):
        return iso(v)
    if isinstance(v, (list, tuple, set, frozenset)):
        return [_jsonable(x) for x in v]
    return v


def in_window(rec_ts: Any, start: datetime | None, end: datetime | None) -> bool:
    t = parse_ts(rec_ts)
    return (start is None or t >= parse_ts(start)) and (end is None or t <= parse_ts(end))


def mentions(rec: dict[str, Any], term: str | None) -> bool:
    return term is None or term.lower() in canonical(rec).lower()
