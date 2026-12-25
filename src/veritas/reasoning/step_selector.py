"""Evidence-gathering step selection with belief update (design 3.3)."""
from __future__ import annotations

from ..core.budget import Budget
from ..llm.client import LLMClient
from ..models import Evidence, Hypothesis, StepDecision
from .common import call_json, digest, evidence_blocks, render, reviewer_lead, template, untrusted


def probe_catalog(registry: dict) -> list[dict]:
    out = []
    for name, p in sorted(registry.items()):
        doc = (p.Params.__doc__ or "").strip().splitlines()
        out.append({"name": name, "description": doc[0] if doc else name, "cost": p.cost,
                    "failure_classes": sorted(c.value for c in p.failure_classes),
                    "params_schema": {k: v.get("type", "string") for k, v in
                                      p.Params.model_json_schema().get("properties", {}).items() if k != "run_id"}})
    return out


def _updates_check(valid_ids: set[str]):
    """Name every posterior update that lacks refs or cites evidence that does not exist."""
    def check(d: StepDecision) -> list[str]:
        probs = []
        for u in d.updates:
            if not u.refs:
                probs.append(f"the update for {u.hypothesis_id} has no refs: every posterior update needs at least one "
                             f'{{"evidence_id", "quote"}} ref to existing evidence (or drop that update)')
                continue
            bad = sorted({r.evidence_id for r in u.refs if r.evidence_id not in valid_ids})
            if bad:
                probs.append(f"the update for {u.hypothesis_id} cites {', '.join(bad)}, which does not exist; "
                             f"existing evidence ids: {', '.join(sorted(valid_ids)) or 'none'}")
        return probs
    return check


def select_step(client: LLMClient, hyps: list[Hypothesis], ledger: list[Evidence], new: list[Evidence],
                history: list[dict], catalog: list[dict], inventory: list[str], budget: Budget,
                lead: dict | None = None) -> StepDecision:
    user = render(template("step_selector"), reviewer_lead=reviewer_lead(lead),
                  hypotheses_json=[{"id": h.id, "class": h.failure_class.value, "statement": h.statement,
                                    "predicted_if_true": h.predicted_if_true, "refuted_if": h.refuted_if,
                                    "posterior": round(h.posterior, 4)} for h in hyps],
                  ledger_digest=untrusted("\n".join(digest(e) for e in ledger) or "(none)", "ledger"),
                  new_evidence_blocks=evidence_blocks(new), probe_history=untrusted(history, "probe_history"),
                  probe_catalog=catalog, inventory=untrusted(sorted(inventory), "inventory"), budget=budget.remaining())
    valid = {e.id for e in ledger} | {e.id for e in new}
    return call_json(client, "step_selector", user, StepDecision, budget=budget, check=_updates_check(valid),
                     soft_check=True)
