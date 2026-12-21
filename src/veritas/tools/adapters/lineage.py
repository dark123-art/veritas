"""Read-only lineage adapter. Source doc: ``{"edges": [{"src": ..., "dst": ...}]}``."""
from __future__ import annotations

from ._base import BackedTool, Fetched


class LineageAdapter(BackedTool):
    name = "lineage"
    allowed_ops = frozenset({"upstream", "downstream"})
    source = "lineage"

    def _execute(self, op: str, params: dict) -> Fetched:
        entity, depth = params["entity"], int(params.get("depth", 3))
        up = op == "upstream"

        def select(doc):
            edges = doc.get("edges", [])
            seen, frontier, out = {entity}, [entity], []
            for d in range(1, depth + 1):
                nxt = []
                for node in frontier:
                    for e in edges:
                        a, b = (e["dst"], e["src"]) if up else (e["src"], e["dst"])
                        if a == node and b not in seen:
                            seen.add(b)
                            nxt.append(b)
                            out.append({"entity": b, "depth": d, "direction": op, "via": node,
                                        **({"kind": e["kind"]} if "kind" in e else {})})
                frontier = nxt
            return out

        return self._fetch(op, params, select, limit=500)
