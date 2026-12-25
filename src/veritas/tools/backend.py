"""Backend interface: where adapters get raw records from.

Adapters never touch storage directly; they ask a ``Backend`` for a named *source*. The
file-backed implementation serves a scenario directory (fixtures); a live implementation
(Cloud Logging, Cloud Monitoring, ...) would satisfy the same protocol. Backends are read-only
by construction: the protocol has no write method and ``FileBackend`` only opens files for reading.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

# source name -> file name. A fixed table: callers never choose a path, so no traversal.
SOURCE_FILES: dict[str, str] = {
    "alert": "alert.json",
    "logs": "logs.jsonl",
    "metrics": "metrics.jsonl",
    "git_history": "git_history.jsonl",
    "config_snapshots": "config_snapshots.jsonl",
    "lineage": "lineage.json",
    "past_incidents": "past_incidents.jsonl",
    "runs": "runs.jsonl",
    "audit": "audit.jsonl",
}
UNAVAILABLE_FILE = "unavailable.json"


class SourceUnavailable(Exception):
    """The source could not be read (denied, expired, not configured). Maps to NOT_OBSERVABLE."""


@runtime_checkable
class Backend(Protocol):
    def read(self, source: str) -> Any:
        """Return the source's records (list[dict]) or document (dict). Raise SourceUnavailable
        if it cannot be observed. An empty list means 'fully queried, nothing there'."""
        ...

    def uri(self, source: str) -> str: ...


class FileBackend:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise FileNotFoundError(f"scenario directory not found: {self.root}")
        marker = self.root / UNAVAILABLE_FILE
        self._unavailable: dict[str, str] = (
            json.loads(marker.read_text(encoding="utf-8-sig")) if marker.is_file() else {}
        )
        self.unreadable: dict[str, int] = {}  # source -> lines that are not a JSON object

    def uri(self, source: str) -> str:
        return f"file://{self.root.name}/{SOURCE_FILES.get(source, source)}"

    def read(self, source: str) -> Any:
        if source not in SOURCE_FILES:
            raise KeyError(f"unknown source {source!r}; known: {sorted(SOURCE_FILES)}")
        if source in self._unavailable:
            raise SourceUnavailable(self._unavailable[source])
        path = (self.root / SOURCE_FILES[source]).resolve()
        if path.parent != self.root:  # defence in depth; the table already prevents this
            raise SourceUnavailable("path escapes scenario root")
        if not path.is_file():
            raise SourceUnavailable(f"source {source!r} is not configured")
        try:
            text = path.read_text(encoding="utf-8-sig")  # -sig: Windows editors may add a BOM
            if path.suffix == ".jsonl":
                return self._records(source, text)
            return json.loads(text)
        except ValueError as e:  # bad JSON or bad encoding: the source cannot be observed
            raise SourceUnavailable(f"source {source!r} is not valid UTF-8 JSON: {type(e).__name__}") from e

    def _records(self, source: str, text: str) -> list[dict]:
        """One record per line. A bad line costs that record and is counted; a file with nothing but bad lines is unreadable."""
        out, bad = [], 0
        for line in text.split("\n"):  # not splitlines(): JSON allows U+2028 and others inside a string
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except ValueError:
                record = None
            if isinstance(record, dict):
                out.append(record)
            else:
                bad += 1
        if bad and not out:
            raise ValueError("no line holds a JSON object")
        self.unreadable[source] = bad
        return out
