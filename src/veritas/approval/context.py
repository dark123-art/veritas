"""The parts of an approval package that describe the investigation itself: signal, dependencies, timeline,
hypotheses and activities. Built by code from stored evidence and the reasoning trace; no model is called.

``live_context`` is used when a run finishes. ``saved_context`` serves results saved without it: it reads the run's
trace and re-reads the alert and lineage from the incident folder through the same read-only code a run uses.
Anything neither holds is left out (None), and the package reports it as not available.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from ..core.evidence_store import EvidenceStore
from ..firewall import Firewall
from ..probes import REGISTRY, run_probe
from ..reasoning.ingress import normalize_signal
from ..tools.adapters import build_file_tools
from ..tools.adapters._base import parse_ts

MAX_TIMELINE = 200
MAX_RECORD = 200
FAILED_PREFIX = "probe failed"  # the orchestrator's reason for a probe that ran and raised


def read_trace(path: Path | str | None) -> list[dict]:
    p = Path(path) if path else None
    if not p or not p.is_file():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").split("\n") if line.strip()]


def trace_matches(events: list[dict], s: dict) -> bool:
    """True if the trace is the one this result came from (a later run of the same folder overwrites a trace)."""
    last = {e["event"]: e for e in events}
    if "run_end" not in last:
        return False
    if "diagnosis" in last and "calibration" in last:
        claims = [[c["id"], c["status"]] for c in s.get("claims", [])]
        return ([[c[0], c[2]] for c in last["diagnosis"]["claims"]] == claims
                and round(last["calibration"]["confidence"], 4) == round(s["confidence"], 4))
    return last["run_end"].get("outcome") == s.get("outcome")


# ----------------------------------------------------------------------------- activities
def _probe_row(e: dict, stage: str, probe: dict, ran: bool) -> dict:
    reason = probe.get("reason")
    executed = ran or str(reason).startswith(FAILED_PREFIX)
    return {"ts": e["ts"], "stage": stage, "probe": probe["probe"], "params": probe.get("params"),
            "result": "ran" if ran else ("failed" if executed else "refused"),
            "evidence_ids": probe.get("evidence_ids", []), "reason": reason}


def activities(events: list[dict]) -> dict | None:
    """Probes run (each is one tool call against the budget) and the investigation stages, in trace order."""
    if not events:
        return None
    probes, stages = [], []
    for e in events:
        kind, note = e["event"], ""
        if kind == "baseline_probe":
            probes.append(_probe_row(e, "baseline", e, e["ok"]))
            continue
        if kind == "untested_probe":
            probes.append(_probe_row(e, "code: untested", e, e["ok"]))
            continue
        if kind == "verifier_probe":
            probes.append(_probe_row(e, "verifier", e, e["ok"]))
            continue
        if kind == "triage":
            note = f"verdict {e.get('verdict')}, severity {e.get('severity')}"
        elif kind == "suspect_tests":
            note = f"{e.get('candidates')} possible causes tested by code"
        elif kind == "suspect_verdict":
            note = f"the cause named by the diagnosis: {e.get('result')}"
        elif kind == "hypotheses":
            note = f"{len(e.get('hypotheses', []))} hypotheses generated"
        elif kind == "step":
            probes += [_probe_row(e, f"step {e['step']}", p, True) for p in e.get("probes_run", [])]
            probes += [_probe_row(e, f"step {e['step']}", p, False) for p in e.get("probes_refused", [])]
            note = (f"step {e['step']}: {e.get('action')}; {len(e.get('updates_applied', []))} posterior updates "
                    f"accepted, {len(e.get('updates_rejected', []))} rejected")
        elif kind == "diagnosis":
            note = f"round {e.get('round')}: {len(e.get('claims', []))} claims"
        elif kind == "verifier":
            note = f"round {e.get('round')}: verdict {e.get('verdict') or 'none'}"
        elif kind == "benign_verified":
            note = f"verdict {e.get('verdict')}"
        elif kind == "calibration":
            note = f"confidence {e.get('confidence')} ({e.get('band')})"
        elif kind == "run_end":
            note = f"outcome {e.get('outcome')}"
        stages.append({"ts": e["ts"], "stage": kind, "detail": note})
    return {"tool_calls": sum(1 for p in probes if p["result"] != "refused"), "probes": probes, "stages": stages}


# ----------------------------------------------------------------------------- hypotheses
def hypotheses_evaluated(events: list[dict], objects: list | None = None) -> list[dict] | None:
    """Each hypothesis with its prior, final posterior, rank and the evidence behind accepted updates.
    ``objects`` (live runs only) supplies the statements; the trace does not record them."""
    start = next((e for e in events if e["event"] == "hypotheses"), None)
    if start is None:
        return None
    final = {h: p for h, _, p in start["hypotheses"]}
    updates: dict[str, list[str]] = {}
    count: dict[str, int] = {}
    for e in events:
        if e["event"] == "step":
            final.update(e.get("posteriors", {}))
            for u in e.get("updates_applied", []):
                updates.setdefault(u["hypothesis_id"], []).extend(u["evidence"])
                count[u["hypothesis_id"]] = count.get(u["hypothesis_id"], 0) + 1
    text = {h.id: h for h in objects or []}
    order = sorted(final, key=lambda h: -final[h])
    out = []
    for hid, failure_class, prior in start["hypotheses"]:
        rank = order.index(hid) + 1
        h = text.get(hid)
        out.append({"id": hid, "failure_class": failure_class, "benign": hid in start.get("benign", []),
                    "statement": h.statement if h else None, "mechanism": h.mechanism if h else None,
                    "prior": prior, "final_posterior": final[hid], "rank": rank,
                    "accepted_updates": count.get(hid, 0),
                    "update_evidence_ids": sorted(set(updates.get(hid, []))),
                    "outcome": ("leading hypothesis" if rank == 1 else f"ranked {rank} of {len(order)}")
                    + " by final posterior; not formally confirmed or refuted"})
    return sorted(out, key=lambda h: h["rank"])


# ----------------------------------------------------------------------------- evidence-derived
def _records(content: str) -> list[tuple[str, dict]]:
    out = []
    for line in content.split("\n"):
        if line.startswith("{"):
            try:
                out.append((line, json.loads(line)))
            except ValueError:
                pass
    return out


def timeline(signal: dict | None, evidence: dict[str, str], scope: str) -> dict:
    """Timestamped records found in the given evidence (id -> masked content), oldest first."""
    found: dict[str, tuple[datetime, str, str]] = {}
    for eid, content in evidence.items():
        if eid == "E-0000":
            continue
        for line, r in _records(content):
            stamp = r.get("ts") or r.get("start_ts") or r.get("first_seen")
            try:
                at = parse_ts(stamp) if stamp else None
            except (ValueError, TypeError):
                at = None
            if at and line not in found:
                found[line] = (at, str(stamp), eid)
    rows = [{"ts": s, "evidence_id": eid, "record": line[:MAX_RECORD] + ("…" if len(line) > MAX_RECORD else "")}
            for line, (_, s, eid) in sorted(found.items(), key=lambda kv: kv[1][0])]
    if signal and signal.get("onset"):
        onset = parse_ts(signal["onset"])
        at = next((i for i, r in enumerate(rows) if parse_ts(r["ts"]) > onset), len(rows))
        rows.insert(at, {"ts": signal["onset"], "evidence_id": "E-0000", "record": "alert onset"})
    return {"scope": scope, "omitted": max(0, len(rows) - MAX_TIMELINE), "events": rows[-MAX_TIMELINE:]}


def dependencies(entity: str, evidence: list) -> dict | None:
    """Upstream and downstream of the alerting entity, from the lineage probe's evidence."""
    out: dict = {"alerting_entity": entity}
    for e in evidence:
        direction = e.tool.rsplit(".", 1)[-1]
        if e.probe.startswith("lineage@") and e.request.get("entity", entity) == entity \
                and direction in ("upstream", "downstream"):
            out[direction] = {"observability": e.observability.value, "evidence_id": e.id,
                              "components": [{k: r[k] for k in ("entity", "depth", "via", "kind") if k in r}
                                             for _, r in _records(e.content)]}
    return out if len(out) > 1 else None


