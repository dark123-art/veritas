"""Read-only metrics adapter (Cloud Monitoring shape): time series points for a metric/entity."""
from __future__ import annotations

from ._base import BackedTool, Fetched, in_window, parse_ts


class MetricsAdapter(BackedTool):
    name = "metrics"
    allowed_ops = frozenset({"series"})
    source = "metrics"

    # ``metric`` is required; an explicit None matches every metric (as ``entity`` None matches every entity)
    def _execute(self, op: str, params: dict) -> Fetched:
        metric, entity = params["metric"], params.get("entity")
        start, end = params.get("start"), params.get("end")

        def select(rows):
            for r in sorted(rows, key=lambda r: parse_ts(r["ts"])):
                if ((metric is None or r.get("metric") == metric) and (entity is None or r.get("entity") == entity)
                        and in_window(r["ts"], start, end)):
                    yield r

        return self._fetch(op, params, select, limit=int(params.get("limit", 1000)))
