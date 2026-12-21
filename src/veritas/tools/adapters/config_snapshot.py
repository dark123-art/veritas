"""Read-only config/schema snapshot adapter.

Snapshot record: ``{ts, kind: "schema"|"config", name, data: {...}}``. ``get_at`` returns the
latest snapshot at or before a time; ``changes`` returns key-level diffs between consecutive
snapshots of each name inside a window.
"""
from __future__ import annotations

from typing import Any

from ._base import BackedTool, Fetched, in_window, parse_ts


def flatten(data: Any, prefix: str = "") -> dict[str, Any]:
    if isinstance(data, dict):
        out: dict[str, Any] = {}
        for k, v in data.items():
            out.update(flatten(v, f"{prefix}.{k}" if prefix else str(k)))
        return out
    return {prefix: data}


def diff_data(before: Any, after: Any) -> list[dict[str, Any]]:
    a, b = flatten(before), flatten(after)
    out = []
    for key in sorted(set(a) | set(b)):
        if a.get(key, _MISSING) != b.get(key, _MISSING):
            out.append({"path": key,
                        "before": a.get(key, None) if key in a else None,
                        "after": b.get(key, None) if key in b else None,
                        "change": "added" if key not in a else "removed" if key not in b else "changed"})
    return out


_MISSING = object()


class ConfigSnapshotAdapter(BackedTool):
    name = "config"
    allowed_ops = frozenset({"get_at", "changes"})
    source = "config_snapshots"

    def _execute(self, op: str, params: dict) -> Fetched:
        if op == "get_at":
            name, at = params["name"], params["at"]

            def select(rows):
                cands = [r for r in rows if r["name"] == name and in_window(r["ts"], None, at)]
                return sorted(cands, key=lambda r: parse_ts(r["ts"]))[-1:]

            return self._fetch(op, params, select, limit=1)

        start, end, kind = params.get("start"), params.get("end"), params.get("kind")

        def select_changes(rows):
            by_name: dict[str, list[dict]] = {}
            for r in sorted(rows, key=lambda r: parse_ts(r["ts"])):
                if kind is None or r.get("kind") == kind:
                    by_name.setdefault(r["name"], []).append(r)
            for name, snaps in sorted(by_name.items()):
                for prev, cur in zip(snaps, snaps[1:]):
                    if in_window(cur["ts"], start, end):
                        d = diff_data(prev["data"], cur["data"])
                        if d:
                            yield {"ts": cur["ts"], "name": name, "kind": cur.get("kind"),
                                   "previous_ts": prev["ts"], "diff": d}

        return self._fetch(op, params, select_changes, limit=int(params.get("limit", 100)))
