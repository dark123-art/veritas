"""Data-quality probes: volume_vs_baseline."""
from __future__ import annotations

import statistics

from ..models import EvidenceDraft, EvidenceKind, FailureClass, Observability
from ..tools.adapters._base import Fetched, canonical, iso, parse_ts
from ..tools.readonly import ReadOnlyTools
from .base import BaselineParams, draft_from, merge_fetched, one_line, register

Z_THRESHOLD = 3.0
MAX_NAMES = 20  # metric names listed when the requested metric has no points
MAX_COMPARED = 5  # metrics compared when the requested one does not exist
MIN_REL_STD = 0.05  # std floor as a fraction of the mean, so flat baselines don't give infinite z


class VolumeVsBaselineParams(BaselineParams):
    """A metric of ``entity`` (a table or pipeline) in the window, compared with an earlier baseline."""

    metric: str = "rows_loaded"


def _recorded(f: Fetched) -> str:
    """The metric names that do exist for the entity (masked records in, so masked names out)."""
    names = sorted({one_line(r.get("metric")) for r in f.records})
    if not names:
        return "no metrics are recorded for this entity in either window"
    more = f" and {len(names) - MAX_NAMES} more" if len(names) > MAX_NAMES else ""
    part = " (partial list)" if f.truncated else ""
    return f"metrics recorded for this entity: {', '.join(n[:80] for n in names[:MAX_NAMES])}{more}{part}"


def _compare(params: VolumeVsBaselineParams, metric: str, base: list[dict], cur: list[dict]) -> list[str]:
    bv, cv = [float(r["value"]) for r in base], [float(r["value"]) for r in cur]
    mean, cmean = statistics.fmean(bv), statistics.fmean(cv)
    std = max(statistics.pstdev(bv), MIN_REL_STD * abs(mean)) or 1.0
    z = (cmean - mean) / std
    verdict = "anomalous_low" if z <= -Z_THRESHOLD else "anomalous_high" if z >= Z_THRESHOLD else "within_baseline"
    summary = {"baseline_points": len(bv), "baseline_mean": round(mean, 2), "baseline_stddev": round(std, 2),
               "incident_points": len(cv), "incident_mean": round(cmean, 2),
               "ratio": round(cmean / mean, 2) if mean else None, "zscore": round(z, 2), "verdict": verdict}
    return [f"volume_vs_baseline metric={one_line(metric)} entity={params.entity} "
            f"baseline={iso(params.baseline_start)}..{iso(params.baseline_end)} "
            f"incident={iso(params.window_start)}..{iso(params.window_end)}",
            f"summary: {canonical(summary)}",
            *[f"point: {canonical({k: r[k] for k in ('ts', 'value') if k in r})}" for r in cur]]


class VolumeVsBaseline:
    name, version, cost = "volume_vs_baseline", "2", 2
    evidence_phrases = ('row count', 'volume', 'baseline comparison')  # wording of a "missing evidence" item this probe satisfies
    failure_classes = frozenset({FailureClass.DATA_QUALITY, FailureClass.SQL_TRANSFORM, FailureClass.PIPELINE})
    Params = VolumeVsBaselineParams

    def applicable(self, ctx) -> bool:
        return True

    def run(self, params: VolumeVsBaselineParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        def series(metric: str | None) -> tuple[Fetched, Fetched]:
            kw = dict(metric=metric, entity=params.entity)
            return (tools.call("metrics", "series", start=params.baseline_start, end=params.baseline_end, **kw),
                    tools.call("metrics", "series", start=params.window_start, end=params.window_end, **kw))

        base, cur = series(params.metric)
        merged = merge_fetched([base, cur], {"baseline": base.request, "incident": cur.request})
        head = f"volume_vs_baseline metric={one_line(params.metric)} entity={params.entity}"
        if Observability.NOT_OBSERVABLE in (base.observability, cur.observability):
            return [draft_from(self, params, merged, EvidenceKind.METRIC,
                               content=f"NOT OBSERVABLE: {head}: {merged.reason}")]
        note = []
        if not base.records and not cur.records:  # metric names differ between systems: compare the ones that exist
            base, cur = series(None)
            merged = merge_fetched([base, cur], {"baseline": base.request, "incident": cur.request})
            note = [f"no metric named {one_line(params.metric)} is recorded for {params.entity}; comparing every recorded metric"]
        both = sorted({str(r.get("metric")) for r in base.records} & {str(r.get("metric")) for r in cur.records})
        if not both:
            seen = tools.call("metrics", "series", metric=None, entity=params.entity,
                              start=min(params.baseline_start, params.window_start),
                              end=max(params.baseline_end, params.window_end))
            merged = merge_fetched([base, cur, seen], {**merged.request, "recorded_metrics": seen.request},
                                   records=merged.records)
            return [draft_from(self, params, merged, EvidenceKind.METRIC, observability=Observability.NOT_FOUND, event_times=[],
                               content=f"NOT FOUND: {head}: baseline_points={len(base.records)} "
                                       f"incident_points={len(cur.records)}\n{_recorded(seen)}")]
        body = list(note)
        for name in both[:MAX_COMPARED]:
            rows = [r for r in cur.records if str(r.get("metric")) == name]
            body += _compare(params, name, [r for r in base.records if str(r.get("metric")) == name], rows)
        if len(both) > MAX_COMPARED:
            body.append(f"not compared: {', '.join(one_line(n)[:80] for n in both[MAX_COMPARED:MAX_COMPARED + MAX_NAMES])}")
        return [draft_from(self, params, merged, EvidenceKind.METRIC, content="\n".join(body),
                           event_times=[parse_ts(r["ts"]) for r in cur.records])]


register(VolumeVsBaseline())
