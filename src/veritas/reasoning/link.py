"""Does the cited evidence connect what changed to what failed?

"X changed, then Y failed" is only a coincidence until some record ties X to Y. This check reads the records behind the
root cause's citations. It uses the fields every source has (what was changed, and where), not any kind of incident.

The link counts as shown when one of these is cited:
  * the change record itself names the failing component,
  * a record about the failing component (a log entry, a run) names what changed: the account, column or setting if the
    change record gives one, otherwise the changed component,
  * a dependency record ties the changed component to the failing one. This is enough only when the change record does
    not say what changed inside that component: that a job uses a table does not show that it uses the changed column,
    or that it runs as the account whose access changed.

Text that people wrote (commit messages, tickets) never shows a link: it can say anything.
"""
from __future__ import annotations

import json
import re
from collections.abc import Iterable
from dataclasses import dataclass, field

from ..models import Claim, ClaimType, Evidence, EvidenceKind, Observability
from ..validator import ELLIPSIS, closure_of, normalize

CHANGE_KINDS = {EvidenceKind.CHANGE, EvidenceKind.AUDIT_EVENT, EvidenceKind.CONFIG, EvidenceKind.SCHEMA}
_WHERE = {"resource", "resources", "name", "entity", "pipeline", "service", "component", "path"}  # which component
_WHAT = {"delta", "diff"}  # what changed inside it
# words that describe any change, so they identify nothing
_VOCAB = set("""add added remove removed change changed update updated modified action member role type mode value before
after path name columns column fields field schema table required nullable string integer float boolean true false none
null config settings main master default index""".split())
_SCHEMA_LINE = re.compile(r"^(\S+): .* -> .* \((?:added|removed|changed)\)$")
_DISTINCT = re.compile(r"[\d_.@:«-]")
_COMPOUND = re.compile(r"[_.@:/«-]")
MAX_SHOWN = 4


@dataclass(frozen=True)
class Link:
    shown: bool
    changed: list[str] = field(default_factory=list)  # names from the change that nothing ties to the failure

    def missing(self, entity: str) -> str:
        what = ", ".join(self.changed[:MAX_SHOWN]) or "the suspected cause"
        return (f"The link is unproven: it could not be shown that {what} affected {entity}. No cited record connects them; "
                f"look for a log entry or run of {entity} that names what changed")


@dataclass(frozen=True)
class _Record:
    ev: Evidence
    text: str

    @property
    def data(self) -> dict:
        try:
            d = json.loads(self.text[self.text.index("{"):])
        except ValueError:
            return {}
        return d if isinstance(d, dict) else {}


def _cited(ev: Evidence, quote: str) -> list[_Record]:
    """The lines of the evidence that the quote covers, found the way the validator matches quotes."""
    lines = [n for l in ev.content.splitlines() if (n := normalize(l))]
    hay, spans, pos = " ".join(lines), [], 0
    for l in lines:
        spans.append((pos, pos + len(l), l))
        pos += len(l) + 1
    out, pos = [], 0
    for frag in filter(None, (normalize(f) for f in quote.split(ELLIPSIS))):
        i = hay.find(frag, pos)
        if i < 0:
            return []
        pos = i + len(frag)
        out += [_Record(ev, l) for a, b, l in spans if a < pos and b > i]
    return _unique(out)


def _unique(rs: Iterable[_Record]) -> list[_Record]:
    seen: dict[tuple[str, str], _Record] = {}
    for r in rs:
        seen.setdefault((r.ev.id, r.text), r)
    return list(seen.values())


def _strings(value: object, keys: set[str] | None = None, inside: bool = False) -> list[str]:
    """Every string under ``keys`` (or all of them)."""
    if isinstance(value, dict):
        return [s for k, v in value.items() for s in _strings(v, keys, inside or keys is None or k in keys)]
    if isinstance(value, list):
        return [s for v in value for s in _strings(v, keys, inside)]
    return [value] if inside and isinstance(value, str) else []


