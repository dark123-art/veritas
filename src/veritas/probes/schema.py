"""Schema/contract probes: schema_diff (snapshot now vs last-good)."""
from __future__ import annotations

from datetime import datetime

from pydantic import model_validator

from ..models import EvidenceDraft, EvidenceKind, FailureClass, Observability
from ..tools.adapters._base import iso, parse_ts
from ..tools.adapters.config_snapshot import diff_data
from ..tools.readonly import ReadOnlyTools
from .base import ProbeParams, draft_from, merge_fetched, one_line, register


class SchemaDiffParams(ProbeParams):
    """``entity`` is the table/schema name; compares its snapshot at ``last_good`` with the one at window_end."""

    last_good: datetime | None = None  # default: window_start

    @model_validator(mode="after")
    def _last_good(self):
        object.__setattr__(self, "last_good", parse_ts(self.last_good or self.window_start))
        return self


class SchemaDiff:
    name, version, cost = "schema_diff", "1", 2
    evidence_phrases = ('schema diff', 'schema change', 'schema snapshot', 'schema history')  # wording of a "missing evidence" item this probe satisfies
    failure_classes = frozenset({FailureClass.SCHEMA_CONTRACT, FailureClass.SQL_TRANSFORM})
    Params = SchemaDiffParams

    def applicable(self, ctx) -> bool:
        return True

    def records_exist(self, entity: str, at: datetime, tools: ReadOnlyTools) -> bool:
        """Whether there is anything to compare for this component. True as well if the source cannot be read, so that
        running the check then says so."""
        return tools.call("config", "get_at", name=entity, at=at).observability is not Observability.NOT_FOUND

    def run(self, params: SchemaDiffParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        before = tools.call("config", "get_at", name=params.entity, at=params.last_good)
        after = tools.call("config", "get_at", name=params.entity, at=params.window_end)
        req = {"before": before.request, "after": after.request}
        merged = merge_fetched([before, after], req)
        head = f"schema_diff {params.entity} last_good={iso(params.last_good)} now={iso(params.window_end)}"
        missing = [w for w, f in (("last-good", before), ("current", after)) if not f.records]
        if missing or Observability.NOT_OBSERVABLE in (before.observability, after.observability):
            why = merged.reason or f"no {' or '.join(missing)} schema snapshot for {params.entity}"
            return [draft_from(self, params, merged, EvidenceKind.SCHEMA, observability=Observability.NOT_OBSERVABLE,
                               content=f"NOT OBSERVABLE: {head}: {why}")]
        b, a = before.records[0], after.records[0]
        d = diff_data(b["data"], a["data"])
        if not d:
            return [draft_from(self, params, merged, EvidenceKind.SCHEMA, observability=Observability.NOT_FOUND,
                               content=f"NOT FOUND: {head}: no schema differences (snapshots {b['ts']} and {a['ts']})",
                               event_times=[])]
        body = [head, f"snapshots: before={b['ts']} after={a['ts']}"]
        for x in d:
            body.append(f"{one_line(x['path'])}: {one_line(x['before'])} -> {one_line(x['after'])} ({x['change']})")
        return [draft_from(self, params, merged, EvidenceKind.SCHEMA, content="\n".join(body),
                           event_times=[parse_ts(a["ts"])])]


register(SchemaDiff())
