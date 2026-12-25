#!/usr/bin/env python3
"""Cross-platform task runner: python run.py {setup|test|demo|bench|investigate|package|review|usage}.

Stdlib only, so it works in Windows PowerShell, cmd, bash and macOS/Linux alike.
The Makefile is a thin wrapper around this file.
"""
from __future__ import annotations

import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV = ROOT / ".venv"
VENV_PY = VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def python_exe() -> str:
    """Prefer the project venv; fall back to the interpreter running this script."""
    return str(VENV_PY) if VENV_PY.exists() else sys.executable


def run(*args: str) -> int:
    return subprocess.call(list(args), cwd=ROOT)


def cmd_setup(_: list[str]) -> int:
    if sys.version_info < (3, 11):
        print(f"Python 3.11+ required, found {sys.version.split()[0]}", file=sys.stderr)
        return 1
    if not VENV_PY.exists():
        print(f"Creating virtualenv in {VENV}")
        try:
            venv.EnvBuilder(with_pip=True).create(VENV)
        except (subprocess.CalledProcessError, OSError) as e:
            print(f"The virtualenv is not complete: {e}", file=sys.stderr)
    if subprocess.call([str(VENV_PY), "-m", "pip", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL):
        # an earlier setup may have stopped half-way; this repairs it in place
        if subprocess.call([str(VENV_PY), "-m", "ensurepip", "--upgrade"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL):
            print(f"{VENV} has no pip, and Python cannot install it. On Debian and Ubuntu, install the package python3-venv "
                  "(or python3.X-venv for your version), then run setup again.", file=sys.stderr)
            return 1
    return run(str(VENV_PY), "-m", "pip", "install", "-e", ".[dev]")


def cmd_test(rest: list[str]) -> int:
    return run(python_exe(), "-m", "pytest", *rest)


def _bench_cli(mode: str, rest: list[str]) -> int:
    return run(python_exe(), "-m", "veritas.bench.cli", mode, *rest)


def cmd_demo(rest: list[str]) -> int:
    """Live-model run of every scenario in fixtures/scenarios/ (needs a key in .env)."""
    return _bench_cli("demo", rest)


def cmd_bench(rest: list[str]) -> int:
    """Score runs against bench/ground_truth/ and print a markdown table (--model M, --resume)."""
    return _bench_cli("bench", rest)


def cmd_investigate(rest: list[str]) -> int:
    """Live-model run of one incident folder (alert.json plus source files); no ground truth needed."""
    os.environ["VERITAS_CALLER_CWD"] = os.getcwd()  # so a relative folder path still works
    return _bench_cli("investigate", rest)


def cmd_package(rest: list[str]) -> int:
    """Rebuild approval packages from saved results; no model calls."""
    return _bench_cli("package", rest)


def cmd_review(rest: list[str]) -> int:
    """A person reads an approval package and records a decision; no model calls, nothing is applied."""
    os.environ["VERITAS_CALLER_CWD"] = os.getcwd()
    return run(python_exe(), "-m", "veritas.approval.cli", *rest)


def cmd_usage(rest: list[str]) -> int:
    """Regenerate docs/usage_declaration.md from traces/usage.jsonl and config/models.yaml."""
    return run(python_exe(), "scripts/usage_declaration.py", *rest)


COMMANDS = {"setup": cmd_setup, "test": cmd_test, "demo": cmd_demo, "bench": cmd_bench, "investigate": cmd_investigate,
            "package": cmd_package, "review": cmd_review, "usage": cmd_usage}


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in COMMANDS:
        print(f"usage: python run.py {{{'|'.join(COMMANDS)}}} [args]", file=sys.stderr)
        return 2
    return COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
