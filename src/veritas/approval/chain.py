"""An append-only file of JSON lines in which every entry carries the hash of the entry before it.

An accidental or careless edit is noticed. The hashes use no key: somebody who can write the file and computes the hashes
again is NOT detected, and neither is the removal of the newest entries.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from contextlib import contextmanager
from pathlib import Path

GENESIS = "0" * 64


class GateError(ValueError):
    """The package or a log does not allow this."""


def entry_hash(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "entry_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


def read_log(log: Path, what: str = "decision log") -> list[dict]:
    """Every entry, oldest first. Raises if an entry was edited, removed from the middle or reordered."""
    if not Path(log).is_file():
        return []
    entries, prev = [], GENESIS
    # split on "\n" only: a name in an entry may hold another character that splitlines() takes for a line break
    for n, line in enumerate(filter(None, Path(log).read_text(encoding="utf-8").split("\n")), 1):
        try:
            e = json.loads(line)
            ok = e["n"] == n and e["previous_entry_sha256"] == prev and e["entry_sha256"] == entry_hash(e)
        except (ValueError, KeyError, TypeError):
            ok = False
        if not ok:
            raise GateError(f"the {what} {log} was changed: entry {n} does not verify")
        entries.append(e)
        prev = e["entry_sha256"]
    return entries


@contextmanager
def locked(log: Path, wait_s: float = 10.0):
    """One writer at a time: two entries made in the same moment would otherwise both follow the same entry."""
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.with_name(log.name + ".lock").open("a+b") as f:
        deadline = time.monotonic() + wait_s
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    f.seek(0)
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.monotonic() > deadline:
                    raise GateError("another entry is being recorded; try again") from None
                time.sleep(0.05)
        try:
            yield  # the system releases the lock when the file closes, also after a crash
        finally:
            if os.name == "nt":
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def append(log: Path, entries: list[dict], entry: dict) -> dict:
    """Add one entry after ``entries``, which must be what ``read_log`` just returned under the same lock."""
    entry = {"n": len(entries) + 1, **entry, "previous_entry_sha256": entries[-1]["entry_sha256"] if entries else GENESIS}
    entry["entry_sha256"] = entry_hash(entry)
    with Path(log).open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry
