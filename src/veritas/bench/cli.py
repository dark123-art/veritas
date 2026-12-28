"""`python run.py demo|bench|investigate` entry points (live model calls, paced), and `package`, which rebuilds
approval packages from saved results without any model call."""
from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

from ..approval.context import saved_context
from ..approval.cli import DEFAULT_LOG
from ..approval.gate import GateError, follow_up, load_package, read_log
from ..approval.register import register_of, register_package
from ..approval.package import package_stem, plain, write_package
from ..approval.views import write_views
from ..llm.pacing import PacedClient
from . import runner, runs, scorer
from .scenarios import (REPO_ROOT, FIXTURES_DIR, SCENARIO_SETS, GroundTruth, IncidentError, Scenario, load_all, load_incident,
                        unobservable_sources)

SAMPLES_DIR = REPO_ROOT / "docs" / "sample_traces"
PACKAGES_DIR = REPO_ROOT / "docs" / "approval_packages"  # the newest published package of each incident; never written
SAMPLE_RUNS_DIR = REPO_ROOT / "docs" / "sample_runs"


def _client() -> PacedClient:
    return PacedClient(mode="live")


def _select(args) -> list[Scenario]:
    scs = load_all(*SCENARIO_SETS[args.set])
    if args.scenario:
        scs = [s for s in scs if s.id in args.scenario]
        if not scs:
            sys.exit(f"unknown scenario(s) {args.scenario}")
    elif getattr(args, "first", False):
        scs = scs[:1]
    return scs


def _status_view(json_path: Path) -> None:
    try:
        print(f"  approval status: {write_views(json_path, DEFAULT_LOG)[1]}\n", flush=True)
    except GateError as e:  # a damaged decision log must not lose the investigation
        print(f"  approval status: not available - {e}\n", flush=True)


def _package(summary: dict) -> None:
    """Every finished investigation gets an approval package in its run folder; errored runs have none."""
    if summary.get("error"):
        return
    json_path, md_path = write_package(summary, Path(summary["run_dir"]))
    try:
        register_package(load_package(json_path), register_of(DEFAULT_LOG))
    except (GateError, OSError) as e:
        print(f"  NOT REGISTERED : {e}. This package can be read and rejected, but not approved", flush=True)
    print(f"  package        : {md_path}\n                   {json_path}", flush=True)
    _status_view(json_path)


def _copy_sample(summary: dict) -> None:
    """The trace, package and status view of one run, in a new folder under docs/."""
    if not summary.get("error"):
        shutil.copytree(summary["run_dir"], SAMPLE_RUNS_DIR / summary["run_id"],
                        ignore=shutil.ignore_patterns(runs.RESULT))


def _with_context(s: dict) -> dict:
    """A result saved without its investigation context gets it from the trace and input files that still match."""
    if s.get("context"):
        return s
    name = s["scenario_id"]
    traces = [SAMPLES_DIR / f"{name}.jsonl", runner.TRACES / f"{name}.jsonl"]
    return {**s, "context": saved_context(s, FIXTURES_DIR / name, traces)}


def _run_all(scs: list[Scenario], tag: str, *, command: str, resume: bool, samples: bool) -> dict[str, dict]:
    client, out = _client(), {}
    saved = runner.saved_results(tag) if resume else {}
    for sc in scs:
        prior = saved.get(sc.id)
        if prior and not prior.get("error"):
            print(f"(resume) {sc.id}: using the saved result of {prior.get('run_id') or 'an earlier run'}\n")
            out[sc.id] = prior
            continue
        print(f"... running {sc.id} (live calls, paced at {client.limiter.per_minute}/min)", flush=True)
        s = runner.run_scenario(sc, client=client, command=command, tag=tag)
        out[sc.id] = s
        print(runner.format_summary(s) + "\n", flush=True)
        _package(s)
        if samples:
            _copy_sample(s)
    return out


def _totals(results: dict[str, dict]) -> str:
    rows = [s["usage"] for s in results.values()]
    return (f"TOTAL: {sum(u['requests'] for u in rows)} requests ({sum(u['errors'] for u in rows)} errors), "
            f"{sum(u['input_tokens'] for u in rows)} input / {sum(u['output_tokens'] for u in rows)} output tokens")


def _common(p: argparse.ArgumentParser) -> None:
    p.add_argument("--model", help="pin every role to this model id (overrides config/models.yaml)")
    p.add_argument("--scenario", action="append", help="scenario id (repeatable); default: all")
    p.add_argument("--set", choices=sorted(SCENARIO_SETS), default="original",
                   help="which scenarios: the six original ones (default), or one of the three sets of four that were added later")
    p.add_argument("--resume", action="store_true", help="reuse saved results instead of calling the model again")


