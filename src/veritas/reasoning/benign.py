"""What must hold in the recorded data before a run may end as "no action needed". Checked by code, before the verifier.

A sentence that explains the alert away is cheap to write into a log or a commit. So the state of the component decides
first: its newest recorded run succeeded and wrote its output, and the explanation rests on more than what a person wrote.
"""
from __future__ import annotations

import json
import statistics

from ..models import Evidence, EvidenceKind, EvidenceRef, Observability, SuspectReport
from ..tools.adapters._base import parse_ts

INGRESS = "ingress.normalize"  # the tool name of the alert itself


def runs_of(entity: str, evidence: list[Evidence]) -> list[dict]:
    """The recorded runs of the component, oldest first."""
    out: dict[tuple, dict] = {}
    for ev in evidence:
        if ev.kind is not EvidenceKind.JOB_STATE or ev.observability is not Observability.FOUND:
            continue
        for line in ev.content.split("\n"):
            try:
                r = json.loads(line)
                if isinstance(r, dict) and r.get("pipeline") == entity:
                    out[(parse_ts(r["start_ts"]), str(r.get("run_id")))] = r
            except (ValueError, KeyError, TypeError):
                continue
    return [out[k] for k in sorted(out)]


def _rows(r: dict) -> float | None:
    v = r.get("rows")
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def why_not_benign(entity: str, refs: list[EvidenceRef], evidence: list[Evidence],
                   suspects: SuspectReport | None = None) -> str | None:
    """Why the recorded data does not allow "no action needed", or None."""
    by_id = {e.id: e for e in evidence}
    cited = [e for r in refs if r.stance == "supports" and (e := by_id.get(r.evidence_id))
             and e.observability is Observability.FOUND]
    if not any(not e.author_asserted and e.tool != INGRESS for e in cited):
        return "the explanation rests only on the alert itself or on what a person wrote"
    runs = runs_of(entity, evidence)
    if not runs:
        if any(e.kind is EvidenceKind.METRIC for e in cited):
            return None
        return f"no run of {entity} is recorded and no measurement is cited, so nothing shows that it is healthy"
    last = runs[-1]
    if str(last.get("status", "")).lower() != "success":
        return f"the newest recorded run of {entity} did not succeed"
    before = [v for r in runs[:-1] if (v := _rows(r)) is not None]
    if _rows(last) == 0 and before and statistics.median(before) > 0:
        return f"the newest recorded run of {entity} wrote no rows, and earlier runs did"
    if suspects and suspects.onset.known and len(suspects.onset.seen_before) < 2:  # it has not come and gone before
        if sick := [j for j in suspects.related_jobs if j.endswith(": affected")]:
            return f"related jobs show the same problem ({'; '.join(sick)}), and it has not come and gone by itself before"
        if wrong := suspects.onset.output_signs:
            return f"the newest output is not as usual, and this has not come and gone by itself before: {wrong[0]}"
    return None
