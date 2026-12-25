"""Cross-cutting probes: change_timeline, error_cluster, run_history, lineage."""
from __future__ import annotations

import dataclasses
import re
import statistics
from datetime import datetime

from pydantic import Field

from ..models import EvidenceDraft, EvidenceKind, FailureClass, Observability
from ..tools.adapters._base import Fetched, canonical, iso, parse_ts
from ..tools.adapters.logs import SEVERITY
from ..tools.readonly import ReadOnlyTools
from .base import BaselineParams, ProbeParams, draft_from, merge_fetched, register

ALL = frozenset(FailureClass)


class ChangeTimelineParams(ProbeParams):
    """Every audit event, commit and configuration change in the window, for all components."""


class ChangeTimeline:
    name, version, cost = "change_timeline", "1", 2
    evidence_phrases = ('change timeline', 'change history', 'deployment history', 'deploy history', 'recent changes', 'audit change')  # wording of a "missing evidence" item this probe satisfies
    failure_classes = ALL - {FailureClass.UNKNOWN}
    Params = ChangeTimelineParams

    def applicable(self, ctx) -> bool:
        return True

    def run(self, params: ChangeTimelineParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        w = dict(start=params.window_start, end=params.window_end)
        audit = tools.call("audit", "query", **w)
        git = tools.call("git", "log", **w)
        cfg = tools.call("config", "changes", **w)
        return [
            draft_from(self, params, audit, EvidenceKind.AUDIT_EVENT),
            draft_from(self, params, git, EvidenceKind.CHANGE),
            draft_from(self, params, cfg, EvidenceKind.CONFIG,
                       event_times=[parse_ts(r["ts"]) for r in cfg.records]),
        ]


# --- error_cluster -----------------------------------------------------------------------
_NORMALIZERS = [
    (re.compile(r"«[^»]*»"), "<M>"),
    (re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.I), "<ID>"),
    (re.compile(r"\b0x[0-9a-f]+\b", re.I), "<HEX>"),
    (re.compile(r"(['\"`])(?:(?!\1).)*\1"), "<S>"),
    (re.compile(r"\b\d+(?:\.\d+)?\b"), "<N>"),
]


MAX_RESOURCES = 5  # components named per log cluster


def template_of(message: str) -> str:
    t = message
    for rx, repl in _NORMALIZERS:
        t = rx.sub(repl, t)
    return re.sub(r"\s+", " ", t).strip()


