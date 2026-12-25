"""Ingress: normalise any signal dict into a Signal plus its redacted evidence draft (E-0000)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone

from ..firewall import Firewall
from ..firewall.redact import PLACEHOLDER_RE, fit
from ..models import EvidenceDraft, EvidenceKind, Observability
from ..tools.adapters._base import parse_ts


@dataclass(frozen=True)
class Signal:
    entity: str
    onset: datetime
    raw: dict  # redacted copy


class SignalError(ValueError):
    pass


def normalize_signal(alert: dict, run_id: str, fw: Firewall, now: datetime | None = None) -> tuple[Signal, EvidenceDraft]:
    """Typed parse for dicts carrying ``entity`` and ``onset``. Unknown shapes are rejected here;
    an LLM extraction fallback is deliberately not implemented (it would put raw text in a prompt)."""
    if not isinstance(alert, dict) or not alert.get("entity") or not alert.get("onset"):
        raise SignalError("signal needs 'entity' and 'onset'")
    onset = parse_ts(alert["onset"])
    text = json.dumps(alert, sort_keys=True, ensure_ascii=False, default=str, indent=1)
    # mask by field name first, then as text
    ing = fw.ingest(json.dumps(fit(fw.masker.mask_obj(alert)), sort_keys=True, ensure_ascii=False, default=str, indent=1),
                    "signal")
    raw_masked = json.loads(ing.masked)
    draft = EvidenceDraft(
        run_id=run_id, kind=EvidenceKind.SIGNAL, probe="ingress@1", tool="ingress.normalize",
        request={"source": str(alert.get("source", "unknown"))}, retrieved_at=now or datetime.now(timezone.utc),
        event_times=[onset], observability=Observability.FOUND, content=ing.masked,
        raw_sha256=__import__("hashlib").sha256(text.encode()).hexdigest(),
        redaction_count=len(PLACEHOLDER_RE.findall(ing.masked)), entities=[str(alert["entity"])],
        injection_flags=[f.pattern for f in ing.injection_flags])
    return Signal(str(alert["entity"]), onset, raw_masked), draft