def demo(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="run.py demo")
    _common(p)
    p.add_argument("--first", action="store_true", help="run only the first scenario (cost check)")
    p.add_argument("--samples", action="store_true", help="also copy each run into a new folder in docs/sample_runs/")
    a = p.parse_args(argv)
    runner.apply_model_override(a.model)
    tag = runner.model_tag(a.model)
    res = _run_all(_select(a), tag, command="demo", resume=a.resume, samples=a.samples)
    print(_totals(res))
    return 1 if any(s.get("error") for s in res.values()) else 0


def bench(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="run.py bench")
    _common(p)
    a = p.parse_args(argv)
    runner.apply_model_override(a.model)
    tag = runner.model_tag(a.model)
    scs = _select(a)
    # --resume reuses results saved by `demo` (or an earlier bench) for the same model; otherwise all run live
    res = _run_all(scs, tag, command="bench", resume=a.resume, samples=False)
    truths: dict[str, GroundTruth] = {s.id: s.truth for s in scs}
    out = scorer.score(truths, res)
    label = a.model or "config/models.yaml roles"
    print(scorer.to_markdown(out, model_label=label))
    print("\n" + _totals(res))
    return 0


def _follow_up(sc: Scenario, package_path: Path, log: Path) -> dict:
    """The reviewer's request for this incident and the link to the package they sent back."""
    package = load_package(package_path)
    if package["investigation_id"] != sc.id:
        raise GateError(f"the package is about {package['investigation_id']!r}, not {sc.id!r}")
    nxt = follow_up(package, read_log(log))
    done = runs.find_follow_up(package_stem(sc.id, nxt["revision"]), package["content_sha256"], runner.runs_dir())
    if done:
        raise GateError(f"revision {nxt['revision']} already exists: {done}")
    return nxt


def investigate(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="run.py investigate")
    p.add_argument("folder", help="incident folder: alert.json plus source files")
    p.add_argument("--model", help="pin every role to this model id (overrides config/models.yaml)")
    p.add_argument("--revision-of", metavar="PACKAGE", help="follow up on a package a reviewer sent back")
    a = p.parse_args(argv)
    # run.py starts this process in the repo root; a relative folder is relative to where the user ran it
    cwd = Path(os.environ.get("VERITAS_CALLER_CWD", "."))
    folder = cwd / a.folder
    try:
        sc = load_incident(folder)
    except IncidentError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    nxt = None
    if a.revision_of:
        try:
            nxt = _follow_up(sc, cwd / a.revision_of, DEFAULT_LOG)
        except GateError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        print(f"follow-up: revision {nxt['revision']}, requested by a reviewer: {plain(nxt['previous']['reviewer_request'])}")
    for source, why in unobservable_sources(sc.path).items():
        print(f"not observable: {source} - {plain(why)}")
    runner.apply_model_override(a.model)
    client = _client()
    print(f"... investigating {sc.id} (live calls, paced at {client.limiter.per_minute}/min)", flush=True)
    s = runner.run_scenario(sc, client=client, follow_up=nxt, tag=runner.model_tag(a.model))
    print(runner.format_summary(s))
    _package(s)
    return 1 if s.get("error") else 0


def package(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="run.py package")
    p.add_argument("--model", help="package the results saved for this model id (default: the configured roles)")
    p.add_argument("--out", type=Path, help="output folder (default: a new one in traces/rebuilt_packages/)")
    a = p.parse_args(argv)
    saved = runner.saved_results(runner.model_tag(a.model))
    if not saved:
        print("error: no saved results to package", file=sys.stderr)
        return 1
    out = a.out or runs.new_run("packages", runner.TRACES / "rebuilt_packages")[1]
    for name, s in sorted(saved.items()):
        if s.get("error"):
            print(f"skipped {name}: the run did not finish")
            continue
        try:
            json_path, md_path = write_package(_with_context(s), out)
        except FileExistsError as e:
            print(f"error: {e.filename} already exists; packages are never replaced. Choose a new folder", file=sys.stderr)
            return 1
        print(f"wrote {md_path}")
        _status_view(json_path)
    return 0


COMMANDS = {"demo": demo, "bench": bench, "investigate": investigate, "package": package}


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in COMMANDS:
        print(f"usage: python -m veritas.bench.cli {{{'|'.join(COMMANDS)}}} [options]", file=sys.stderr)
        return 2
    return COMMANDS[argv[0]](argv[1:])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
