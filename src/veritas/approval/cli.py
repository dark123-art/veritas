"""`python run.py review ...`: a person reads a package and records a decision. Runs outside the agent.

    review show PACKAGE                  read the recommendation and its approval status
    review approve PACKAGE               accept the recommendation (a person still makes the change)
    review reject PACKAGE                turn it down; needs a reason
    review investigate-further PACKAGE   send it back; needs a reason, which becomes a lead for the next run

Approving records a decision and nothing else: no command is run and no system is contacted.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import gate
from .package import plain, render_review
from .register import read_register, register_of, why_unregistered
from .views import STATUS_TEXT, write_views

DEFAULT_LOG = Path(__file__).resolve().parents[3] / "decisions" / "decisions.jsonl"


def _ask(prompt: str) -> str:
    return input(prompt).strip()


def _status_lines(package: dict, entries: list[dict]) -> list[str]:
    d = gate.decision_for(package, entries)
    out = [f"Approval status: {STATUS_TEXT[gate.approval_status(package, entries)]}"]
    if d:
        out += [f"  decided at {d['ts']} by {plain(d['reviewer'])} (name as typed, not authenticated)",
                f"  reason: {plain(d['reason'] or 'none given')}"]
    return out


def _path(raw: str | Path) -> Path:
    # run.py starts this process in the repo root; a relative path is relative to where the user ran it
    return Path(os.environ.get("VERITAS_CALLER_CWD", ".")) / raw


def _decide(package: dict, decision: str, a: argparse.Namespace, entries: list[dict]) -> int:
    problem = gate.why_not(package, decision, entries, read_register(register_of(a.log)))
    if problem:
        raise gate.GateError(problem)
    if not sys.stdin.isatty():
        raise gate.GateError("a decision must be typed by a person in an interactive terminal")
    reviewer = a.by or _ask("Your name (recorded, not authenticated): ")
    reason = a.reason or _ask("Reason: " if decision != "approve" else "Note (optional): ")
    phrase = gate.confirmation_phrase(package, decision)
    if decision == "approve":
        print("\nApproving records your decision. Veritas applies nothing; a person makes the change.")
    entry = gate.record(package, decision, reviewer=reviewer, reason=reason,
                        confirmation=_ask(f"Type '{phrase}' to confirm: "), log=a.log)
    print(f"\nRecorded as entry {entry['n']} in {a.log}: {gate.DECISIONS[decision]}. Nothing was applied, and the "
          "package file is unchanged.")
    print(f"Status view: {write_views(_path(a.package), a.log)[1]}")
    if decision == "investigate_further":
        print("Next, start the follow-up (live model calls):\n"
              f'  python run.py investigate INCIDENT_FOLDER --revision-of "{a.package}"')
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="run.py review", description="Read a package and record a decision about it.")
    sub = p.add_subparsers(dest="action", required=True)
    for name, text in (("show", "read the recommendation and its status"), ("approve", "accept the recommendation"),
                       ("reject", "turn it down"), ("investigate-further", "send it back with a lead")):
        s = sub.add_parser(name, help=text)
        s.add_argument("package", help="the package's .json or .md file")
        if name != "show":
            s.add_argument("--by", help="your name (asked for if left out)")
            s.add_argument("--reason", help="why (asked for if left out)")
    a = p.parse_args(argv)
    a.log = DEFAULT_LOG  # one log for all decisions: with a second one, a package could be decided twice
    try:
        package, entries = gate.load_package(_path(a.package)), gate.read_log(a.log)
        print(render_review(package))
        print("\n".join(_status_lines(package, entries)))
        unknown = why_unregistered(package, read_register(register_of(a.log)))
        print("Package check  : " + (f"NOT CONFIRMED: {plain(unknown)}" if unknown else "it is the one that its run created") + "\n")
        return 0 if a.action == "show" else _decide(package, a.action.replace("-", "_"), a, entries)
    except gate.GateError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    except (EOFError, KeyboardInterrupt):
        print("\ncancelled: nothing was recorded", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")  # a redirected Windows console may not be UTF-8
    sys.exit(main(sys.argv[1:]))
