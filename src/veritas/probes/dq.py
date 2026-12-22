"""Data-quality probes: volume_vs_baseline."""
from __future__ import annotations

import statistics
from datetime import datetime

from ..models import EvidenceDraft, EvidenceKind, FailureClass, Observability
from ..tools.adapters._base import Fetched, canonical, iso, parse_ts
from ..tools.readonly import ReadOnlyTools
from .base import ProbeParams, draft_from, merge_fetched, register

Z_THRESHOLD = 3.0
MAX_NAMES = 20  # metric names listed when the requested metric has no points
MIN_REL_STD = 0.05  # std floor as a fraction of the mean, so flat baselines don't give infinite z


class VolumeVsBaselineParams(ProbeParams):
    """Incident window = [window_start, window_end]; ``entity`` is the table/pipeline."""

    baseline_start: datetime
    baseline_end: datetime
    metric: str = "rows_loaded"


def _recorded(f: Fetched) -> str:
    """The metric names that do exist for the entity (masked records in, so masked names out)."""
    names = sorted({str(r.get("metric")) for r in f.records})
    if not names:
        return "no metrics are recorded for this entity in either window"
    more = f" and {len(names) - MAX_NAMES} more" if len(names) > MAX_NAMES else ""
    part = " (partial list)" if f.truncated else ""
    return f"metrics recorded for this entity: {', '.join(n[:80] for n in names[:MAX_NAMES])}{more}{part}"


class VolumeVsBaseline:
    name, version, cost = "volume_vs_baseline", "1", 2
    evidence_phrases = ('row count', 'volume', 'baseline comparison')  # wording of a "missing evidence" item this probe satisfies
    failure_classes = frozenset({FailureClass.DATA_QUALITY, FailureClass.SQL_TRANSFORM, FailureClass.PIPELINE})
    Params = VolumeVsBaselineParams

    def applicable(self, ctx) -> bool:
        return True

    def run(self, params: VolumeVsBaselineParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        kw = dict(metric=params.metric, entity=params.entity)
        base = tools.call("metrics", "series", start=params.baseline_start, end=params.baseline_end, **kw)
        cur = tools.call("metrics", "series", start=params.window_start, end=params.window_end, **kw)
        merged = merge_fetched([base, cur], {"baseline": base.request, "incident": cur.request})
        head = f"volume_vs_baseline metric={params.metric} entity={params.entity}"
        if Observability.NOT_OBSERVABLE in (base.observability, cur.observability):
            return [draft_from(self, params, merged, EvidenceKind.METRIC,
                               content=f"NOT OBSERVABLE: {head}: {merged.reason}")]
        if not base.records or not cur.records:
            seen = tools.call("metrics", "series", metric=None, entity=params.entity,
                              start=min(params.baseline_start, params.window_start),
                              end=max(params.baseline_end, params.window_end))
            merged = merge_fetched([base, cur, seen], {**merged.request, "recorded_metrics": seen.request},
                                   records=merged.records)
            return [draft_from(self, params, merged, EvidenceKind.METRIC, observability=Observability.NOT_FOUND,
                               content=f"NOT FOUND: {head}: baseline_points={len(base.records)} "
                                       f"incident_points={len(cur.records)}\n{_recorded(seen)}")]
        bv = [float(r["value"]) for r in base.records]
        cv = [float(r["value"]) for r in cur.records]
        mean, cmean = statistics.fmean(bv), statistics.fmean(cv)
        std = max(statistics.pstdev(bv), MIN_REL_STD * abs(mean)) or 1.0
        z = (cmean - mean) / std
        verdict = "anomalous_low" if z <= -Z_THRESHOLD else "anomalous_high" if z >= Z_THRESHOLD else "within_baseline"
        summary = {"baseline_points": len(bv), "baseline_mean": round(mean, 2), "baseline_stddev": round(std, 2),
                   "incident_points": len(cv), "incident_mean": round(cmean, 2),
                   "ratio": round(cmean / mean, 2) if mean else None, "zscore": round(z, 2), "verdict": verdict}
        body = [f"{head} baseline={iso(params.baseline_start)}..{iso(params.baseline_end)} "
                f"incident={iso(params.window_start)}..{iso(params.window_end)}",
                f"summary: {canonical(summary)}"]
        body += [f"point: {canonical({k: r[k] for k in ('ts', 'value') if k in r})}" for r in cur.records]
        return [draft_from(self, params, merged, EvidenceKind.METRIC, content="\n".join(body),
                           event_times=[parse_ts(r["ts"]) for r in cur.records])]


register(VolumeVsBaseline())
