"""Deterministic pruning of "missing evidence" items that retrieved evidence now satisfies.

Several roles list missing evidence as free text early in a run; later probes may fetch exactly that. An item is
dropped only when ALL of these hold (otherwise it stays, because a wrong prune hides a real gap):
  * it names what some probe fetches (the probe's ``evidence_phrases``),
  * that probe ran and returned FOUND evidence (not_found / not_observable never satisfy),
  * if the item mentions a known entity, the probe's evidence mentions that entity too,
  * it is a request for evidence, not a statement that the evidence could not be had.
"""
from __future__ import annotations

import re

from ..models import Observability
from .evidence_store import EvidenceStore

_GAP = re.compile(r"not available|unavailable|not observable|not_observable|not[ _]found|could not|cannot|can't|"
                  r"purged|denied|not configured|unconfigured|expired|retention|missing baseline|no baseline|"
                  r"not accessible|returned no", re.I)


def prune_satisfied(items: list[str], history: list[dict], store: EvidenceStore, run_id: str, registry: dict,
                    inventory: set[str]) -> tuple[list[str], list[dict]]:
    """Returns (kept items in order, [{"item", "probe", "evidence_ids"}] for the pruned ones)."""
    found: dict[str, list] = {}
    for h in history:
        for i in h["evidence_ids"]:
            ev = store.get(i)
            if ev.run_id == run_id and ev.observability is Observability.FOUND:
                found.setdefault(h["probe"], []).append(ev)
    kept, pruned = [], []
    for item in items:
        low = item.lower()
        hit = None
        if not _GAP.search(low):
            ents = [e for e in inventory if e.lower() in low]
            for name, evs in found.items():
                phrases = getattr(registry.get(name), "evidence_phrases", ())
                if not any(p in low for p in phrases):
                    continue
                ok = [ev for ev in evs if all(e.lower() in ev.content.lower() or e in ev.entities for e in ents)]
                if ok:
                    hit = {"item": item, "probe": name, "evidence_ids": [ev.id for ev in ok]}
                    break
        (pruned if hit else kept).append(hit or item)
    return kept, pruned
