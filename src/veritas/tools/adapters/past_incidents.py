"""Read-only past-incident search. Postmortems are human-written, hence author_asserted."""
from __future__ import annotations

from ._base import BackedTool, Fetched, canonical


class PastIncidentsAdapter(BackedTool):
    name = "past_incidents"
    allowed_ops = frozenset({"search"})
    source = "past_incidents"
    author_asserted = True

    def _execute(self, op: str, params: dict) -> Fetched:
        terms = [t.lower() for t in params.get("terms", []) if t]
        limit = int(params.get("limit", 5))

        def select(rows):
            scored = []
            for r in rows:
                text = canonical(r).lower()
                score = sum(t in text for t in terms)
                if score:
                    scored.append((-score, r.get("ts", ""), r))
            return [r for _, _, r in sorted(scored, key=lambda x: (x[0], x[1]))]

        return self._fetch(op, params, select, limit=limit)
