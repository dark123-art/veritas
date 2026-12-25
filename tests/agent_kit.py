"""Replay kit for agent tests: a scripted Provider (no live models) plus helpers to build quotes."""
from __future__ import annotations

import json
import re
import shutil
from datetime import timedelta
from pathlib import Path

import yaml

from veritas.bench.scenarios import by_category
from veritas.core.budget import Budget
from veritas.core.config import REQUIRED_ROLES, load_config
from veritas.core.evidence_store import EvidenceStore
from veritas.core.orchestrator import Orchestrator
from veritas.firewall import Firewall, Masker
from veritas.llm.client import LLMClient
from veritas.tools.adapters import build_file_tools

ENV = re.compile(r"<untrusted_data ([^>]*)>\n(.*?)\n</untrusted_data>", re.S)


def envelopes(prompt: str) -> list[dict]:
    out = []
    for attrs, content in ENV.findall(prompt):
        a = dict(re.findall(r'(\w+)="([^"]*)"', attrs))
        out.append({"id": a.get("evidence_id"), "attrs": a, "content": content})
    return out


def find(prompt: str, needle: str) -> dict:
    for e in envelopes(prompt):
        if e["id"] and needle in e["content"]:
            return e
    raise AssertionError(f"no evidence block contains {needle!r}")


def line(prompt: str, needle: str) -> str:
    e = find(prompt, needle)
    return next(l for l in e["content"].splitlines() if needle in l)


def ref(prompt: str, needle: str, quote: str | None = None, stance: str = "supports") -> dict:
    e = find(prompt, needle)
    return {"evidence_id": e["id"], "quote": quote or line(prompt, needle), "stance": stance}


class ScriptedProvider:
    """Answers each role from ``script[role]``: a callable (prompt, n) -> dict | str, or a list consumed in order."""

    def __init__(self, script: dict):
        self.script = script
        self.calls: list[dict] = []
        self.counts: dict[str, int] = {}

    def create(self, *, model, system, messages, tools, max_tokens, temperature, top_p):
        role = re.search(r"You are the (\S+) component", system).group(1)
        n = self.counts.get(role, 0)
        self.counts[role] = n + 1
        prompt = "\n".join(m["content"] for m in messages if m["role"] == "user")
        self.calls.append({"role": role, "n": n, "prompt": prompt, "system": system})
        s = self.script[role]
        out = s(prompt, n) if callable(s) else s[min(n, len(s) - 1)]
        text = out if isinstance(out, str) else json.dumps(out)
        return {"text": text, "tool_calls": [], "input_tokens": 100, "output_tokens": 50, "stop_reason": "end_turn"}

    def prompts(self, role: str | None = None) -> list[str]:
        return [c["prompt"] for c in self.calls if role is None or c["role"] == role]


def make_cfg(tmp: Path):
    d = {"version": 1, "calibration_version": "test-cal", "roles": {
        r: {"model": f"pinned-{r}-2026-01-01", "temperature": 0.0, "top_p": 1.0, "seed": i + 1}
        for i, r in enumerate(REQUIRED_ROLES)}}
    tmp.mkdir(parents=True, exist_ok=True)
    p = tmp / "models.yaml"
    p.write_text(yaml.safe_dump(d), encoding="utf-8")
    return load_config(p)


def run_agent(category: str, script: dict, tmp: Path, *, budget: Budget | None = None,
              scenario_dir: Path | None = None, incident: str = "inc-test"):
    sc = by_category(category)
    fw = Firewall(Masker(b"t" * 32))
    tools = build_file_tools(scenario_dir or sc.path, fw)
    provider = ScriptedProvider(script)
    client = LLMClient(make_cfg(tmp), mode="live", provider=provider, trace_path=tmp / "usage.jsonl",
                       cache_dir=tmp / "cache", masker=fw.masker)
    orch = Orchestrator(client, tools, store=EvidenceStore(), firewall=fw, budget=budget or Budget(),
                        run_id="run-test", traces_dir=tmp / "traces")
    res = orch.investigate(sc.alert, incident_id=incident)
    return res, provider, orch, sc


def copy_scenario(sc, dest: Path, replace: dict[str, dict[str, str]] | None = None) -> Path:
    shutil.copytree(sc.path, dest)
    for fname, subs in (replace or {}).items():
        p = dest / fname
        t = p.read_text(encoding="utf-8")
        for a, b in subs.items():
            assert a in t
            t = t.replace(a, b)
        p.write_text(t, encoding="utf-8")
    return dest


# ---- generic role responders -------------------------------------------------------------
def triage_incident(prompt, n):
    return {"verdict": "incident", "severity": "sev2", "impact": {}, "benign_explanations": [],
            "initial_class_priors": {"auth_permissions_connectivity": 0.3, "pipeline": 0.2,
                                     "schema_contract": 0.2, "sql_transform": 0.2, "unknown": 0.1},
            "rationale": "signal reports a failing or anomalous entity", "missing_evidence": []}


def _h(i, cls, stmt, probes=("error_cluster",), prior=0.2):
    return {"id": f"H-{i}", "failure_class": cls, "statement": stmt, "mechanism": f"{stmt} -> symptom",
            "predicted_if_true": [f"evidence of {stmt}"], "refuted_if": [f"no evidence of {stmt}"],
            "discriminating_probes": [{"probe": p, "params": {}} for p in probes], "prior": prior}


def five_hypotheses(prompt, n):
    return {"hypotheses": [
        _h(1, "auth_permissions_connectivity", "a permission was removed", ("iam_change_events",), 0.25),
        _h(2, "schema_contract", "an upstream schema changed", ("schema_diff",)),
        _h(3, "sql_transform", "a transform change altered row counts", ("volume_vs_baseline", "change_timeline")),
        _h(4, "pipeline", "the job runtime failed", ("run_history",)),
        _h(5, "unknown", "something not covered by the other hypotheses", ("change_timeline",), 0.15)]}


def why_not_all(prompt, selected, quote_needle):
    out = []
    for i in range(1, 7):  # H-6 is the benign hypothesis the code adds
        if f"H-{i}" == selected:
            continue
        out.append({"hypothesis_id": f"H-{i}", "text": f"Why not H-{i}: the cited evidence points elsewhere",
                    "refs": [ref(prompt, quote_needle)], "ruled_out": True})
    return out


def remediator_for(component, change="old -> new", /, **over):
    """A well-formed recommendation reply: one reversible change to ``component``, justified by the root-cause claim."""
    step = {"phase": "immediate", "component_kind": "infrastructure", "component": component, "repository": None,
            "action": "Restore the earlier state", "proposed_change": change, "mutates": True, "reversible": True,
            "rollback": "Set the new state again", "validation": "Read the component and confirm its state",
            "justification": "The cited claim shows that this change caused the failure", "claim_ids": ["C-004"], **over}

    def reply(prompt, n):
        return {"summary": "Undo the change that caused the failure.", "strategy": "rollback", "steps": [step],
                "risk": "medium", "risks": ["The change may have been intended"], "data_loss_possible": False,
                "preconditions": ["Confirm that the change was not intended"],
                "alternatives_considered": ["Waiting: the failure continues"]}
    return reply


def iso(dt):
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def window(sc, back_h=24):
    return {"window_start": iso(sc.onset - timedelta(hours=back_h)), "window_end": iso(sc.onset + timedelta(hours=1))}
