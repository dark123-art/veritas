#!/usr/bin/env python3
"""Generate docs/usage_declaration.md from traces/usage.jsonl and config/models.yaml.

Every number comes from those two files, or for the per-incident table from the saved results under
traces/runs/ (or, from earlier versions, traces/results/) and their traces, or for the benchmark's tool calls from the
packages in docs/sample_runs/: nothing is estimated and no price is assumed.
    python scripts/usage_declaration.py [--usage traces/usage.jsonl] [--out docs/usage_declaration.md]
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

import yaml

from veritas.approval.context import activities, read_trace, trace_matches
from veritas.bench.runner import saved_results

ROOT = Path(__file__).resolve().parents[1]
NA = "not available"
BENCHMARK_VERSION = "cfb0703c5fdc358a"  # agent_version of the final benchmark (commit 5e437f5), as its packages record it


def load_rows(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").split("\n") if l.strip()]


def agg(rows: list[dict]) -> dict:
    ok = [r for r in rows if r.get("status") == "ok"]
    lat = sorted(r.get("latency_ms", 0.0) for r in ok)
    return {"calls": len(rows), "ok": len(ok), "errors": len(rows) - len(ok),
            "cached": sum(1 for r in rows if r.get("cached")),
            "in": sum(r.get("input_tokens", 0) for r in rows), "out": sum(r.get("output_tokens", 0) for r in rows),
            "lat_total_s": sum(r.get("latency_ms", 0.0) for r in rows) / 1000,
            "lat_median_ms": lat[len(lat) // 2] if lat else 0.0}


def table(header: list[str], body: list[list]) -> list[str]:
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in body]
    return out


def load_incidents(results: list[dict], trace_dirs: list[Path]) -> list[dict]:
    """One row per saved result; tool calls come from the first trace that matches the result."""
    out = []
    for s in results:
        events = next((ev for ev in (read_trace(d / f"{s['scenario_id']}.jsonl") for d in trace_dirs)
                       if ev and not s.get("error") and trace_matches(ev, s)), [])
        acts = (s.get("context") or {}).get("activities") or activities(events)
        out.append({"id": s["scenario_id"], "seconds": s.get("seconds"), "usage": s.get("usage") or {},
                    "tool_calls": acts["tool_calls"] if acts else None, "error": bool(s.get("error"))})
    return out


def benchmark_tool_calls(samples: Path, version: str = BENCHMARK_VERSION) -> tuple[int, int] | None:
    """(runs, tool calls) of the final benchmark, counted from its published packages; None if one does not hold the number."""
    packages = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(samples.glob("*/*.json"))]
    acts = [p["investigation_activities"] for p in packages if p.get("agent_version") == version]
    if not acts or any(not isinstance(a, dict) or a.get("tool_calls") is None for a in acts):
        return None
    return len(acts), sum(a["tool_calls"] for a in acts)


def _total_row(incidents: list[dict]) -> list[str]:
    """Sums of the rows above it. A column with a missing value has no total: a partial sum would look complete."""
    def total(values: list, show=lambda n: f"{n:,}") -> str:
        return NA if any(v is None for v in values) else show(sum(values))
    use = [i["usage"] for i in incidents]
    tokens_in, tokens_out = [u.get("input_tokens") for u in use], [u.get("output_tokens") for u in use]
    cells = [f"Total ({len(incidents)} runs)", total([i["seconds"] for i in incidents], lambda n: f"{n:.1f} s"),
             total([u.get("requests") for u in use]), total([u.get("errors") for u in use]),
             total([i["tool_calls"] for i in incidents]), total(tokens_in), total(tokens_out), total(tokens_in + tokens_out)]
    return [f"**{c}**" for c in cells]


def _incident_section(incidents: list[dict], benchmark: tuple[int, int] | None = None) -> list[str]:
    L = ["", "## Per incident", ""]
    bench = ["", "Tool calls of the final benchmark: " + (f"**{benchmark[1]}** in its {benchmark[0]} runs, counted from their packages in "
             f"`docs/sample_runs/` (`agent_version` `{BENCHMARK_VERSION}`)." if benchmark else f"{NA}.")]
    if not incidents:
        return L + [f"Per-incident figures: {NA} (no saved results)."] + bench
    body = []
    for i in incidents:
        u = i["usage"]
        have = "input_tokens" in u and "output_tokens" in u
        body.append([i["id"] + (" (run failed)" if i["error"] else ""),
                     f"{i['seconds']} s" if i["seconds"] is not None else NA,
                     u.get("requests", NA), u.get("errors", NA), NA if i["tool_calls"] is None else i["tool_calls"],
                     f"{u['input_tokens']:,}" if have else NA, f"{u['output_tokens']:,}" if have else NA,
                     f"{u['input_tokens'] + u['output_tokens']:,}" if have else NA])
    L += table(["Incident", "Investigation time", "Model calls", "Failed", "Tool calls", "Input tokens",
                "Output tokens", "Total tokens"], body + [_total_row(incidents)])
    return L + ["", "The latest saved run of each incident only, so the total row is smaller than the totals above. "
                "Investigation time is wall-clock and includes request pacing and retry waits. A tool call is one "
                "probe executed, counted from the run's trace; the read operations inside a probe were not recorded. "
                "Runs started with `investigate`, follow-ups included, are in the totals above but not in this table."] + bench


def _environment_section(rows: list[dict], cfg: dict) -> list[str]:
    hosts = sorted({urlparse(r["base_url"]).hostname for r in cfg["roles"].values() if r.get("base_url")})
    providers = sorted({r["provider"] for r in rows})
    return ["", "## Computing resources and external services", "",
            "- Computing: Veritas is a single Python process (3.11+) run from the command line, with an in-memory "
            "SQLite evidence store and file-backed data adapters. It loads no local model; inference runs on the "
            "model provider's servers.",
            f"- Hardware used for the logged runs (CPU, memory): {NA}; it was not recorded.",
            f"- External service: model API calls, provider type(s) in the log: {', '.join(providers) or NA}; "
            f"endpoint host(s) in the current config: {', '.join(hosts) or NA}. The log does not record the "
            "endpoint of each call.",
            "- Data sources: the incident folders' local files. No cloud data service is called by the adapters.",
            "- Commands that call a model: `demo`, `bench` and `investigate` (follow-up runs included). `review` (the "
            "approval gate), `package`, `usage` and `test` call none.",
            f"- Cost and billing: {NA}; not recorded."]


# Declared by the project author: it is not in the logs, so it is fixed text rather than a computed figure.
DEVELOPMENT_ASSISTANCE = [
    "", "## Development assistance", "",
    "During the hackathon, Claude Code was used to write and review the code and the test scenarios, and Claude was used to help draft the "
    "design document and presentation. These calls are not in the run logs, so no token figures are given."]


def build(rows: list[dict], cfg: dict, incidents: list[dict] | None = None, benchmark: tuple[int, int] | None = None) -> str:
    t = agg(rows)
    by_model, by_role, by_mode, errs = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(int)
    for r in rows:
        by_model[(r["provider"], r["model"])].append(r)
        by_role[r["role"]].append(r)
        by_mode[r["mode"]].append(r)
        if r.get("status") != "ok":
            errs[r.get("error") or "unknown"] += 1
    ts = sorted(r["ts"] for r in rows)
    L = ["# Usage declaration", "",
         "Generated by `scripts/usage_declaration.py` from `traces/usage.jsonl` (one line per call through "
         "`src/veritas/llm/client.py`) and `config/models.yaml`. Every figure below is read from those files; "
         "nothing is estimated and no prices are assumed. The log is cumulative: it holds every call since its first line "
         "(development, smoke tests and earlier runs included), not only the latest demo or bench run. "
         "`traces/` is git-ignored, so this file is a snapshot taken when it was generated.", "",
         "## Totals", ""]
    L += table(["Measure", "Value"], [
        ["Logged calls", t["calls"]], ["Succeeded", t["ok"]], ["Failed", t["errors"]],
        ["Served from the replay cache", t["cached"]],
        ["Input tokens", f"{t['in']:,}"], ["Output tokens", f"{t['out']:,}"],
        ["Total tokens", f"{t['in'] + t['out']:,}"],
        ["Summed call latency", f"{t['lat_total_s']:.0f} s"],
        ["Median latency of a successful call", f"{t['lat_median_ms']:.0f} ms"],
        ["First call", ts[0]], ["Last call", ts[-1]]])
    L += ["", "A failed call is logged with 0 tokens. The client may retry a rate-limit or 5xx response inside one logged "
          "call, so the number of HTTP requests sent can be higher than the number of logged calls; the log does not "
          "record those inner retries."]
    L += _incident_section(incidents or [], benchmark)
    L += _environment_section(rows, cfg)
    L += DEVELOPMENT_ASSISTANCE
    L += ["", "## By model (as called)", ""]
    L += table(["Provider", "Model", "Calls", "Failed", "Input tokens", "Output tokens"],
               [[p, m, a["calls"], a["errors"], f"{a['in']:,}", f"{a['out']:,}"]
                for (p, m), rs in sorted(by_model.items()) for a in [agg(rs)]])
    L += ["", "## By role", ""]
    L += table(["Role", "Calls", "Failed", "Input tokens", "Output tokens"],
               [[role, a["calls"], a["errors"], f"{a['in']:,}", f"{a['out']:,}"]
                for role, rs in sorted(by_role.items()) for a in [agg(rs)]])
    idle = [r for r in cfg["roles"] if r not in by_role]
    L += ["", "Configured roles with no logged call: " + (", ".join(f"`{r}`" for r in idle) or "none") + "."]
    L += ["", "## By mode", ""]
    L += table(["Mode", "Calls", "Failed"], [[m, a["calls"], a["errors"]] for m, rs in sorted(by_mode.items())
                                              for a in [agg(rs)]])
    if errs:
        L += ["", "## Failure types logged", ""] + table(["Error", "Count"], sorted(errs.items()))
    L += ["", "## Configured models (`config/models.yaml`)", "",
          f"Default provider: `{cfg.get('provider')}`; calibration version: `{cfg.get('calibration_version')}`.", ""]
    L += table(["Role", "Provider", "Model", "Temperature", "top_p", "Seed", "Seed sent", "JSON mode"],
               [[role, r.get("provider") or cfg.get("provider"), r["model"], r["temperature"], r["top_p"], r["seed"],
                 r.get("send_seed", True), r.get("send_json_mode", True)] for role, r in cfg["roles"].items()])
    used = {m for (_, m) in by_model}
    cfgd = {r["model"] for r in cfg["roles"].values()}
    L += ["", "Models in the log but not in the current config: "
          + (", ".join(f"`{m}`" for m in sorted(used - cfgd)) or "none") + ".", ""]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--usage", default=str(ROOT / "traces" / "usage.jsonl"))
    ap.add_argument("--config", default=str(ROOT / "config" / "models.yaml"))
    ap.add_argument("--out", default=str(ROOT / "docs" / "usage_declaration.md"))
    a = ap.parse_args()
    if not Path(a.usage).is_file():  # a fresh clone: the log is not committed, and the committed declaration must stay
        raise SystemExit(f"no usage log at {a.usage}: no model call was made here yet, so there is nothing to declare")
    cfg = yaml.safe_load(Path(a.config).read_text(encoding="utf-8"))
    incidents = load_incidents(list(saved_results("configured").values()),
                               [ROOT / "docs" / "sample_traces", ROOT / "traces"])
    md = build(load_rows(Path(a.usage)), cfg, incidents, benchmark_tool_calls(ROOT / "docs" / "sample_runs"))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
