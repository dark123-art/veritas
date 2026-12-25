"""Investigation orchestrator: a deterministic state machine with LLMs at the decision points.

triage -> hypotheses -> [select probes -> run -> update posteriors]* -> diagnose -> verify -> calibrate

Nothing here knows about any particular incident or failure class: probes, hypotheses and stop rules
come from the registry, the LLM roles and the budget.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from ..firewall import Firewall
from ..llm.client import LLMClient
from ..models import (Claim, ClaimStatus, ClaimType, Diagnosis, EvidenceRef, FailureClass, Hypothesis, Observability,
                      Onset, ProbeCall, ProbeRequest, Remediation, StepDecision, SuspectReport, SuspectVerdict, TriageResult,
                      VerifierReport, WhyNot)
from ..probes import REGISTRY, InvestigationContext, ProbeError, run_probe
from ..reasoning import calibrator, diagnoser, hypotheses as hyp_mod, step_selector, triage as triage_mod, verifier
from ..reasoning import remediation as remediation_mod
from ..reasoning import suspects as suspects_mod
from ..reasoning.benign import why_not_benign
from ..reasoning.common import LLMOutputError
from ..reasoning.link import check_link
from ..reasoning.ingress import Signal, normalize_signal
from ..tools.adapters._base import iso, parse_ts
from ..tools.readonly import ReadOnlyTools
from ..validator import validate_claims
from .budget import Budget
from .evidence_store import EvidenceStore
from .missing import prune_satisfied

TRACES_DIR = Path(__file__).resolve().parents[3] / "traces"
# collected in every run before triage. The logs are here so that no plan can end without having read them.
BASELINE_PROBES = ("run_history", "lineage", "error_cluster")
# what changed recently: these cover every component at once
RECENT_CHANGE_PROBES = ("change_timeline", "iam_change_events")
# ... and these compare one component with its earlier state: run for the failing one and its direct neighbours
COMPONENT_CHANGE_PROBES = ("schema_diff",)
# how the failing component compares with its own past and with related jobs: what the tests of a suspect need
COMPARISON_PROBE = "related_components"
CHANGE_LOOKBACK = timedelta(days=30)  # a problem can begin long before its alert, and a change can act late
MAX_NEIGHBOURS = 4
MAX_NAMES = 8  # names offered when a check is refused
DEFAULT_LOOKBACK = timedelta(hours=24)
DEFAULT_LOOKAHEAD = timedelta(hours=1)
MAX_STALLS = 2
LEAD_POSTERIOR, LEAD_MARGIN = 0.8, 0.3  # the planner's own stop rule: a hypothesis clearly leads
MAX_UNTESTED = 3
BENIGN_POSTERIOR = 0.6  # a benign hypothesis must lead with at least this posterior to be put forward as the answer


def outcome_of(status: str, abstained: bool) -> str:
    """What happened, for display: ABSTAINED | NO_ACTION_NEEDED | PENDING_APPROVAL. ``status`` itself keeps its
    gate meaning (every package waits for a human); this only reports the outcome of the investigation."""
    if status == "NO_ACTION_NEEDED":
        return "NO_ACTION_NEEDED"
    return "ABSTAINED" if abstained else "PENDING_APPROVAL"


@dataclass
class InvestigationResult:
    run_id: str
    diagnosis: Diagnosis
    claims: list[Claim]
    hypotheses: list[Hypothesis]
    remediation: Remediation | None
    triage: TriageResult | None
    verifier: VerifierReport | None
    evidence_ids: list[str]
    trace_path: Path
    stop_reason: str
    status: str  # PENDING_APPROVAL | NO_ACTION_NEEDED (the human gate decides everything after)
    budget_used: dict = field(default_factory=dict)
    suspects: SuspectReport | None = None  # the tests that code ran on every possible cause

    @property
    def outcome(self) -> str:
        return outcome_of(self.status, self.diagnosis.abstained)


class Tracer:
    """Append-only JSONL reasoning trace, masked before it is written. It never replaces an earlier trace."""

    def __init__(self, path: Path, fw: Firewall):
        self.path, self.fw, self.n = path, fw, 0
        path.parent.mkdir(parents=True, exist_ok=True)
        path.open("x", encoding="utf-8").close()

    def emit(self, event: str, **data: Any) -> None:
        self.n += 1
        rec = self.fw.masker.mask_obj({"n": self.n, "ts": datetime.now(timezone.utc).isoformat(),
                                       "event": event, **json.loads(json.dumps(data, default=str))})
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


class Orchestrator:
    def __init__(self, client: LLMClient, tools: ReadOnlyTools, *, store: EvidenceStore | None = None,
                 firewall: Firewall | None = None, budget: Budget | None = None, run_id: str = "run-1",
                 traces_dir: Path | str | None = None, registry: dict | None = None):
        self.client, self.tools = client, tools
        self.store = store or EvidenceStore()
        self.fw = firewall or Firewall()
        self.budget = budget or Budget()
        self.run_id = run_id
        self.traces_dir = Path(traces_dir) if traces_dir else TRACES_DIR
        self.registry = registry if registry is not None else REGISTRY
        self.catalog = step_selector.probe_catalog(self.registry)
        self.inventory: set[str] = set()
        self.history: list[dict] = []  # executed probes: name, params, evidence ids
        self._seen: set[str] = set()
        self.refusals: list[dict] = []  # checks that did not run, with the reason, for the planner
        self._probe_obs: dict[str, dict[str, list[Observability]]] = {}  # probe -> component -> results
        self._support: dict[str, dict[tuple[str, str], EvidenceRef]] = {}  # hypothesis id -> cited supporting refs
        self.lead: dict | None = None  # a reviewer's request, for follow-up runs only
        self.suspects: SuspectReport | None = None
        self.onset: datetime
        self.entity: str
        self.tr: Tracer

    # ------------------------------------------------------------------ probes
    def _key(self, name: str, params: dict) -> str:
        p = {k: v for k, v in params.items() if k != "run_id"}
        return hashlib.sha256(json.dumps([name, p], sort_keys=True, default=str).encode()).hexdigest()

    def neighbours(self) -> list[str]:
        """Components directly up- or downstream of the failing one, from the dependency records already collected."""
        out: dict[str, None] = {}
        for ev in self.store.list(self.run_id):
            if ev.tool.startswith("lineage.") and ev.request.get("entity") == self.entity:
                for line in ev.content.split("\n"):
                    try:
                        r = json.loads(line)
                    except ValueError:
                        continue
                    if isinstance(r, dict) and r.get("depth") == 1 and isinstance(r.get("entity"), str):
                        out[r["entity"]] = None
        return list(out)

    def related_names(self, name: str) -> list[str]:
        """Known components a refused or empty check may have meant: those that share a part of the name, then the failing
        component and its direct neighbours."""
        def parts(n: str) -> set[str]:
            return {p for p in re.split(r"[./:]", n.lower()) if len(p) >= 3}
        shared = [n for n in sorted(self.inventory) if parts(n) & parts(name)]
        return [n for n in dict.fromkeys([*shared, self.entity, *self.neighbours()]) if n != name][:MAX_NAMES]

    def run_probe_request(self, name: str, params: dict) -> dict:
        """Guarded probe execution. Returns {'ok', 'evidence_ids' | 'reason'}; never raises. The planner sees refusals."""
        res = self._run_probe_request(name, params)
        if not res["ok"]:
            self.refusals.append({"probe": name, "params": params, "not_run": res["reason"]})
        return res

    def _run_probe_request(self, name: str, params: dict) -> dict:
        probe = self.registry.get(name)
        if probe is None:
            return {"ok": False, "reason": f"unknown probe {name!r}"}
        p = dict(params or {})
        p["run_id"] = self.run_id  # an LLM can never choose the run
        p.setdefault("entity", self.entity)
        p.setdefault("window_start", self.onset - DEFAULT_LOOKBACK)
        p.setdefault("window_end", self.onset + DEFAULT_LOOKAHEAD)
        try:
            model = probe.Params(**p)
        except (ValidationError, ValueError, TypeError) as e:
            return {"ok": False, "reason": f"invalid params: {str(e)[:300]}"}
        key = self._key(name, json.loads(model.model_dump_json()))
        if key in self._seen:
            ids = next((h["evidence_ids"] for h in self.history if self._key(h["probe"], h["params"]) == key), [])
            return {"ok": False, "reason": "duplicate probe call (identical probe and params)"
                    + (f"; its result is {', '.join(ids)}" if ids else "")}
        if name in RECENT_CHANGE_PROBES and (ids := self._covered(name, model)):
            return {"ok": False, "reason": f"duplicate probe call: a longer period was already searched; its result is {', '.join(ids)}"}
        if self.budget.tools_left() <= 0:
            return {"ok": False, "reason": "tool-call budget exhausted"}
        unknown = [e for e in model.entities() if e not in self.inventory]
        if unknown:
            return {"ok": False, "reason": f"entities not in inventory: {unknown}. Use a known name instead, such as: "
                    + ", ".join(n for e in unknown for n in self.related_names(e))}
        ctx = InvestigationContext(self.run_id, self.entity, self.onset, frozenset(self.inventory))
        try:
            evs = run_probe(probe, model, self.tools, self.store, ctx)
        except ProbeError as e:  # guard rejection (inventory, applicability): nothing ran
            return {"ok": False, "reason": str(e)}
        except Exception as e:  # adapter failure: it ran, so it counts, and it is never retried
            self._seen.add(key)
            self.budget.charge_tool()
            return {"ok": False, "reason": f"probe failed: {type(e).__name__}: {str(e)[:200]}"}
        self._seen.add(key)
        self.budget.charge_tool()
        for ev in evs:
            self.inventory.update(ev.entities)
            self._probe_obs.setdefault(name, {}).setdefault(model.entity, []).append(ev.observability)
        ids = [e.id for e in evs]
        entry = {"probe": name, "params": json.loads(model.model_dump_json(exclude={"run_id"})), "evidence_ids": ids}
        if evs and all(e.observability is not Observability.FOUND for e in evs):
            entry["nothing_found"] = (f"nothing was found for {model.entity}. If that name is the wrong kind of component for "
                                      f"this check, other known names are: {', '.join(self.related_names(model.entity))}")
        self.history.append(entry)
        return {"ok": True, "evidence_ids": ids}

    def _covered(self, name: str, model: Any) -> list[str]:
        """The result of an earlier search for the same thing over a period that includes this one."""
        want = json.loads(model.model_dump_json(exclude={"run_id"}))
        for h in self.history:
            p = h["params"]
            if h["probe"] == name and all(p.get(k) == v for k, v in want.items() if not k.startswith("window_")) and \
                    parse_ts(p["window_start"]) <= model.window_start and parse_ts(p["window_end"]) >= model.window_end:
                return h["evidence_ids"]
        return []

    def _recent_changes(self) -> list[str]:
        """What changed around the failing component and its direct neighbours, checked in every run."""
        plan = [(n, self.entity) for n in RECENT_CHANGE_PROBES if n in self.registry]
        at = self.onset + DEFAULT_LOOKAHEAD
        for n in COMPONENT_CHANGE_PROBES:
            if n in self.registry:
                plan += [(n, c) for c in [self.entity, *self.neighbours()[:MAX_NEIGHBOURS]]
                         if self.registry[n].records_exist(c, at, self.tools)]
        out: list[str] = []
        unreadable: set[str] = set()
        for name, component in plan:
            if name in unreadable:  # the source is closed to us, whichever component is asked for
                continue
            params: dict = {} if component == self.entity else {"entity": component}
            if name in RECENT_CHANGE_PROBES:
                params["window_start"] = (self.onset - CHANGE_LOOKBACK).isoformat()
            res = self.run_probe_request(name, params)
            self.tr.emit("baseline_probe", probe=name, params={"entity": component}, **res)
            ids = res.get("evidence_ids", [])
            if ids and all(self.store.get(i).observability is Observability.NOT_OBSERVABLE for i in ids):
                unreadable.add(name)
            out += ids
        if COMPARISON_PROBE in self.registry:
            res = self.run_probe_request(COMPARISON_PROBE, {})
            self.tr.emit("baseline_probe", probe=COMPARISON_PROBE, params={"entity": self.entity}, **res)
            out += res.get("evidence_ids", [])
        return out

    def _test_suspects(self) -> SuspectReport:
        """Test every possible cause against what is recorded so far. Code only."""
        try:
            r = suspects_mod.examine(self.entity, self.onset, self.store.list(self.run_id))
        except Exception as e:  # records of an unexpected form: the cause then counts as not tested, never as passed
            self.tr.emit("suspect_tests_error", error=type(e).__name__)
            r = SuspectReport(onset=Onset(known=False), note=f"The tests could not be run on these records ({type(e).__name__}).")
        if r != self.suspects:
            self.suspects = r
            self.tr.emit("suspect_tests", candidates=len(r.candidates), report=r.model_dump(mode="json"))
        return r

    def _judge(self, out: diagnoser.DiagnosisOutcome) -> SuspectVerdict | None:
        """How the cause that this diagnosis names did in the tests."""
        root = out.draft.root_cause_claim_id
        if root is None or self.suspects is None:
            return None
        evidence = {e.id: e for e in self.store.list(self.run_id)}
        linked = check_link(root, out.report.claims, evidence, self.entity).shown
        try:
            v = suspects_mod.judge(self.suspects, root, out.report.claims, evidence, self.entity, linked)
        except Exception as e:
            self.tr.emit("suspect_tests_error", error=type(e).__name__)
            v = SuspectVerdict(result="untested", gaps=["The suspected cause could not be tested: the test could not read its records"])
        self.tr.emit("suspect_verdict", **v.model_dump(mode="json"))
        return v

    def _verifier_probes(self, reqs: list[ProbeCall]) -> list[str]:
        out: list[str] = []
        for r in reqs:
            res = self.run_probe_request(r.probe, r.params)
            self.tr.emit("verifier_probe", probe=r.probe, params=r.params, **res)
            out += res.get("evidence_ids", [])
        return out

    # ------------------------------------------------------------------ main
    def investigate(self, alert: dict, incident_id: str | None = None, lead: dict | None = None) -> InvestigationResult:
        """``lead``: a reviewer's request after an earlier run. It steers what is checked; it is never evidence."""
        self.lead = self.fw.masker.mask_obj(lead) if lead else None
        sig, draft = normalize_signal(alert, self.run_id, self.fw)
        self.entity, self.onset = sig.entity, sig.onset
        self.tr = Tracer(self.traces_dir / f"{incident_id or self.run_id}.jsonl", self.fw)
        e0 = self.store.append(draft)
        self.inventory.add(sig.entity)
        self.tr.emit("run_start", run_id=self.run_id, signal_evidence=e0.id, flags=e0.injection_flags,
                     budget=self.budget.remaining())
        if self.lead:
            self.tr.emit("reviewer_lead", **self.lead)
        base_ids = [e0.id]
        for name in BASELINE_PROBES:
            if name in self.registry:
                res = self.run_probe_request(name, {})
                base_ids += res.get("evidence_ids", [])
                self.tr.emit("baseline_probe", probe=name, **res)
        base_ids += self._recent_changes()
        baseline = [self.store.get(i) for i in base_ids]
        self._test_suspects()

        try:
            tri, notes = triage_mod.triage(self.client, sig.raw, baseline, self.store, self.run_id, self.budget,
                                            suspects=suspects_mod.section(self.suspects))
        except LLMOutputError as e:
            return self._abstain_early(sig, "triage", e, None)
        self.tr.emit("triage", verdict=tri.verdict, severity=tri.severity, notes=notes,
                     rationale=tri.rationale, injection_notes=tri.injection_notes)

        if tri.verdict == "not_incident" and not self.lead:  # a reviewer asked for more: do not stop at triage
            res = self._benign_path(sig, tri)
            if res is not None:
                return res
        if tri.verdict == "uncertain":
            self.budget = self.budget.scaled(0.5)

        # ---- hypotheses
        try:
            hyps = hyp_mod.generate(self.client, tri, baseline, sorted(self.inventory), self.catalog, self.budget,
                                    lead=self.lead, suspects=suspects_mod.section(self.suspects))
        except LLMOutputError as e:
            return self._abstain_early(sig, "hypothesis generation", e, tri)
        self.tr.emit("hypotheses", hypotheses=[(h.id, h.failure_class.value, round(h.posterior, 3)) for h in hyps],
                     benign=[h.id for h in hyps if h.kind == "benign"])

        # ---- investigation loop
        hyps, missing, stop_reason = self._loop(hyps, base_ids)
        evidence = self.store.list(self.run_id)

        # ---- the benign hypothesis may end the run, but only through the same verified, cited path as triage
        top = max(hyps, key=lambda h: h.posterior)
        if top.kind == "benign" and top.posterior >= BENIGN_POSTERIOR and self._support.get(top.id):
            res = self._benign_from(sig, tri, top.statement, list(self._support[top.id].values()), hyps)
            if res is not None:
                return res

        # ---- diagnose, verify (one re-diagnosis round on a refutation), calibrate
        return self._conclude(sig, tri, hyps, evidence, missing, stop_reason)

    # ------------------------------------------------------------------ loop
    def _loop(self, hyps: list[Hypothesis], new_ids: list[str]) -> tuple[list[Hypothesis], list[str], str]:
        missing: list[str] = []
        seen_ids: set[str] = set()
        stalls = 0
        stop = "step budget exhausted"
        while True:
            why = self.budget.exhausted_reason()
            if why:
                stop = why
                break
            self.budget.steps += 1
            new = [self.store.get(i) for i in new_ids]
            ledger = [e for e in self.store.list(self.run_id) if e.id in seen_ids]
            try:
                dec = step_selector.select_step(self.client, hyps, ledger, new, [*self.history, *self.refusals], self.catalog,
                                                sorted(self.inventory), self.budget, lead=self.lead,
                                                suspects=suspects_mod.section(self._test_suspects()))
            except LLMOutputError as e:
                stop = f"step selector failed: {e}"
                break
            seen_ids.update(new_ids)
            hyps, applied, rejected = hyp_mod.apply_updates(hyps, dec, self.store, self.run_id)
            ok_ids = {a["hypothesis_id"] for a in applied}
            for u in dec.updates:  # remember what each accepted update cited, for the benign path
                if u.hypothesis_id in ok_ids:
                    for r in u.refs:
                        if r.stance == "supports":
                            self._support.setdefault(u.hypothesis_id, {})[(r.evidence_id, r.quote)] = r
            missing += [m for m in dec.missing_evidence if m not in missing]
            ran, refused = [], []
            new_ids = []
            if dec.action == "probe":
                for pc in dec.probes[:3]:
                    res = self.run_probe_request(pc.probe, pc.params)
                    (ran if res["ok"] else refused).append({"probe": pc.probe, "params": pc.params, **res})
                    new_ids += res.get("evidence_ids", [])
            self.tr.emit("step", step=self.budget.steps, action=dec.action, stop_reason=dec.stop_reason,
                         updates_applied=applied, updates_rejected=rejected, probes_run=ran,
                         probes_refused=refused, posteriors={h.id: round(h.posterior, 4) for h in hyps},
                         injection_notes=dec.injection_notes, budget=self.budget.remaining())
            if dec.action == "stop" and (extra := self._untested(hyps)):
                new_ids = self._run_untested(extra)
                if new_ids:
                    continue
            if dec.action == "stop":
                stop = dec.stop_reason or "planner stopped"
                break
            if not ran:
                stalls += 1
                if stalls >= MAX_STALLS:
                    stop = "no new probe could be run (duplicates, refusals or budget)"
                    break
            else:
                stalls = 0
            if self.budget.tools_left() <= 0 and not new_ids:
                stop = "tool-call budget exhausted"
                break
        return hyps, missing, stop

    def _untested(self, hyps: list[Hypothesis]) -> list[ProbeRequest]:
        """If no hypothesis clearly leads, or code had fewer than two candidates to test: the tests that the leading
        ones named for themselves and that never ran."""
        faults = sorted((h for h in hyps if h.kind == "fault" and h.failure_class is not FailureClass.UNKNOWN),
                        key=lambda h: -h.posterior)
        ranked = sorted((h.posterior for h in hyps), reverse=True)
        compared = self.suspects is None or len(self.suspects.candidates) >= 2
        if compared and ranked and ranked[0] >= LEAD_POSTERIOR and ranked[0] - (ranked[1] if len(ranked) > 1 else 0.0) >= LEAD_MARGIN:
            return []
        ran = {h["probe"] for h in self.history}
        todo: dict[str, ProbeRequest] = {}
        for h in faults[:MAX_UNTESTED]:
            for p in h.discriminating_probes:
                if p.probe not in ran:
                    todo.setdefault(p.probe, p)
        return list(todo.values())[:MAX_UNTESTED]

    def _run_untested(self, requests: list[ProbeRequest]) -> list[str]:
        out: list[str] = []
        for r in requests:
            res = self.run_probe_request(r.probe, r.params)
            if not res["ok"] and r.params:
                res = self.run_probe_request(r.probe, {})  # the planned parameters were refused: use the defaults
            self.tr.emit("untested_probe", probe=r.probe, params=r.params, **res)
            out += res.get("evidence_ids", [])
        return out

    # ------------------------------------------------------------------ conclusion
    def _conclude(self, sig: Signal, tri: TriageResult, hyps: list[Hypothesis], evidence, missing: list[str],
                  stop_reason: str) -> InvestigationResult:
        inv = frozenset(self.inventory)
        sig_json, tri_json = sig.raw, tri.model_dump(mode="json")
        feedback = ""
        out = vrep = None
        cleared: set[str] = set()
        disputed = False
        objected = refuted = False  # the tests and the verifier may each send a diagnosis back once
        verdict: SuspectVerdict | None = None
        self._test_suspects()
        try:
            for round_no in (1, 2, 3):
                out = diagnoser.diagnose(self.client, signal_json=sig_json, triage_json=tri_json, hyps=hyps,
                                         evidence=self.store.list(self.run_id), store=self.store, run_id=self.run_id,
                                         inventory=inv, budget=self.budget, feedback=feedback,
                                         suspects=suspects_mod.section(self.suspects))
                self.tr.emit("diagnosis", round=round_no, repaired=out.repaired, dropped=out.dropped,
                             root_note=out.root_note,
                             drop_reasons=out.drop_reasons, root=out.draft.root_cause_claim_id,
                             root_invalid=out.root_invalid, claims=[(c.id, c.type.value, c.status.value)
                                                                    for c in out.report.claims],
                             # in full, so that a diagnosis the verifier refutes, or a claim code refuses, can be studied
                             ledger=[c.model_dump(mode="json") for c in out.report.claims], rejected=out.rejected)
                verdict = self._judge(out)
                if out.draft.root_cause_claim_id is None:
                    vrep = None
                    break
                if verdict and not objected and (verdict.result == "failed" or verdict.result == "untested" and any(
                        c.outcome == "supported" for c in self.suspects.candidates)):
                    objected = True
                    feedback = json.dumps(suspects_mod.objection(self.suspects, verdict))
                    continue
                refused: list[dict] = []
                vrep, cleared, vnotes = self._verify(out, hyps, refused)
                self.tr.emit("verifier", round=round_no, verdict=vrep.verdict if vrep else None,
                             challenges=[(c.kind, c.severity, c.issue) for c in (vrep.challenges if vrep else [])],
                             rejected_citations=refused,
                             alternative=vrep.alternative_root_cause if vrep else None, injection_notes=vnotes)
                if vrep is None or vrep.verdict != "refuted":
                    break
                self._test_suspects()  # the verifier may have looked further
                if not refuted:
                    refuted = True
                    feedback = json.dumps({"verdict": vrep.verdict, "alternative_root_cause": vrep.alternative_root_cause,
                                           "challenges": [(c.kind, c.severity, c.issue) for c in vrep.challenges]})
                else:
                    disputed = True
                    break
        except LLMOutputError as e:
            return self._abstain_early(sig, "diagnosis", e, tri, hyps, missing)
        assert out is not None
        self._test_suspects()
        return self._finish(sig, tri, hyps, out, vrep, cleared, disputed, missing, stop_reason, self._judge(out))

    def _verify(self, out: diagnoser.DiagnosisOutcome, hyps: list[Hypothesis], refused: list[dict]):
        d = out.draft
        sel = next((c.hypothesis_id for c in d.claims if c.id == d.root_cause_claim_id and c.hypothesis_id), None)
        if sel is None and hyps:
            same = [h for h in sorted(hyps, key=lambda h: -h.posterior) if h.failure_class is d.failure_class]
            sel = (same or sorted(hyps, key=lambda h: -h.posterior))[0].id
        try:
            return verifier.verify(self.client, claims=out.report.claims, root=d.root_cause_claim_id,
                                   chain=d.causal_chain, report=out.report, hyps=hyps, selected_hypothesis=sel,
                                   evidence=self.store.list(self.run_id), store=self.store, run_id=self.run_id,
                                   catalog=self.catalog, inventory=sorted(self.inventory), budget=self.budget,
                                   run_probes=self._verifier_probes, rejected=refused,
                                   suspects=suspects_mod.section(self.suspects))
        except LLMOutputError as e:
            self.tr.emit("verifier_failed", error=str(e)[:300])
            return None, set(), []

    def _finish(self, sig, tri, hyps, out, vrep, cleared, disputed, missing, stop_reason,
                suspect: SuspectVerdict | None = None) -> InvestigationResult:
        d = out.draft
        evid = {e.id: e for e in self.store.list(self.run_id)}
        crit = self._critical_not_observable(hyps)
        cal = calibrator.calibrate(draft=d, report=out.report, hyps=hyps, verifier=vrep, injection_cleared=cleared,
                                   evidence=evid, onset=self.onset, root_invalid=out.root_invalid,
                                   disputed=disputed, not_observable_probes=crit, entity=self.entity, suspect=suspect)
        self.tr.emit("calibration", confidence=round(cal.confidence, 4), band=cal.band, raw=round(cal.raw, 4),
                     features=cal.features, caps=cal.caps_applied, abstain=cal.abstain, reason=cal.abstain_reason)
        ranked = sorted(hyps, key=lambda h: -h.posterior)
        miss = list(dict.fromkeys([*d.missing_evidence, *missing, *cal.extra_missing,
                                   *[w.evidence_needed for w in (vrep.why_not if vrep else []) if w.evidence_needed and not w.ruled_out]]))
        gaps = remediation_mod.harmless(suspect.gaps) if suspect else []
        if self.suspects:
            self.suspects = self.suspects.model_copy(update={"verdict": suspect})
        miss = [*gaps, *self._unproven(out), *self._prune_missing(miss)]
        if cal.band in ("low", "abstain") and not miss:
            miss = ["No specific record was named as missing. What limits the confidence: "
                    + ("; ".join(calibrator.plain(c) for c in cal.caps_applied) or "the evidence as a whole is weak")]
        root = None if cal.abstain else d.root_cause_claim_id
        alts = list(vrep.why_not) if vrep else list(d.alternatives)
        diag = Diagnosis(
            is_incident="yes" if tri.verdict != "not_incident" else "uncertain", severity=tri.severity,
            failure_class=FailureClass.UNKNOWN if cal.abstain else d.failure_class,
            root_cause_claim_id=root, causal_chain=[] if cal.abstain else d.causal_chain,
            contributing_claim_ids=[c.id for c in out.report.claims if c.id != root and c.id not in d.causal_chain],
            confidence=round(cal.confidence, 4), confidence_band=cal.band, confidence_features=cal.features,
            caps_applied=cal.caps_applied, abstained=cal.abstain, abstention_reason=cal.abstain_reason,
            missing_evidence=miss, ranked_hypotheses=[(h.id, round(h.posterior, 4)) for h in ranked],
            alternatives=alts, verifier=vrep)
        rem = self._recommend(out.report.claims, root, cal.band, miss, diag.failure_class,
                              tested=suspect is None or suspect.result == "passed")
        self.tr.emit("run_end", status="PENDING_APPROVAL", outcome=outcome_of("PENDING_APPROVAL", cal.abstain),
                     stop_reason=stop_reason, band=cal.band,
                     abstained=cal.abstain, competing=cal.competing, budget=self.budget.remaining())
        return InvestigationResult(self.run_id, diag, out.report.claims, hyps, rem, tri, vrep,
                                   [e.id for e in self.store.list(self.run_id)], self.tr.path, stop_reason,
                                   "PENDING_APPROVAL", self.budget.remaining(), self.suspects)

    def _unproven(self, out: diagnoser.DiagnosisOutcome) -> list[str]:
        """If the root cause fell because its citations did not hold: what a person would have to find to prove it.
        Claims that cite a record with injected text are left out, so that such text is not repeated here."""
        if not out.root_invalid:
            return []
        last = max((r["attempt"] for r in out.rejected), default=0)
        flagged = {e.id for e in self.store.list(self.run_id) if e.injection_flags}
        texts = [r["text"] for r in out.rejected if r["attempt"] == last and r["type"] != ClaimType.CAUSAL_LINK.value
                 and not flagged & {x["evidence_id"] for x in r["refs"]}]
        return [f"Not proven, a record that shows it is needed: {t}" for t in texts[:3]]

    def _prune_missing(self, items: list[str]) -> list[str]:
        safe = remediation_mod.harmless(items)
        if len(safe) < len(items):
            self.tr.emit("missing_evidence_refused", items=[i for i in items if i not in safe])
        kept, pruned = prune_satisfied(safe, self.history, self.store, self.run_id, self.registry, self.inventory)
        if pruned:
            self.tr.emit("missing_evidence_pruned", pruned=pruned)
        return kept

    def _recommend(self, claims: list[Claim], root: str | None, band: str, missing: list[str],
                   failure_class: FailureClass = FailureClass.UNKNOWN, tested: bool = True) -> Remediation:
        """Advice for a human, written after confidence is fixed: it can never change the diagnosis."""
        onset = self.suspects.onset if self.suspects and self.suspects.onset.known else None
        out = remediation_mod.recommend(self.client, entity=self.entity, root=root, band=band, claims=claims,
                                        evidence=self.store.list(self.run_id), inventory=frozenset(self.inventory),
                                        missing=missing, budget=self.budget, failure_class=failure_class, tested=tested,
                                        written=onset.output_signs if onset else [],
                                        failed=bool(onset) and any(s.startswith(f"{self.entity} ended with") for s in onset.signs),
                                        since=iso(onset.first_bad) if onset and onset.first_bad else None)
        r = out.remediation
        self.tr.emit("remediation", strategy=r.strategy, risk=r.risk, generated_by=r.generated_by, notes=r.notes,
                     steps=[(s.order, s.component, s.mutates) for s in r.steps],
                     damage=r.damage.model_dump(mode="json") if r.damage else None, dropped=out.dropped, retried=out.retried)
        return r

    def _critical_not_observable(self, hyps: list[Hypothesis]) -> list[str]:
        if not hyps:
            return []
        top = max(hyps, key=lambda h: h.posterior)
        names = {p.probe for p in top.discriminating_probes}
        # a check that ran for several components counts as answered if it could be read for one of them
        return sorted(n for n in names if (by := self._probe_obs.get(n))
                      and all(Observability.NOT_OBSERVABLE in obs for obs in by.values()))

    # ------------------------------------------------------------------ side paths
    def _benign_path(self, sig: Signal, tri: TriageResult) -> InvestigationResult | None:
        """not_incident only stands if the benign explanation validates AND the verifier upholds it."""
        b = next(b for b in tri.benign_explanations if b.status == "plausible" and b.refs)
        return self._benign_from(sig, tri, b.explanation, list(b.refs), [])

    def _benign_from(self, sig: Signal, tri: TriageResult, text: str, refs: list[EvidenceRef],
                     hyps: list[Hypothesis]) -> InvestigationResult | None:
        """Design 4.3 not-an-incident path: a cited benign explanation that validates and that the verifier upholds.
        Anything else returns None and the investigation goes on (missing a real incident costs more)."""
        claim = Claim(id="C-001", type=ClaimType.OBSERVATION, text=text[:500], refs=refs[:6])
        rep = validate_claims([claim], self.store, self.run_id, inventory=frozenset(self.inventory))
        if rep.status("C-001") is ClaimStatus.INVALID:
            self.tr.emit("benign_rejected", errors=rep.errors())
            return None
        evidence = self.store.list(self.run_id)
        if why := why_not_benign(self.entity, rep.claims[0].refs, evidence, self.suspects):
            self.tr.emit("benign_rejected", errors=[why])
            return None
        try:
            vrep, _, _ = verifier.verify(self.client, claims=rep.claims, root=None, chain=["C-001"], report=rep,
                                         hyps=[], selected_hypothesis=None, evidence=self.store.list(self.run_id),
                                         store=self.store, run_id=self.run_id, catalog=self.catalog,
                                         inventory=sorted(self.inventory), budget=self.budget, run_probes=None,
                                         suspects=suspects_mod.section(self.suspects))
        except LLMOutputError:
            return None
        self.tr.emit("benign_verified", verdict=vrep.verdict)
        if vrep.verdict != "upheld":
            return None  # missing a real incident costs more than an extra investigation
        cv = 1.0 if rep.status("C-001") is ClaimStatus.VALID else 0.5
        conf, caps = (cv + 1.0) / 2, []
        cited = {r.evidence_id for r in rep.claims[0].refs}
        if len(rep.results["C-001"].tools) <= 1:
            caps.append(("single_tool_chain", calibrator.CAP_SINGLE_SOURCE))
        if any(e.injection_flags for e in evidence if e.id in cited):
            caps.append(("injection_flags_not_cleared", calibrator.CAP_INJECTION))
        conf = min([conf, *(c for _, c in caps)])
        ranked = sorted(hyps, key=lambda h: -h.posterior)
        diag = Diagnosis(is_incident="no", severity="none", failure_class=FailureClass.UNKNOWN,
                         root_cause_claim_id=None, confidence=conf, confidence_band=calibrator.band_of(conf),
                         confidence_features={"citation_validity": cv, "verifier": 1.0}, abstained=False,
                         caps_applied=[n for n, _ in caps],
                         missing_evidence=remediation_mod.harmless(tri.missing_evidence), verifier=vrep,
                         ranked_hypotheses=[(h.id, round(h.posterior, 4)) for h in ranked])
        self.tr.emit("run_end", status="NO_ACTION_NEEDED", outcome="NO_ACTION_NEEDED")
        return InvestigationResult(self.run_id, diag, rep.claims, hyps, None, tri, vrep,
                                   [e.id for e in self.store.list(self.run_id)], self.tr.path,
                                   "benign explanation upheld", "NO_ACTION_NEEDED", self.budget.remaining(), self.suspects)

    def _abstain_early(self, sig: Signal, stage: str, error: Exception, tri: TriageResult | None,
                       hyps: list[Hypothesis] | None = None,
                       missing: list[str] | None = None) -> InvestigationResult:
        """Package current state when a role cannot produce a valid answer: abstain, never guess."""
        reason = f"{stage} failed: the model gave no usable answer, also after a retry"
        self.tr.emit("abstain_early", reason=reason, error=str(error))
        ranked = sorted(hyps or [], key=lambda h: -h.posterior)
        diag = Diagnosis(is_incident="yes", severity=tri.severity if tri else "none",
                         failure_class=FailureClass.UNKNOWN, root_cause_claim_id=None, confidence=0.0,
                         confidence_band="abstain", confidence_features={}, caps_applied=["abstain:role_failure"],
                         abstained=True, abstention_reason=reason,
                         missing_evidence=[*self._prune_missing(list(missing or [])),
                                           f"The {stage} step has to be repeated: the evidence was collected but not assessed"],
                         ranked_hypotheses=[(h.id, round(h.posterior, 4)) for h in ranked])
        rem = self._recommend([], None, "abstain", diag.missing_evidence)
        self.tr.emit("run_end", status="PENDING_APPROVAL", outcome="ABSTAINED", abstained=True)
        return InvestigationResult(self.run_id, diag, [], hyps or [], rem, tri, None,
                                   [e.id for e in self.store.list(self.run_id)], self.tr.path, reason,
                                   "PENDING_APPROVAL", self.budget.remaining(), self.suspects)