def _identifiers(strings: Iterable[str], plain_words: bool) -> list[str]:
    """Names that can identify a component: ``sa:job-runner`` gives ``job-runner``; ``jobs/load_x.sql`` also ``load_x``."""
    out: dict[str, None] = {}
    for s in strings:
        s = s.strip()
        if not s or " " in s or len(s) > 200:
            continue
        last = s.rsplit("/", 1)[-1]
        parts = [p for seg in s.split("/") for p in (seg, seg.rsplit(".", 1)[0] if seg == last and "/" in s else seg)] \
            if "/" in s else [s.rsplit(":", 1)[-1]]
        for p in parts:
            if len(p) >= 3 and p.lower() not in _VOCAB and (_DISTINCT.search(p) or (plain_words and "/" not in s)):
                out[p] = None
    return list(out)


def _names(name: str, text: str) -> bool:
    return re.search(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])", text, re.I) is not None


def _where(r: _Record) -> list[str]:
    return _identifiers([*_strings(r.data, _WHERE), *_strings(r.ev.request, _WHERE)], plain_words=True)


def _what(r: _Record) -> list[str]:
    """Names of the things that changed: the account in a policy change, the column in a schema change."""
    d = r.data
    found: list[str] = []
    for item in (x for k in _WHAT for x in (d.get(k) or []) if isinstance(x, dict)):
        for k, v in item.items():
            if k == "path":
                found += _identifiers(str(v).split("."), plain_words=True)
            elif isinstance(v, str) and k not in ("change", "action"):
                if k not in ("before", "after") or _COMPOUND.search(v):  # a plain value or type name identifies nothing
                    found += _identifiers([v], plain_words=True)
    m = _SCHEMA_LINE.match(r.text) if r.ev.kind is EvidenceKind.SCHEMA else None
    if m:
        found += _identifiers(m.group(1).split("."), plain_words=True)
    return list(dict.fromkeys(found))


def _is_about(r: _Record, entity: str) -> bool:
    """The record names the component, or the source was asked for that component only."""
    if r.ev.kind in CHANGE_KINDS and r.data:  # what was changed; not who changed it or what they wrote about it
        texts = _strings(r.data, _WHERE | _WHAT)
    else:
        texts = [] if r.ev.author_asserted else [r.text]
    asked = [] if r.ev.author_asserted else _strings(r.ev.request, _WHERE)
    return any(_names(entity, t) for t in [*texts, *asked])


def _tied(r: _Record, others: list[_Record], entity: str) -> bool:
    if _is_about(r, entity):
        return True
    what, where = _what(r), _where(r)
    for o in others:
        if o.ev.author_asserted or o.ev.kind in CHANGE_KINDS or not _is_about(o, entity):
            continue
        dependency = o.ev.tool.startswith("lineage.")
        # an unchanged part of the component may be what the failing one uses, so a dependency needs a whole-component change
        names = where if not what else [] if dependency else what
        if any(_names(n, o.text) for n in names):
            return True
    return False


def check_link(root: str, claims: list[Claim], evidence: dict[str, Evidence], entity: str) -> Link:
    by_id = {c.id: c for c in claims}
    ids = closure_of(root, claims)
    links = [by_id[i] for i in ids if i in by_id and by_id[i].type is ClaimType.CAUSAL_LINK]
    effects = {l.depends_on[1] for l in links}
    causes = {l.depends_on[0] for l in links} - effects

    def records(claim_ids: Iterable[str]) -> list[_Record]:
        return _unique(r for i in sorted(claim_ids) if i in by_id for ref in by_id[i].refs
                       if ref.stance == "supports" and (ev := evidence.get(ref.evidence_id))
                       and ev.observability is Observability.FOUND for r in _cited(ev, ref.quote))

    everything = records(ids)
    origin = records(causes or {root})
    changes = [r for r in origin if r.ev.kind in CHANGE_KINDS] or \
        [r for r in records({root}) if r.ev.kind in CHANGE_KINDS]
    checked = changes or origin
    if any(_tied(r, everything, entity) for r in checked):
        return Link(True)
    return Link(False, list(dict.fromkeys(n for r in checked for n in (_what(r) or _where(r)))))
