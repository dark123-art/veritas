"""Safety firewall: mask secrets/PII, wrap in <untrusted_data>, flag (never obey) injections."""
from __future__ import annotations

from dataclasses import dataclass, field

from . import envelope, injection, redact
from .envelope import wrap
from .injection import InjectionFlag, scan
from .redact import Masker, MaskResult

__all__ = ["Firewall", "Ingested", "Masker", "MaskResult", "wrap", "scan", "InjectionFlag",
           "envelope", "injection", "redact"]


@dataclass
class Ingested:
    text: str  # masked + enveloped, safe to put in a prompt
    masked: str  # masked only, safe to store as evidence content
    injection_flags: list[InjectionFlag] = field(default_factory=list)
    mask_counts: dict[str, int] = field(default_factory=dict)


class Firewall:
    """Inbound path: mask -> scan -> envelope. Order matters: nothing unmasked leaves this method."""

    def __init__(self, masker: Masker | None = None):
        self.masker = masker or Masker()

    def ingest(self, content: str, source: str, *, author_asserted: bool = False,
               evidence_id: str | None = None) -> Ingested:
        res = self.masker.mask(content)
        flags = scan(res.text)
        wrapped = wrap(res.text, source, author_asserted=author_asserted, evidence_id=evidence_id,
                       injection_flags=[f.pattern for f in flags])
        return Ingested(wrapped, res.text, flags, res.counts)
