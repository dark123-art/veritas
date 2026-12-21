"""Auth/permissions/connectivity probes: iam_change_events (IAM mutations in window)."""
from __future__ import annotations

from ..models import EvidenceDraft, EvidenceKind, FailureClass, Observability
from ..tools.adapters._base import canonical
from ..tools.readonly import ReadOnlyTools
from .base import ProbeParams, draft_from, register


class IamChangeEventsParams(ProbeParams):
    """``entity`` is the resource under investigation; every IAM event in the window is returned,
    and a summary line says how many mention it."""


class IamChangeEvents:
    name, version, cost = "iam_change_events", "1", 2
    evidence_phrases = ('iam change', 'iam audit', 'iam policy', 'permission change', 'role change', 'role binding', 'access change')  # wording of a "missing evidence" item this probe satisfies
    failure_classes = frozenset({FailureClass.AUTH_CONNECTIVITY, FailureClass.INFRA_CONFIG})
    Params = IamChangeEventsParams

    def applicable(self, ctx) -> bool:
        return True

    def run(self, params: IamChangeEventsParams, tools: ReadOnlyTools) -> list[EvidenceDraft]:
        f = tools.call("audit", "query", start=params.window_start, end=params.window_end, method_contains="iam")
        content = f.content
        if f.observability is Observability.FOUND:
            ent = params.entity.lower()
            related = sum(ent in canonical(r).lower() for r in f.records)
            actions = [str(d.get("action", "")).upper() for r in f.records for d in r.get("delta", [])]
            summary = {"iam_events": len(f.records), "mention_entity": related,
                       "binding_removals": actions.count("REMOVE"), "binding_additions": actions.count("ADD")}
            content = f"{f.content}\nsummary: {canonical(summary)}"
        return [draft_from(self, params, f, EvidenceKind.AUDIT_EVENT, content=content)]


register(IamChangeEvents())
