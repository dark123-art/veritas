"""Read-only admin-activity audit log adapter (who changed what, when)."""
from __future__ import annotations

from ._base import BackedTool, Fetched, in_window, mentions, parse_ts


class AuditAdapter(BackedTool):
    name = "audit"
    allowed_ops = frozenset({"query"})
    source = "audit"

    def _execute(self, op: str, params: dict) -> Fetched:
        start, end = params.get("start"), params.get("end")
        method, entity = params.get("method_contains"), params.get("entity")

        def select(rows):
            for r in sorted(rows, key=lambda r: parse_ts(r["ts"])):
                if (in_window(r["ts"], start, end)
                        and (method is None or method.lower() in str(r.get("method", "")).lower())
                        and mentions(r, entity)):
                    yield r

        return self._fetch(op, params, select, limit=int(params.get("limit", 200)), newest=True)
