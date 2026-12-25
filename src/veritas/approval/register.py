"""A record of every package that a run created, kept apart from the packages and from the decisions.

A package carries its own hash, so anyone who edits a package can compute that hash again. The register keeps the hash from
the moment of creation: approval is refused for a package that is not in it, or that differs from the one its run created.
Entries are only ever added, and a run gets one entry.

Limit: no key is involved. Someone who can write to this folder and changes the package, this register and the hashes that
follow is NOT detected. To close that, the register must be kept where the person who changes a package cannot write.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .chain import GateError, append, locked, read_log
from .package import content_hash

REGISTER_NAME = "packages.jsonl"


def register_of(decision_log: Path) -> Path:
    """The register lies beside the decision log, in a file of its own."""
    return Path(decision_log).with_name(REGISTER_NAME)


def read_register(register: Path) -> list[dict]:
    """Every registered package, oldest first. Raises if an entry was edited, removed from the middle or reordered."""
    return read_log(register, "package register")


def _of_run(package: dict, entries: list[dict]) -> dict | None:
    return next((e for e in entries if e["run_id"] == package.get("run_id")
                 and e["investigation_id"] == package["investigation_id"]), None)


def register_package(package: dict, register: Path) -> dict:
    """Record a package that a run just created. The same package again changes nothing; another one for that run is refused."""
    if content_hash(package) != package["content_sha256"]:
        raise GateError("the package content does not match its hash")
    with locked(Path(register)):
        entries = read_register(register)
        if known := _of_run(package, entries):
            if known["package_sha256"] != package["content_sha256"]:
                raise GateError(f"run {package.get('run_id')} already has a registered package with another content")
            return known
        return append(register, entries, {
            "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "investigation_id": package["investigation_id"],
            "run_id": package.get("run_id"), "revision": package.get("revision", 1), "package_sha256": package["content_sha256"]})


def why_unregistered(package: dict, entries: list[dict]) -> str | None:
    """Why this package cannot be approved, or None if it is the one its run created."""
    known = _of_run(package, entries)
    if known is None:
        return ("this package is not in the register of packages created here, so it cannot be confirmed that it is unchanged. "
                "Investigate the incident on this computer and approve that package")
    if known["package_sha256"] != package["content_sha256"]:
        return (f"this is not the package that run {package.get('run_id')} created: the register holds the hash "
                f"{known['package_sha256'][:12]}, and this file has {package['content_sha256'][:12]}")
    return None
