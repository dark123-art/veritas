"""Read-only log adapter (Cloud Logging shape): time-window / severity / entity filters only."""
from __future__ import annotations

from datetime import datetime

from ._base import BackedTool, Fetched, in_window, mentions, parse_ts

SEVERITY = {"DEBUG": 0, "INFO": 1, "NOTICE": 2, "WARNING": 3, "ERROR": 4, "CRITICAL": 5, "ALERT": 6, "EMERGENCY": 7}


class LogsAdapter(BackedTool):
    name = "logs"
    allowed_ops = frozenset({"query"})
    source = "logs"

    def _execute(self, op: str, params: dict) -> Fetched:
        start, end = params.get("start"), params.get("end")
        floor = SEVERITY[str(params.get("min_severity", "ERROR")).upper()]
        entity, contains = params.get("entity"), params.get("contains")

        def select(rows):
            for r in sorted(rows, key=lambda r: parse_ts(r["ts"])):
                if (in_window(r["ts"], start, end)
                        and SEVERITY.get(str(r.get("severity", "DEBUG")).upper(), 0) >= floor
                        and mentions(r, entity) and mentions(r, contains)):
                    yield r

        return self._fetch(op, params, select, limit=int(params.get("limit", 500)))
