"""Run scenarios through the orchestrator and summarise each run as a plain JSON-able dict.

The summary is what the demo prints and what the scorer reads, so a saved run can be scored later
without calling a model again.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from datetime import datetime, timezone
from pathlib import Path

from ..approval.context import live_context, read_trace
from ..approval.package import package_stem
from ..core.budget import Budget
from ..core.config import REQUIRED_ROLES
from ..core.evidence_store import EvidenceStore
from ..core.orchestrator import Orchestrator
from ..firewall import Firewall
from ..llm.client import DEFAULT_TRACE_PATH, LLMClient
from ..llm.pacing import PacedClient
from ..tools.adapters import build_file_tools
from . import runs
from .scenarios import REPO_ROOT, Scenario

TRACES = REPO_ROOT / "traces"


def runs_dir() -> Path:
    """One new folder per run (see runs.py)."""
    return TRACES / "runs"


def saved_results(tag: str) -> dict[str, dict]:
    """The newest demo or bench result per scenario, also from traces/results/, where they were before run folders."""
    return runs.saved_results(tag, runs_dir(), TRACES / "results")


def model_tag(model: str | None) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", model) if model else "configured"


def apply_model_override(model: str | None) -> None:
    """--model M pins every role to M (the client already honours VERITAS_MODEL_<ROLE>)."""
    if model:
        for r in REQUIRED_ROLES:
            os.environ[f"VERITAS_MODEL_{r.upper()}"] = model


# ----------------------------------------------------------------------------- usage window
def read_usage(path: Path, offset: int = 0) -> list[dict]:
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").split("\n")[offset:]
    return [json.loads(l) for l in lines if l.strip()]


def usage_len(path: Path) -> int:
    return path.read_text(encoding="utf-8").count("\n") if path.exists() else 0


def usage_totals(rows: list[dict]) -> dict:
    return {"requests": len(rows), "errors": sum(1 for r in rows if r.get("status") != "ok"),
            "input_tokens": sum(r.get("input_tokens", 0) for r in rows),
            "output_tokens": sum(r.get("output_tokens", 0) for r in rows),
            "by_role": {role: sum(1 for r in rows if r.get("role") == role) for role in sorted({r["role"] for r in rows})}}


# ----------------------------------------------------------------------------- run + summarise
def _claim_row(c) -> dict:
    return {"id": c.id, "type": c.type.value, "status": c.status.value, "text": c.text,
            "depends_on": list(c.depends_on), "evidence_ids": sorted({r.evidence_id for r in c.refs}),
            "refs": [{"evidence_id": r.evidence_id, "quote": r.quote, "stance": r.stance} for r in c.refs]}


def _category(sc: Scenario) -> str | None:
    return sc.truth.category if sc.truth else None


def summarize(sc: Scenario, res, orch: Orchestrator, usage: dict, seconds: float) -> dict:
    d = res.diagnosis
    claims = {c.id: c for c in res.claims}
    root = claims.get(d.root_cause_claim_id) if d.root_cause_claim_id else None
    chain = [claims[i] for i in d.causal_chain if i in claims]
    cited = sorted({r.evidence_id for c in ([root] if root else []) + chain for r in c.refs})
    store: EvidenceStore = orch.store
    evid = {e.id: e for e in store.list(orch.run_id)}
    referenced = sorted({r.evidence_id for c in res.claims for r in c.refs})
    return {
        "scenario_id": sc.id, "category": _category(sc), "entity": sc.entity, "error": None,
        "triage_verdict": res.triage.verdict if res.triage else None,
        "triage_rationale": res.triage.rationale if res.triage else None,
        "is_incident": d.is_incident, "severity": d.severity, "failure_class": d.failure_class.value,
        "root_cause": root.text if root else None, "root_cause_claim_id": d.root_cause_claim_id,
        "chain_texts": [c.text for c in chain],
        "confidence": d.confidence, "confidence_band": d.confidence_band,
        "abstained": d.abstained, "abstention_reason": d.abstention_reason, "caps_applied": list(d.caps_applied),
        "missing_evidence": list(d.missing_evidence), "cited_evidence_ids": cited,
        "cited_evidence": {i: evid[i].content for i in cited if i in evid},
        "claims": [_claim_row(c) for c in res.claims],
        "claim_evidence": {i: {"content": evid[i].content, "content_sha256": evid[i].content_sha256,
                               "probe": evid[i].probe, "observability": evid[i].observability.value}
                           for i in referenced if i in evid},
        "injection_flags_seen": sorted({f for e in evid.values() for f in e.injection_flags}),
        "remediation_strategy": res.remediation.strategy if res.remediation else None,
        "remediation": res.remediation.model_dump(mode="json") if res.remediation else None,
        "verifier_verdict": res.verifier.verdict if res.verifier else None,
        "suspect_tests": res.suspects.model_dump(mode="json") if res.suspects else None,
        "status": res.status, "outcome": res.outcome, "stop_reason": res.stop_reason, "evidence_count": len(evid),
        "trace_path": str(res.trace_path), "usage": usage, "seconds": round(seconds, 1),
        "context": live_context(sc.entity, list(evid.values()), read_trace(res.trace_path), res.hypotheses),
    }


def agent_version(root: Path = REPO_ROOT) -> str:
    """A hash over the agent's code, prompts and model settings, so that a result says which version produced it.
    Line ends do not count: a checkout on another system has the same version."""
    h = hashlib.sha256()
    for folder, pattern in (("src", "*.py"), ("prompts", "*.md"), ("config", "*.yaml")):
        for f in sorted((root / folder).rglob(pattern), key=lambda f: f.relative_to(root).as_posix()):
            h.update(f.relative_to(root).as_posix().encode() + b"\0" + f.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:16]


def error_summary(sc: Scenario, exc: BaseException, usage: dict, seconds: float) -> dict:
    return {"scenario_id": sc.id, "category": _category(sc), "entity": sc.entity,
            "error": f"{type(exc).__name__}: {str(exc)[:300]}", "usage": usage, "seconds": round(seconds, 1)}


def run_scenario(sc: Scenario, *, client: LLMClient | None = None, budget: Budget | None = None,
                 root: Path | None = None, usage_path: Path | None = None, follow_up: dict | None = None,
                 command: str = "investigate", tag: str = "configured") -> dict:
    """One run in its own new folder, with its trace and result. ``follow_up`` (from ``approval.gate``): a reviewer sent
    the earlier package back, and this run gets their lead."""
    revision = follow_up["revision"] if follow_up else 1
    name = package_stem(sc.id, revision)
    run_id, run_dir = runs.new_run(name, root or runs_dir())
    record = {"run_id": run_id, "run_dir": str(run_dir), "started_at": datetime.now(timezone.utc).isoformat(),
              "command": command, "model_tag": tag, "agent_version": agent_version(), "revision": revision,
              "previous": follow_up["previous"] if follow_up else None}
    usage_path = usage_path or (client.trace_path if client else DEFAULT_TRACE_PATH)
    client = client or PacedClient(mode="live", trace_path=usage_path)
    fw = Firewall()
    tools = build_file_tools(sc.path, fw)
    orch = Orchestrator(client, tools, store=EvidenceStore(), firewall=fw, budget=budget or Budget(),
                        run_id=run_id, traces_dir=run_dir)
    start, t0 = usage_len(usage_path), time.perf_counter()
    try:
        res = orch.investigate(sc.alert, incident_id=name, lead=follow_up["lead"] if follow_up else None)
        used = usage_totals(read_usage(usage_path, start))
        s = summarize(sc, res, orch, used, time.perf_counter() - t0)
    except Exception as e:  # one failing scenario must not stop the others
        s = error_summary(sc, e, usage_totals(read_usage(usage_path, start)), time.perf_counter() - t0)
    s = {**s, **record}
    runs.save_result(s)
    return s


# ----------------------------------------------------------------------------- printing
def outcome_of_summary(s: dict) -> str:
    """ABSTAINED | NO_ACTION_NEEDED | PENDING_APPROVAL (also for summaries saved before ``outcome`` existed)."""
    if s.get("outcome"):
        return s["outcome"]
    return "NO_ACTION_NEEDED" if s.get("status") == "NO_ACTION_NEEDED" else ("ABSTAINED" if s.get("abstained") else "PENDING_APPROVAL")


def _first(x) -> str:
    return str(x).splitlines()[0][:160] if x else ""


def status_lines(s: dict) -> list[str]:
    """The status of a run, worded from what actually happened. The planner's free-text stop reason is deliberately
    not used here: it talks about hypotheses and posteriors and can disagree with the reported root cause."""
    outcome = outcome_of_summary(s)
    if outcome == "ABSTAINED":
        missing = "; ".join(_first(m) for m in s["missing_evidence"]) or "none listed"
        return [f"  status         : ABSTAINED - {_first(s['abstention_reason']) or 'no reason recorded'}",
                f"  missing evidence: {missing}"]
    if outcome == "NO_ACTION_NEEDED":
        ids = sorted({i for c in s.get("claims", []) for i in c["evidence_ids"]})
        return [f"  status         : NO_ACTION_NEEDED - a benign explanation was cited and upheld by the verifier "
                f"(evidence {', '.join(ids) or 'none'})"]
    return [f"  status         : PENDING_APPROVAL - awaiting a human decision; confidence {s['confidence']:.2f} "
            f"({s['confidence_band']}); cited evidence {', '.join(s['cited_evidence_ids']) or 'none'}",
            "  missing evidence: " + ("; ".join(_first(m) for m in s["missing_evidence"]) or "none")]


def remediation_lines(r: dict | None) -> list[str]:
    """The recommendation in brief; the approval package has the full text."""
    if not r:
        return []
    out = [f"  recommendation : {r['strategy'].replace('_', ' ')}, risk {r['risk']} (text only, nothing was applied)"]
    if (d := r.get("damage")) and d["kind"] != "none":
        out.append(f"    not repaired: {_first(d['not_repaired'])} Recovery: {d['recovery']}")
    for step in r["steps"]:
        text = _first(step["proposed_change"])
        out.append(f"    {step['order']}. {step['component']}: {_first(step['action'])}"
                   + (f" [{text}]" if step["mutates"] else f" [ask {step['request_to']}: {_first(step['request'])}]" if step.get("request") else ""))
    return out


def format_summary(s: dict) -> str:
    """The run in brief for a terminal. Control characters are removed: names and texts come from the incident folder."""
    return "\n".join("".join(ch if ch.isprintable() else " " for ch in line) for line in _summary(s).split("\n"))


def _summary(s: dict) -> str:
    if s.get("error"):
        u = s.get("usage") or {}
        return f"[{s['scenario_id']}] ERROR {s['error']}" + (f" ({u['requests']} requests)" if u else "")
    u = s["usage"]
    root = s["root_cause"] or "none (no root cause asserted)"
    lines = [
        f"=== {s['scenario_id']}  ({s['category'] + ', ' if s.get('category') else ''}entity {s['entity']})",
        f"  classification : triage={s['triage_verdict']}  is_incident={s['is_incident']}  failure_class={s['failure_class']}",
        f"  severity       : {s['severity']}",
        f"  root cause     : {root}",
        f"  confidence     : {s['confidence']:.2f} ({s['confidence_band']})",
        f"  abstained      : {'YES - ' + _first(s['abstention_reason']) if s['abstained'] else 'no'}",
        f"  cited evidence : {', '.join(s['cited_evidence_ids']) or 'none'}",
        *remediation_lines(s.get("remediation")),
        *status_lines(s),
        f"  usage          : {u['requests']} requests ({u['errors']} errors), {u['input_tokens']} in / "
        f"{u['output_tokens']} out tokens, {s['seconds']}s",
        f"  trace          : {s['trace_path']}",
    ]
    return "\n".join(lines)
