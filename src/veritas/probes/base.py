"""Probe protocol, context, evidence-draft helper and the probe runner (design §1.2)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, ClassVar, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, model_validator

from ..core.evidence_store import EvidenceStore
from ..models import Evidence, EvidenceDraft, EvidenceKind, FailureClass, Observability
from ..tools.adapters._base import Fetched, canonical, iso, parse_ts
from ..tools.readonly import ReadOnlyTools


@dataclass
class InvestigationContext:
    run_id: str
    entity: str  # the alerting entity
    onset: datetime
    inventory: frozenset[str] | None = None  # known entities; None = no check
    extra: dict[str, Any] = field(default_factory=dict)


class ProbeParams(BaseModel):
    """Common params. Subclasses add fields; ``entity_fields`` names those checked vs inventory."""

    model_config = ConfigDict(extra="forbid")
    entity_fields: ClassVar[tuple[str, ...]] = ("entity",)

    run_id: str
    entity: str
    window_start: datetime
    window_end: datetime

    @model_validator(mode="after")
    def _window(self):
        object.__setattr__(self, "window_start", parse_ts(self.window_start))
        object.__setattr__(self, "window_end", parse_ts(self.window_end))
        if self.window_end < self.window_start:
            raise ValueError("window_end precedes window_start")
        return self

    def entities(self) -> list[str]:
        out: list[str] = []
        for f in self.entity_fields:
            v = getattr(self, f)
            out.extend(v if isinstance(v, list) else [v])
        return [e for e in out if e]


BASELINE_SPAN = timedelta(days=7)


class BaselineParams(ProbeParams):
    """Compares the window with an earlier baseline, by default the 7 days before it."""

    baseline_start: datetime | None = None
    baseline_end: datetime | None = None

    @model_validator(mode="after")
    def _baseline(self):
        end = parse_ts(self.baseline_end or self.window_start)
        start = parse_ts(self.baseline_start) if self.baseline_start else end - BASELINE_SPAN
        if end < start:
            raise ValueError("baseline_end precedes baseline_start")
        object.__setattr__(self, "baseline_start", start)
        object.__setattr__(self, "baseline_end", end)
        return self


@runtime_checkable
class Probe(Protocol):
    name: str
    version: str
    failure_classes: frozenset[FailureClass]
    cost: int
    Params: type[BaseModel]

    def applicable(self, ctx: InvestigationContext) -> bool: ...
    def run(self, params: BaseModel, tools: ReadOnlyTools) -> list[EvidenceDraft]: ...


class ProbeError(Exception):
    pass


REGISTRY: dict[str, Probe] = {}


def register(probe: Probe) -> Probe:
    if probe.name in REGISTRY:
        raise ValueError(f"probe {probe.name!r} already registered")
    if not 1 <= probe.cost <= 5:
        raise ValueError("cost must be 1..5")
    REGISTRY[probe.name] = probe
    return probe


def default_window(ctx: InvestigationContext, before: timedelta, after: timedelta = timedelta(0)):
    return ctx.onset - before, ctx.onset + after


def draft_from(
    probe: Probe, params: ProbeParams, f: Fetched, kind: EvidenceKind, *,
    content: str | None = None, observability: Observability | None = None,
    entities: list[str] | None = None, event_times: list[datetime] | None = None,
    window: tuple[datetime, datetime] | None = None, retrieved_at: datetime | None = None,
) -> EvidenceDraft:
    """Build a draft from masked adapter output. ``content`` may override the default rendering
    but must itself be derived only from ``f.records`` (already masked)."""
    ws, we = window or (params.window_start, params.window_end)
    times = event_times
    if times is None:
        times = []
        for r in f.records:
            for k in ("ts", "start_ts"):
                if k in r:
                    times.append(parse_ts(r[k]))
                    break
    return EvidenceDraft(
        run_id=params.run_id, kind=kind, probe=f"{probe.name}@{probe.version}", tool=f.tool,
        request=dict(f.request), source_uri=f.source_uri,
        retrieved_at=retrieved_at or datetime.now(timezone.utc), window_start=ws, window_end=we,
        event_times=sorted(times), observability=observability or f.observability,
        content=content if content is not None else f.content, raw_sha256=f.raw_sha256 or "0" * 64,
        truncated=f.truncated, redaction_count=f.redaction_count,
        entities=sorted(set(entities if entities is not None else params.entities())),
        author_asserted=f.author_asserted, injection_flags=list(f.injection_flags),
    )


def run_probe(probe: Probe, params: BaseModel, tools: ReadOnlyTools, store: EvidenceStore,
              ctx: InvestigationContext | None = None) -> list[Evidence]:
    """Validate, run, and append drafts to the store. Entities must be in the inventory."""
    if not isinstance(params, probe.Params):
        raise ProbeError(f"{probe.name}: params must be {probe.Params.__name__}")
    if ctx is not None:
        if params.run_id != ctx.run_id:  # type: ignore[attr-defined]
            raise ProbeError("params.run_id does not match the investigation run")
        if ctx.inventory is not None:
            unknown = [e for e in params.entities() if e not in ctx.inventory]  # type: ignore[attr-defined]
            if unknown:
                raise ProbeError(f"{probe.name}: entities not in inventory: {unknown}")
        if not probe.applicable(ctx):
            raise ProbeError(f"{probe.name} is not applicable to this context")
    return [store.append(d) for d in probe.run(params, tools)]


def merge_fetched(parts: list[Fetched], request: dict[str, Any], records: list[dict[str, Any]] | None = None) -> Fetched:
    """Combine several fetches of one probe into one provenance record (worst observability wins)."""
    import dataclasses
    import hashlib

    first = parts[0]
    if any(p.observability is Observability.NOT_OBSERVABLE for p in parts):
        obs = Observability.NOT_OBSERVABLE
    elif any(p.observability is Observability.FOUND for p in parts):
        obs = Observability.FOUND
    else:
        obs = Observability.NOT_FOUND
    reasons = [p.reason for p in parts if p.reason]
    return dataclasses.replace(
        first, request=request, records=records if records is not None else [r for p in parts for r in p.records],
        observability=obs, reason="; ".join(reasons) or None,
        raw_sha256=hashlib.sha256("".join(p.raw_sha256 for p in parts).encode()).hexdigest(),
        redaction_count=sum(p.redaction_count for p in parts),
        injection_flags=sorted({f for p in parts for f in p.injection_flags}),
        author_asserted=any(p.author_asserted for p in parts), truncated=any(p.truncated for p in parts))


def one_line(value: object) -> str:
    """A source value inside a text line. A line break in it must not start a line of its own: every line is a record."""
    text = value if isinstance(value, str) else canonical(value) if isinstance(value, (dict, list)) else str(value)
    return re.sub(r"[\x00-\x1f\x85\u2028\u2029]", lambda m: json.dumps(m.group())[1:-1], text)


def lines(*parts: str) -> str:
    return "\n".join(p for p in parts if p)


__all__ = ["InvestigationContext", "ProbeParams", "Probe", "ProbeError", "REGISTRY", "register",
           "draft_from", "merge_fetched", "run_probe", "default_window", "lines", "one_line", "canonical", "iso"]
