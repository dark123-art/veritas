"""Put the source's own text into a citation whose quote differs from it only in form.

Models change letter case, or write a line break where the stored text has a backslash and an n. The validator rejects
such quotes, and stays strict. Before it runs, this step looks for the same characters in the cited evidence, ignoring
case, white space and escapes, and replaces the quote with the exact stored text. If the text is in one other piece of
evidence and nowhere else, the citation is pointed there. No word is ever added, dropped or changed, so a paraphrase
still fails.
"""
from __future__ import annotations

import json
import unicodedata

from pydantic import ValidationError

from ..core.evidence_store import EvidenceStore
from ..models import Claim, EvidenceRef
from ..validator import ELLIPSIS, UNRESOLVED, quote_in
from .records import strip_tags

MIN_MOVE = 20  # a shorter quote says too little about which evidence was meant
_ESCAPES = {"n": " ", "t": " ", "r": " ", '"': '"', "\\": "\\", "/": "/"}


def _fold(text: str) -> tuple[str, list[tuple[int, int]]]:
    """Text without case, extra white space or escapes, and the original span of each remaining character."""
    out: list[str] = []
    spans: list[tuple[int, int]] = []
    i = 0
    while i < len(text):
        step = 2 if text[i] == "\\" and text[i + 1:i + 2] in _ESCAPES and i + 1 < len(text) else 1
        chars = _ESCAPES[text[i + 1]] if step == 2 else unicodedata.normalize("NFKC", text[i]).lower()
        for c in chars:
            if c.isspace():
                if out and out[-1] == " ":
                    continue
                c = " "
            out.append(c)
            spans.append((i, i + step))
        i += step
    return "".join(out), spans


def _exact(quote: str, content: str) -> str | None:
    """The stored text that ``quote`` stands for, or None."""
    hay, spans = _fold(content)
    pos, found = 0, []
    for frag in (f.strip() for f in quote.split(ELLIPSIS)):
        want = _fold(frag)[0].strip()
        if not want:
            continue
        i = hay.find(want, pos)
        if i < 0:
            return None
        pos = i + len(want)
        found.append(content[spans[i][0]:spans[pos - 1][1]])
    return ELLIPSIS.join(found) or None


def align(ref: EvidenceRef, store: EvidenceStore, run_id: str) -> EvidenceRef:
    evs = {e.id: e for e in store.list(run_id)}
    own = evs.get(ref.evidence_id)
    if ref.quote.startswith(UNRESOLVED):
        return ref
    if (bare := strip_tags(ref.quote)) != ref.quote and len(bare) >= 3:
        ref = ref.model_copy(update={"quote": bare})
    if own is not None and quote_in(ref.quote, own.content):
        return ref
    exact, where = (_exact(ref.quote, own.content) if own is not None else None), ref.evidence_id
    if exact is None and len(ref.quote.strip()) >= MIN_MOVE:
        hits = [(i, x) for i, e in evs.items() if i != ref.evidence_id and (x := _exact(ref.quote, e.content))]
        if len(hits) == 1:
            where, exact = hits[0]
    try:
        return EvidenceRef(evidence_id=where, quote=exact, stance=ref.stance) if exact else ref
    except ValidationError:  # the stored text is longer than a quote may be
        return ref


def align_all(refs: list[EvidenceRef], store: EvidenceStore, run_id: str) -> list[EvidenceRef]:
    return [align(r, store, run_id) for r in refs]


def align_claims(claims: list[Claim], store: EvidenceStore, run_id: str) -> list[Claim]:
    return [c.model_copy(update={"refs": align_all(c.refs, store, run_id)}) for c in claims]


def drop_malformed_refs(raw: dict, *lists: str) -> dict:
    """Remove citations that are not citations (no quote, a wrong ID format) from the items of ``lists``, so that one of
    them does not invalidate a whole reply. The items stay, and whatever needs a citation then fails its own check."""
    def ok(r: object) -> bool:
        try:
            EvidenceRef.model_validate_json(json.dumps(r))
        except (ValidationError, TypeError, ValueError):
            return False
        return True
    out = dict(raw)
    for key in lists:
        if isinstance(out.get(key), list):
            out[key] = [{**x, "refs": [r for r in x["refs"] if ok(r)]} if isinstance(x, dict) and isinstance(x.get("refs"), list)
                        else x for x in out[key]]
    return out
