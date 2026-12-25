"""Human approval gate: checks a package and records one decision about it. It applies nothing.

A decision goes to an append-only log, never into the package. Each entry names the package by content hash and
carries the hash of the entry before it, so an accidental or careless edit is noticed. The hashes use no key: somebody
who can write these files and computes the hashes again is NOT detected. The reviewer's name is recorded as typed; it is
NOT authenticated. Only ``approval.cli`` (a person at a terminal) calls ``record``. The agent, its
tools and the model client never import this module, and this module imports none of them.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from ..firewall import Masker
from .package import content_hash

DECISIONS = {"approve": "APPROVED", "reject": "REJECTED", "investigate_further": "INVESTIGATE_FURTHER"}
PENDING = "PENDING"
MIN_PACKAGE_VERSION = 3  # the first version that carries a remediation
MAX_REVISIONS = 3  # follow-up investigations of one incident
MIN_REASON = 10
GENESIS = "0" * 64


class GateError(ValueError):
    """The package or the log does not allow this decision."""


# ----------------------------------------------------------------------------- packages
def load_package(path: Path) -> dict:
    """The package behind a .json or .md path, only if its content still matches its hash."""
    path = Path(path)
    path = path.with_suffix(".json") if path.suffix == ".md" else path
    try:
        p = json.loads(path.read_text(encoding="utf-8"))
    except OSError as e:
        raise GateError(f"cannot read the package {path}: {e.strerror or e}") from e
    except ValueError as e:
        raise GateError(f"{path} is not valid JSON") from e
    if not isinstance(p, dict) or "content_sha256" not in p or "investigation_id" not in p:
        raise GateError(f"{path} is not an approval package")
    if content_hash(p) != p["content_sha256"]:
        raise GateError("the package was changed after it was written: its content does not match its hash")
    return p


# ----------------------------------------------------------------------------- log
def _entry_hash(entry: dict) -> str:
    body = {k: v for k, v in entry.items() if k != "entry_sha256"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
                          .encode("utf-8")).hexdigest()


def read_log(log: Path) -> list[dict]:
    """Every decision, oldest first. Raises if an entry was edited, removed from the middle or reordered."""
    if not Path(log).is_file():
        return []
    entries, prev = [], GENESIS
    # split on "\n" only: a name in an entry may hold another character that splitlines() takes for a line break
    for n, line in enumerate(filter(None, Path(log).read_text(encoding="utf-8").split("\n")), 1):
        try:
            e = json.loads(line)
            ok = e["n"] == n and e["previous_entry_sha256"] == prev and e["entry_sha256"] == _entry_hash(e)
        except (ValueError, KeyError, TypeError):
            ok = False
        if not ok:
            raise GateError(f"the decision log {log} was changed: entry {n} does not verify")
        entries.append(e)
        prev = e["entry_sha256"]
    return entries


@contextmanager
def _locked(log: Path, wait_s: float = 10.0):
    """One writer at a time: two decisions in the same moment would otherwise both follow the same entry."""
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
                    raise GateError("another decision is being recorded; try again") from None
                time.sleep(0.05)
        try:
            yield  # the system releases the lock when the file closes, also after a crash
        finally:
            if os.name == "nt":
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def decision_for(package: dict, entries: list[dict]) -> dict | None:
    return next((e for e in entries if e["package_sha256"] == package["content_sha256"]), None)


def approval_status(package: dict, entries: list[dict]) -> str:
    d = decision_for(package, entries)
    return DECISIONS[d["decision"]] if d else PENDING


# ----------------------------------------------------------------------------- rules
def why_not(package: dict, decision: str, entries: list[dict]) -> str | None:
    """The reason this decision is not allowed for this package, or None."""
    if decision not in DECISIONS:
        return f"unknown decision {decision!r}"
    done = decision_for(package, entries)
    if done:
        return f"this package already has a decision: {DECISIONS[done['decision']]} at {done['ts']}"
    if package.get("package_version", 0) < MIN_PACKAGE_VERSION:
        return "this package has an older format without a remediation; investigate the incident again"
    if decision == "approve":
        if package["status"] == "ABSTAINED":
            return "Veritas abstained, so there is no change to approve; reject it or ask to investigate further"
        r = package.get("remediation")
        if not isinstance(r, dict) or not r["steps"] or r["strategy"] == "investigate_further":
            return "this package recommends no change, so there is nothing to approve"
    if decision == "investigate_further" and package.get("revision", 1) > MAX_REVISIONS:
        return f"this incident was already investigated further {MAX_REVISIONS} times; approve or reject this package"
    return None


def follow_up(package: dict, entries: list[dict]) -> dict:
    """What a follow-up investigation needs: its revision number, its link to this package, and the reviewer's lead."""
    d = decision_for(package, entries)
    if not d or d["decision"] != "investigate_further":
        raise GateError("this package was not sent back: record an investigate-further decision first")
    revision = package.get("revision", 1)
    return {"revision": revision + 1,
            "previous": {"revision": revision, "run_id": package.get("run_id"),
                         "package_sha256": package["content_sha256"],
                         "log_entry_sha256": d["entry_sha256"], "reviewer_request": d["reason"]},
            "lead": {"reviewer_note": d["reason"], "earlier_root_cause": package["diagnosis"]["root_cause"],
                     "earlier_missing_evidence": package["missing_evidence"]}}


def confirmation_phrase(package: dict, decision: str) -> str:
    """What the reviewer must type: it ties the decision to the exact package they looked at."""
    return f"{decision.replace('_', ' ')} {package['content_sha256'][:8]}"


def record(package: dict, decision: str, *, reviewer: str, reason: str, confirmation: str, log: Path,
           masker: Masker | None = None) -> dict:
    """Append one decision and return it. Checks everything again; applies nothing."""
    if content_hash(package) != package["content_sha256"]:
        raise GateError("the package content does not match its hash")
    with _locked(Path(log)):
        return _record(package, decision, reviewer, reason, confirmation, Path(log), masker)


def _record(package: dict, decision: str, reviewer: str, reason: str, confirmation: str, log: Path,
            masker: Masker | None) -> dict:
    entries = read_log(log)
    problem = why_not(package, decision, entries)
    if problem:
        raise GateError(problem)
    reviewer, reason = " ".join(reviewer.split()), " ".join(reason.split())
    if not reviewer:
        raise GateError("a decision needs the reviewer's name")
    if decision != "approve" and len(reason) < MIN_REASON:
        raise GateError(f"this decision needs a reason of at least {MIN_REASON} characters")
    if " ".join(confirmation.split()).lower() != confirmation_phrase(package, decision):
        raise GateError("the confirmation did not match; nothing was recorded")
    entry = {
        "n": len(entries) + 1, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "decision": decision, "investigation_id": package["investigation_id"],
        "run_id": package.get("run_id"), "revision": package.get("revision", 1), "package_sha256": package["content_sha256"],
        "reviewer": reviewer, "reviewer_authenticated": False,
        "reason": (masker or Masker()).mask(reason).text, "applied_by_veritas": False,
        "previous_entry_sha256": entries[-1]["entry_sha256"] if entries else GENESIS,
    }
    entry["entry_sha256"] = _entry_hash(entry)
    with log.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry
