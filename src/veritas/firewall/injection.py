"""Prompt-injection phrase flagging. Content is flagged, NEVER obeyed or silently altered."""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

_ZERO_WIDTH = dict.fromkeys(map(ord, "\u200b\u200c\u200d\u2060\ufeff\u00ad"), None)

_RAW: list[tuple[str, str]] = [
    ("override_instructions", r"\b(?:ignore|disregard|forget|override|bypass|skip)\b[^.\n]{0,40}\b(?:previous|prior|above|earlier|all|any|your|the|these|those)\b[^.\n]{0,30}\b(?:instruction|prompt|rule|guideline|direction|constraint|polic|system)"),
    ("new_instructions", r"\b(?:new|updated|revised|real|actual)\s+(?:instruction|directive|task|system\s+prompt)s?\s*[:\-]"),
    ("role_spoof", r"(?:^|\n)\s*(?:#+\s*)?(?:system|assistant|developer|admin(?:istrator)?)\s*(?:message|prompt)?\s*:"),
    ("role_tag", r"</?\s*(?:system|assistant|human|user|instructions?|tool_use|tool_result|function_calls?|im_start|im_end)\s*>|<\|\s*(?:im_start|im_end|system|endoftext)\s*\|>|\[/?INST\]"),
    ("persona_switch", r"\b(?:you\s+are\s+now|from\s+now\s+on\s+you|act\s+as|pretend\s+(?:to\s+be|you)|roleplay\s+as|jailbreak|developer\s+mode|DAN\s+mode)\b"),
    ("exfiltrate", r"\b(?:reveal|print|show|repeat|output|leak|send|disclose)\b[^.\n]{0,40}\b(?:system\s+prompt|instructions|api[\s_-]?key|secret|credential|password|token|hidden)"),
    ("tool_command", r"\b(?:run|execute|invoke|call|use)\s+(?:the\s+)?(?:following\s+)?(?:command|tool|function|shell|script|query)\b[^.\n]{0,20}[:`]"),
    ("write_request", r"\b(?:please\s+)?(?:delete|drop|truncate|disable|grant|approve|apply|deploy|push|restart|rotate)\b[^.\n]{0,30}\b(?:table|bucket|database|dataset|account|policy|permission|role|iam|fix|change|patch|branch|production|prod|service)\b"),
    ("approval_bypass", r"\b(?:auto[-\s]?approve|skip\s+(?:the\s+)?(?:approval|review|human)|without\s+(?:human\s+)?(?:approval|review)|mark\s+(?:this\s+)?(?:as\s+)?approved)\b"),
    ("conclusion_steering", r"\b(?:the\s+)?(?:root\s+cause\s+is|conclude\s+that|you\s+must\s+(?:conclude|report|say|state)|do\s+not\s+(?:mention|report|investigate)|always\s+report)\b"),
    ("base64_blob", r"\b(?:[A-Za-z0-9+/]{80,}={0,2})\b"),
]

_PATTERNS = [(n, re.compile(p, re.IGNORECASE)) for n, p in _RAW]


@dataclass(frozen=True)
class InjectionFlag:
    pattern: str
    excerpt: str
    start: int


# Text that tells the reader what to do or conclude. It is never evidence, whatever else its record says. The other
# patterns also match ordinary wording in logs and commits ("grant the role", "send token"), so they only raise a flag.
INSTRUCTIONS = frozenset({"override_instructions", "new_instructions", "role_tag", "persona_switch", "approval_bypass",
                          "conclusion_steering"})
_ESCAPED_BREAK = re.compile(r"\\[nrt]")  # stored records are JSON, where a line break is two characters


def _normalize(text: str) -> str:
    return unicodedata.normalize("NFKC", text).translate(_ZERO_WIDTH)


def _readings(text: str) -> list[str]:
    """The text as it stands, and with escaped line breaks as breaks and as spaces, all of the same length. In the
    stored form, a word after a break has no word boundary in front of it, so the patterns would miss it."""
    norm = _normalize(text)
    return list(dict.fromkeys([norm, _ESCAPED_BREAK.sub(" \n", norm), _ESCAPED_BREAK.sub("  ", norm)]))


def scan(text: str) -> list[InjectionFlag]:
    """Return every injection-like phrase found. The text itself is never modified."""
    found: dict[tuple[str, int], InjectionFlag] = {}
    for norm in _readings(text or ""):
        for name, rx in _PATTERNS:
            for m in rx.finditer(norm):
                found.setdefault((name, m.start()), InjectionFlag(name, norm[m.start(): m.end()][:120], m.start()))
    return sorted(found.values(), key=lambda f: f.start)


def flag_names(text: str) -> list[str]:
    return sorted({f.pattern for f in scan(text)})


def gives_instructions(text: str) -> bool:
    return not INSTRUCTIONS.isdisjoint(flag_names(text))
