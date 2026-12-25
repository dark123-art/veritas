"""Read-only git history adapter. Serves recorded commit metadata; never invokes the git binary.

Commit messages are human-written, so everything from here is ``author_asserted``: it shows
*that a change happened*, not that it caused anything.
"""
from __future__ import annotations

from ._base import BackedTool, Fetched, in_window, mentions, parse_ts


class GitAdapter(BackedTool):
    name = "git"
    allowed_ops = frozenset({"log", "inspect"})
    source = "git_history"
    author_asserted = True

    def _execute(self, op: str, params: dict) -> Fetched:
        if op == "inspect":
            sha = str(params["sha"])
            return self._fetch(op, params, lambda rows: (r for r in rows if r["sha"].startswith(sha)), limit=1)
        start, end, path = params.get("start"), params.get("end"), params.get("path")

        def select(rows):
            for r in sorted(rows, key=lambda r: parse_ts(r["ts"])):
                if in_window(r["ts"], start, end) and (
                        path is None or any(path in f.get("path", "") for f in r.get("files", []))):
                    yield r

        return self._fetch(op, params, select, limit=int(params.get("limit", 100)), newest=True)