def cluster(records: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in records:
        msg = str(r.get("message", ""))
        c = out.setdefault(template_of(msg), {"count": 0, "first": r["ts"], "last": r["ts"], "example": msg[:300], "severity": "",
                                          "resources": set()})
        c["count"] += 1
        c["severity"] = max(c["severity"], str(r.get("severity", "")).upper(), key=lambda s: SEVERITY.get(s, -1))
        if r.get("resource"):
            c["resources"].add(str(r["resource"])[:120])
        c["first"] = min(c["first"], r["ts"], key=parse_ts)
        c["last"] = max(c["last"], r["ts"], key=parse_ts)
    return out


def below_threshold(f: Fetched, min_severity: str) -> str:
    """Counts only (no message text) of the entries the severity filter left out."""
    if f.observability is Observability.NOT_OBSERVABLE:
        return ""
    counts: dict[str, int] = {}
    for r in f.records:
        s = str(r.get("severity", "DEBUG")).upper()
        s = s if s in SEVERITY else "OTHER"
        counts[s] = counts.get(s, 0) + 1
    if not counts:
        return "no log entries at any severity in this window"
    shown = ", ".join(f"{s}={counts[s]}" for s in sorted(counts, key=lambda s: -SEVERITY.get(s, -1)))
    part = " (first entries only)" if f.truncated else ""
    return f"entries below {min_severity.upper()} in this window: {shown}{part}; a lower min_severity shows them"


class ErrorClusterParams(BaselineParams):
    """Log entries in the window, grouped by message, compared with an earlier baseline. Covers every component, not only
    ``entity``; each group lists the components it came from."""

    min_severity: str = "WARNING"  # causes are often logged as warnings before anything fails
    top: int = Field(default=10, ge=1, le=50)


class ErrorCluster:
    name, version, cost = "error_cluster", "2", 2
    evidence_phrases = ('error log', 'error cluster', 'log cluster', 'recent errors')  # wording of a "missing evidence" item this probe satisfies
    failure_classes = ALL - {FailureClass.UNKNOWN}
    Params = ErrorClusterParams

    def applicable(self, ctx) -> bool:
        return True

    def run(self, params: ErrorClusterParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        sev = params.min_severity
        inc = tools.call("logs", "query", start=params.window_start, end=params.window_end, min_severity=sev)
        base = tools.call("logs", "query", start=params.baseline_start, end=params.baseline_end, min_severity=sev)
        req = {"incident": inc.request, "baseline": base.request}
        merged = merge_fetched([inc, base], req, records=inc.records)
        if inc.observability is not Observability.FOUND:
            content = inc.content
            if inc.observability is Observability.NOT_FOUND:
                rest = tools.call("logs", "query", start=params.window_start, end=params.window_end,
                                  min_severity="DEBUG")
                # only counts are shown, so flags raised by message text that is not shown do not apply here
                merged = merge_fetched([inc, base, dataclasses.replace(rest, injection_flags=[], redaction_count=0)],
                                       {**req, "below_threshold": rest.request}, records=inc.records)
                content = "\n".join(p for p in (content, below_threshold(rest, sev)) if p)
            return [draft_from(self, params, merged, EvidenceKind.LOG, observability=inc.observability,
                               content=content)]
        base_clusters = cluster(base.records) if base.observability is Observability.FOUND else {}
        base_known = base.observability is not Observability.NOT_OBSERVABLE
        # what is new comes first, then the most severe, so frequent old noise cannot push it off the list
        rows = sorted(cluster(inc.records).items(), key=lambda kv: (
            base_known and kv[0] in base_clusters, -SEVERITY.get(kv[1]["severity"], -1), -kv[1]["count"], kv[0]))
        shown, left = rows[: params.top], len(rows) - params.top
        out = [f"log clusters {iso(params.window_start)}..{iso(params.window_end)} severity>={sev}"]
        for tpl, c in shown:
            new = (tpl not in base_clusters) if base_known else "unknown"
            out.append(canonical({"template": tpl, "example": c["example"], "severity": c["severity"], "count": c["count"], "first_seen": c["first"],
                                  "last_seen": c["last"], "baseline_count": base_clusters.get(tpl, {}).get("count", 0),
                                  "new_vs_baseline": new, "resources": sorted(c["resources"])[:MAX_RESOURCES]}))
        if left > 0:
            out.append(f"{left} more groups are not shown")
        if not base_known:
            out.append(f"baseline NOT OBSERVABLE: {base.reason}")
        return [draft_from(self, params, merged, EvidenceKind.LOG, content="\n".join(out))]


# --- run_history -------------------------------------------------------------------------
class RunHistoryParams(ProbeParams):
    """The latest runs of ``entity`` (a job or pipeline) up to window_end: status, duration, rows."""

    limit: int = Field(default=10, ge=1, le=100)


class RunHistory:
    name, version, cost = "run_history", "1", 1
    evidence_phrases = ('run history', 'run status', 'previous runs', 'run durations')  # wording of a "missing evidence" item this probe satisfies
    failure_classes = frozenset({FailureClass.PIPELINE, FailureClass.SCHEMA_CONTRACT, FailureClass.SQL_TRANSFORM,
                                 FailureClass.AUTH_CONNECTIVITY, FailureClass.DATA_QUALITY})
    Params = RunHistoryParams

    def applicable(self, ctx) -> bool:
        return True

    def run(self, params: RunHistoryParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        f = tools.call("runs", "history", pipeline=params.entity, end=params.window_end, limit=params.limit)
        content = f.content
        if f.observability is Observability.FOUND:
            runs = f.records
            failed = [r for r in runs if str(r.get("status", "")).lower() != "success"]
            ok = [r for r in runs if str(r.get("status", "")).lower() == "success"]
            durs = [float(r["duration_s"]) for r in runs if r.get("duration_s") is not None]
            summary = {"runs": len(runs), "failed": len(failed),
                       "first_failed_start_ts": failed[0]["start_ts"] if failed else None,
                       "last_success_start_ts": ok[-1]["start_ts"] if ok else None,
                       "median_duration_s": statistics.median(durs) if durs else None}
            content = f"{f.content}\nsummary: {canonical(summary)}"
        return [draft_from(self, params, f, EvidenceKind.JOB_STATE, content=content)]


# --- lineage -----------------------------------------------------------------------------
class LineageParams(ProbeParams):
    """What ``entity`` reads from and what depends on it."""

    depth: int = Field(default=3, ge=1, le=6)


class Lineage:
    name, version, cost = "lineage", "1", 1
    evidence_phrases = ('lineage', 'dependency graph', 'downstream consumers', 'upstream dependencies')  # wording of a "missing evidence" item this probe satisfies
    failure_classes = ALL - {FailureClass.UNKNOWN}
    Params = LineageParams

    def applicable(self, ctx) -> bool:
        return True

    def run(self, params: LineageParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        outs = []
        for op in ("upstream", "downstream"):
            f = tools.call("lineage", op, entity=params.entity, depth=params.depth)
            nodes = [r["entity"] for r in f.records]
            body = f.content if f.records or f.observability is Observability.NOT_OBSERVABLE else \
                f"NOT FOUND: {params.entity} has no {op} lineage"
            outs.append(draft_from(self, params, f, EvidenceKind.SIGNAL, content=f"{op} of {params.entity}:\n{body}"
                                   if f.records else body, entities=[params.entity, *nodes], event_times=[]))
        return outs


for _p in (ChangeTimeline(), ErrorCluster(), RunHistory(), Lineage()):
    register(_p)
