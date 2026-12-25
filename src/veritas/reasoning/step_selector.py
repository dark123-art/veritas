"""Evidence-gathering step selection with belief update (design 3.3)."""
from __future__ import annotations

import json

from ..core.budget import Budget
from ..llm.client import LLMClient
from ..models import Evidence, Hypothesis, StepDecision
from .common import DIGEST_CHARS, call_json, evidence_blocks, render, reviewer_lead, template, untrusted
from .quotes import drop_malformed_refs
from .records import resolve_refs


# defaults that code fills in from the alert, so the schema cannot show them
_CODE_DEFAULTS = {"entity": "the alerting entity", "window_start": "24 hours before onset",
                  "window_end": "1 hour after onset", "baseline_start": "7 days before baseline_end",
                  "baseline_end": "window_start", "last_good": "window_start"}


def _param(name: str, spec: dict) -> str:
    """Type and default of one parameter: a planner that cannot see a default has to guess a value."""
    kinds = [s for s in [spec, *spec.get("anyOf", [])] if s.get("type") not in (None, "null")]
    kind = (kinds[0].get("format") or kinds[0]["type"]) if kinds else "string"
    default = _CODE_DEFAULTS.get(name) or (json.dumps(spec["default"]) if spec.get("default") is not None else None)
    return f"{kind}, default: {default}" if default else f"{kind}, {'optional' if 'default' in spec else 'required'}"


def probe_catalog(registry: dict) -> list[dict]:
    out = []
    for name, p in sorted(registry.items()):
        out.append({"name": name, "description": " ".join((p.Params.__doc__ or name).split()), "cost": p.cost,
                    "failure_classes": sorted(c.value for c in p.failure_classes),
                    "params_schema": {k: _param(k, v) for k, v in
                                      p.Params.model_json_schema().get("properties", {}).items() if k != "run_id"}})
    return out


def _updates_check(valid_ids: set[str]):
    """Name every posterior update that lacks refs or cites evidence that does not exist."""
    def check(d: StepDecision) -> list[str]:
        probs = []
        for u in d.updates:
            if not u.refs:
                probs.append(f"the update for {u.hypothesis_id} has no refs: every posterior update needs at least one "
                             f'{{"evidence_id", "record", "fields"}} ref to existing evidence (or drop that update)')
                continue
            bad = sorted({r.evidence_id for r in u.refs if r.evidence_id not in valid_ids})
            if bad:
                probs.append(f"the update for {u.hypothesis_id} cites {', '.join(bad)}, which does not exist; "
                             f"existing evidence ids: {', '.join(sorted(valid_ids)) or 'none'}")
        return probs
    return check


def select_step(client: LLMClient, hyps: list[Hypothesis], ledger: list[Evidence], new: list[Evidence],
                history: list[dict], catalog: list[dict], inventory: list[str], budget: Budget,
                lead: dict | None = None, suspects: str = "") -> StepDecision:
    user = render(template("step_selector"), reviewer_lead=reviewer_lead(lead), suspect_tests=suspects,
                  hypotheses_json=[{"id": h.id, "class": h.failure_class.value, "statement": h.statement,
                                    "predicted_if_true": h.predicted_if_true, "refuted_if": h.refuted_if,
                                    "posterior": round(h.posterior, 4)} for h in hyps],
                  ledger=evidence_blocks(ledger, DIGEST_CHARS),
                  new_evidence_blocks=evidence_blocks(new), probe_history=untrusted(history, "probe_history"),
                  probe_catalog=catalog, inventory=untrusted(sorted(inventory), "inventory"), budget=budget.remaining())
    known = {e.id: e for e in [*ledger, *new]}
    return call_json(client, "step_selector", user, StepDecision, budget=budget, check=_updates_check(set(known)),
                     prepare=lambda raw: drop_malformed_refs(resolve_refs(raw, known), "updates"), soft_check=True)
