"""Read-only orchestrator (Composer/Airflow shape) adapter: run history only."""
from __future__ import annotations

from ._base import BackedTool, Fetched, in_window, parse_ts


class RunsAdapter(BackedTool):
    name = "runs"
    allowed_ops = frozenset({"history"})
    source = "runs"

    def _execute(self, op: str, params: dict) -> Fetched:
        pipeline, n = params["pipeline"], int(params.get("limit", 20))
        end = params.get("end")

        def select(rows):
            mine = [r for r in rows if r.get("pipeline") == pipeline and in_window(r["start_ts"], None, end)]
            mine.sort(key=lambda r: parse_ts(r["start_ts"]))
            return mine[-n:]  # the last N runs, oldest first

        return self._fetch(op, params, select, limit=n)