def _signal(content: str) -> dict | None:
    try:
        return json.loads(content)
    except ValueError:
        return None


# ----------------------------------------------------------------------------- entry points
def live_context(entity: str, evidence: list, events: list[dict], hypotheses: list) -> dict:
    e0 = next((e for e in evidence if e.id == "E-0000"), None)
    signal = _signal(e0.content) if e0 else None
    return {"source": "recorded during the run", "signal": signal,
            "components": dependencies(entity, evidence),
            "timeline": timeline(signal, {e.id: e.content for e in evidence}, "all evidence collected by the run"),
            "hypotheses": hypotheses_evaluated(events, hypotheses), "activities": activities(events)}


def saved_context(s: dict, incident_dir: Path | None, trace_paths: list[Path]) -> dict:
    events = next((ev for ev in map(read_trace, trace_paths) if ev and trace_matches(ev, s)), [])
    signal = components = None
    if incident_dir and (incident_dir / "alert.json").is_file():
        fw = Firewall()
        alert = json.loads((incident_dir / "alert.json").read_text(encoding="utf-8-sig"))
        sig, draft = normalize_signal(alert, "replay", fw)
        if sig.entity == s["entity"]:
            signal = _signal(draft.content)
            if any(e["event"] == "baseline_probe" and e["probe"] == "lineage" and e["ok"] for e in events):
                probe = REGISTRY["lineage"]
                params = probe.Params(run_id="replay", entity=sig.entity, window_start=sig.onset, window_end=sig.onset)
                found = run_probe(probe, params, build_file_tools(incident_dir, fw), EvidenceStore())
                components = dependencies(sig.entity, found)
                for part in ("upstream", "downstream"):
                    if components and part in components:
                        components[part]["evidence_id"] = None  # IDs of the replay are not the run's IDs
    stored = {i: e["content"] for i, e in (s.get("claim_evidence") or {}).items()}
    return {"source": "rebuilt from the saved result, its trace and the incident's input files", "signal": signal,
            "components": components,
            "timeline": timeline(signal, stored, "only the evidence referenced by a claim; the run's other evidence "
                                                 "was not saved"),
            "hypotheses": hypotheses_evaluated(events), "activities": activities(events)}
