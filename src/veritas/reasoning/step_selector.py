"""Evidence-gathering step selection with belief update (design 3.3)."""
from __future__ import annotations

from ..core.budget import Budget
from ..llm.client import LLMClient
from ..models import Evidence, Hypothesis, StepDecision
from .common import call_json, digest, evidence_blocks, render, template


def probe_catalog(registry: dict) -> list[dict]:
    out = []
    for name, p in sorted(registry.items()):
        doc = (p.Params.__doc__ or "").strip().splitlines()
        out.append({"name": name, "description": doc[0] if doc else name, "cost": p.cost,
                    "failure_classes": sorted(c.value for c in p.failure_classes),
                    "params_schema": {k: v.get("type", "string") for k, v in
                                      p.Params.model_json_schema().get("properties", {}).items() if k != "run_id"}})
    return out


def select_step(client: LLMClient, hyps: list[Hypothesis], ledger: list[Evidence], new: list[Evidence],
                history: list[dict], catalog: list[dict], inventory: list[str], budget: Budget) -> StepDecision:
    user = render(template("step_selector"),
                  hypotheses_json=[{"id": h.id, "class": h.failure_class.value, "statement": h.statement,
                                    "predicted_if_true": h.predicted_if_true, "refuted_if": h.refuted_if,
                                    "posterior": round(h.posterior, 4)} for h in hyps],
                  ledger_digest="\n".join(digest(e) for e in ledger) or "(none)",
                  new_evidence_blocks=evidence_blocks(new), probe_history=history,
                  probe_catalog=catalog, inventory=sorted(inventory), budget=budget.remaining())
    return call_json(client, "step_selector", user, StepDecision, budget=budget)
