"""Citations by record ID and field: the model says where the fact is, and code inserts the exact stored text.

Every record of a piece of evidence gets an ID in the prompt ([R1], [R2] ...). A citation {"evidence_id", "record",
"fields"} becomes a quote that code copied from the store, so a model cannot get a quote wrong, only point at the wrong
place. The validator still checks the result like any other quote. A citation of a record or field that does not exist
becomes a quote that can never pass, with the reason in it. Text that gives instructions is never inserted: the other
fields of the same record can still be cited.
"""
from __future__ import annotations

import json
import re

from ..firewall.injection import gives_instructions
from ..models import Evidence
from ..tools.adapters._base import canonical
from ..validator import ELLIPSIS, UNRESOLVED, cited_lines, normalize

MAX_QUOTE = 400  # the limit of EvidenceRef.quote
TIME_FIELDS = ("ts", "start_ts", "first_seen")
_TAG = re.compile(r"(?m)^\s*\[R\d+\] ?")
_RECORD = re.compile(r"\bR?(\d+)\s*\]?\s*$", re.I)
_BOTH = re.compile(r"^\W*(E-\d{4,})\W+R(\d+)\W*$", re.I)  # "E-0005 R3" in one field


def _document(text: str) -> dict | None:
    try:
        d = json.loads(text)
    except ValueError:
        return None
    return d if isinstance(d, dict) else None


def split_records(content: str) -> list[str]:
    """One record per line, or the whole text if it is one JSON document."""
    if _document(content) is not None:
        return [content]
    return [l for l in content.splitlines() if l.strip()]


def number_records(content: str) -> str:
    return "\n".join(f"[R{n}] {r}" for n, r in enumerate(split_records(content), 1))


def strip_tags(quote: str) -> str:
    """A model that copies text may copy the record ID in front of it."""
    return _TAG.sub("", quote)


def _data(record: str) -> dict:
    """The named fields of a record: JSON, possibly after a label such as ``summary:``."""
    i = record.find("{")
    return (_document(record[i:]) or {}) if i >= 0 else {}


def _nested(node: object, key: str) -> list[object]:
    """Values stored under ``key`` at any depth, outermost first."""
    if isinstance(node, dict):
        return ([node[key]] if key in node else []) + [x for v in node.values() for x in _nested(v, key)]
    return [x for v in node for x in _nested(v, key)] if isinstance(node, list) else []


def _lookup(data: dict, name: str) -> tuple[str, object] | None:
    parts = [p for p in re.split(r"[.\[\]]+", name.strip().strip('"')) if p]
    node: object = data
    key = ""
    for p in parts:
        if isinstance(node, list) and p.isdigit():
            if int(p) >= len(node):
                return None
            node = node[int(p)]
            continue
        found = _nested(node, p)
        if not found:
            return None
        key, node = p, found[0]
    return (key, node) if key else None


def _piece(record: str, data: dict, name: str) -> str | None:
    """The stored text of one field, ``"name": value``."""
    hit = _lookup(data, name)
    if hit is None:
        return None
    text = canonical({hit[0]: hit[1]})[1:-1]
    return text if text in record else None


def _joined(record: str, pieces: list[str]) -> str:
    """Pieces in stored order, without overlaps, cut down to the allowed length by leaving out the longest."""
    placed: list[tuple[int, str]] = []
    for p in sorted(set(pieces), key=len, reverse=True):
        i = record.find(p)
        if all(i + len(p) <= j or j + len(q) <= i for j, q in placed):
            placed.append((i, p))
    placed.sort()
    while len(placed) > 1 and len(ELLIPSIS.join(p for _, p in placed)) > MAX_QUOTE:
        placed.remove(max(placed, key=lambda x: len(x[1])))
    return ELLIPSIS.join(p for _, p in placed)[:MAX_QUOTE].rstrip()


def _exact(ev: Evidence, record: str, label: str, fields: list[str]) -> str:
    """The stored text for a citation, or an UNRESOLVED note that says why there is none."""
    data = _data(record)
    names = [f for f in data if not gives_instructions(canonical({f: data[f]}))]
    if data and not names or not data and gives_instructions(record):
        return f"{UNRESOLVED}{label} only gives instructions; instructions are never evidence"
    if fields and data:
        pieces = [p for f in fields if (p := _piece(record, data, f))]
        if not pieces:
            if any(f.strip().lower() in record[:record.find("{")].lower() for f in fields if f.strip()):
                pieces = []  # the label in front of the fields was named: the whole record is meant
            else:
                return f"{UNRESOLVED}{label} has no field {', '.join(fields)[:60]!r}; its fields are {', '.join(data)[:160]}"
        else:
            clean = [p for p in pieces if not gives_instructions(p)]
            if not clean:
                return (f"{UNRESOLVED}that field of {label} gives instructions, which are never evidence; "
                        f"cite a factual field: {', '.join(names)[:160]}")
            when = [p for f in TIME_FIELDS if f in data and (p := _piece(record, data, f))][:1]
            quote = _joined(record, [*clean, *when])
            if cited_lines(quote, ev.content) == [normalize(record)] or len(split_records(ev.content)) == 1:
                return quote
    if len(record) <= MAX_QUOTE and not gives_instructions(record):  # the whole record
        return record.strip()
    if data:
        return _joined(record, [p for f in names if (p := _piece(record, data, f))]) or record[:MAX_QUOTE].strip()
    return record[:MAX_QUOTE].strip()


def _resolve_one(raw: dict, evidence: dict[str, Evidence]) -> dict:
    eid, rec = str(raw.get("evidence_id", "")).strip(), raw.get("record")
    both = _BOTH.match(eid) or (_BOTH.match(rec) if isinstance(rec, str) else None)
    if both:
        eid, rec = both.group(1), both.group(2)
    named = raw.get("fields", raw.get("field")) or []
    fields = [str(f) for f in (named if isinstance(named, list) else [named]) if str(f).strip()]
    quoted = isinstance(raw.get("quote"), str) and bool(raw["quote"].strip())
    if rec is None and not fields:
        return {**raw, "quote": strip_tags(raw["quote"])} if quoted else raw
    out = {"evidence_id": eid, "quote": "", "stance": raw.get("stance") or "supports"}
    ev = evidence.get(eid)
    if ev is None:
        return {**out, "quote": strip_tags(raw["quote"]) if quoted else f"{UNRESOLVED}{eid} does not exist"}
    records = split_records(ev.content)
    m = _RECORD.search(str(rec)) if rec is not None else None
    n = int(m.group(1)) if m else 1 if rec is None and len(records) == 1 else 0
    if 1 <= n <= len(records):
        text = _exact(ev, records[n - 1], f"record R{n} of {eid}", fields)
    else:
        text = f"{UNRESOLVED}{eid} has no record {str(rec)[:20]!r}; it has R1 to R{len(records)}"
    if text.startswith(UNRESOLVED) and quoted:
        text = strip_tags(raw["quote"])  # a quote was given as well: the validator decides on that
    return {**out, "quote": text}


def resolve_refs(raw: object, evidence: dict[str, Evidence]) -> object:
    """Replace every citation by record in a model reply with the stored text."""
    if isinstance(raw, dict):
        if "evidence_id" in raw:
            return _resolve_one(raw, evidence)
        return {k: resolve_refs(v, evidence) for k, v in raw.items()}
    return [resolve_refs(v, evidence) for v in raw] if isinstance(raw, list) else raw
