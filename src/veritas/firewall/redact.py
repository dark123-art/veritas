"""Deterministic secret/PII masking applied before storage or any LLM call.

Placeholders look like ``«EMAIL_3f9a1c»`` where the suffix is HMAC(run_key, value). Within a run
the same value always yields the same placeholder (so correlation and quote matching still work),
different values yield different ones, and the value cannot be recovered from the placeholder.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
from dataclasses import dataclass, field
from typing import Any

PLACEHOLDER_RE = re.compile(r"«[A-Z_]+_[0-9a-f]{6}»")
_SUFFIX_LEN = 6


@dataclass(frozen=True)
class Finding:
    kind: str
    placeholder: str
    start: int
    end: int


@dataclass
class MaskResult:
    text: str
    findings: list[Finding] = field(default_factory=list)

    @property
    def counts(self) -> dict[str, int]:
        out: dict[str, int] = {}
        for f in self.findings:
            out[f.kind] = out.get(f.kind, 0) + 1
        return out


def _luhn(digits: str) -> bool:
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0


def _card_ok(m: re.Match[str]) -> bool:
    digits = re.sub(r"\D", "", m.group("v"))
    return 13 <= len(digits) <= 19 and _luhn(digits)


def _phone_ok(m: re.Match[str]) -> bool:
    digits = re.sub(r"\D", "", m.group("v"))
    return 10 <= len(digits) <= 15


# (kind, regex, validator). If the regex has a group named ``v`` only that group is masked.
# Earlier entries win overlaps.
_RULES: list[tuple[str, re.Pattern[str], Any]] = [
    ("PRIVATE_KEY", re.compile(
        r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----.*?(?:-----END (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----|\Z)",
        re.DOTALL), None),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{5,}\.eyJ[A-Za-z0-9_-]{5,}\.[A-Za-z0-9_-]*"), None),
    ("CONN_PASSWORD", re.compile(r"\b[a-zA-Z][a-zA-Z0-9+.-]*://[^\s:/@]+:(?P<v>[^\s@/]+)@"), None),
    ("API_KEY", re.compile(
        r"\b(?:sk-ant-[A-Za-z0-9_-]{16,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|"
        r"AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|"
        r"glpat-[A-Za-z0-9_-]{16,}|xox[abprs]-[A-Za-z0-9-]{10,}|ya29\.[A-Za-z0-9_-]{20,}|"
        r"SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}|sq0[a-z]{3}-[A-Za-z0-9_-]{20,}|"
        r"(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{16,})"), None),
    ("TOKEN", re.compile(r"\b[Bb]earer\s+(?P<v>[A-Za-z0-9._~+/=-]{12,})"), None),
    ("BASIC_AUTH", re.compile(
        r"(?i)authorization[\"']?\s*[:=]\s*[\"']?basic\s+(?P<v>[A-Za-z0-9+/=_-]{4,})"), None),
    # The keyword may follow a prefix (DB_PASSWORD, SLACK_TOKEN, dbPassword) but not sit inside a word.
    ("PASSWORD", re.compile(
        r"(?i)(?:(?<![A-Za-z])|(?-i:(?<=[a-z])(?=[A-Z])))"
        r"(?:pass(?:word|wd)?|pwd|secret(?:[_-]?key)?|api[_-]?key|access[_-]?key|auth[_-]?token|"
        r"token|client[_-]?secret|private[_-]?key)[\"']?\s*[:=]\s*[\"']?(?P<v>[^\s\"',;&]{4,})"), None),
    ("EMAIL", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b"), None),
    ("SSN", re.compile(r"(?<![\d-])\d{3}-\d{2}-\d{4}(?![\d-])"), None),
    ("CARD", re.compile(r"(?<![\w-])(?P<v>(?:\d[ -]?){12,18}\d)(?![\w-])"), _card_ok),
    ("PHONE", re.compile(
        r"(?<![\w.:-])(?P<v>(?:\+\d{1,3}[ .-]?)?(?:\(\d{2,4}\)[ .-]?|\d{2,4}[ .-])\d{3,4}[ .-]\d{3,4}(?:[ .-]\d{1,4})?)(?![\w-])"),
     _phone_ok),
]


# A field whose NAME ends in one of these holds a secret, whatever its value looks like.
_SECRET_FIELD = re.compile(
    r"(?:^|[_.-])(?:password|passwd|pwd|secret|secret_?key|api_?key|access_?key|auth_?token|token|"
    r"client_?secret|private_?key|authorization)$")
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")


def _secret_field(name: object) -> bool:
    return isinstance(name, str) and bool(_SECRET_FIELD.search(_CAMEL.sub("_", name).lower()))


class Masker:
    def __init__(self, run_key: bytes | str | None = None):
        if run_key is None:
            run_key = os.urandom(32)
        self._key = run_key.encode() if isinstance(run_key, str) else run_key
        if not self._key:
            raise ValueError("run_key must not be empty")

    def placeholder(self, kind: str, value: str) -> str:
        digest = hmac.new(self._key, f"{kind}\0{value}".encode(), hashlib.sha256).hexdigest()
        return f"«{kind}_{digest[:_SUFFIX_LEN]}»"

    def mask(self, text: str) -> MaskResult:
        if not text:
            return MaskResult(text or "")
        spans: list[tuple[int, int, str]] = []
        taken: list[tuple[int, int]] = []
        for kind, rx, validator in _RULES:
            for m in rx.finditer(text):
                if validator is not None and not validator(m):
                    continue
                s, e = m.span("v") if "v" in rx.groupindex else m.span()
                if e <= s or any(s < te and ts < e for ts, te in taken):
                    continue
                if PLACEHOLDER_RE.fullmatch(text[s:e]):
                    continue
                taken.append((s, e))
                spans.append((s, e, kind))
        if not spans:
            return MaskResult(text)
        spans.sort()
        out, pos, findings = [], 0, []
        for s, e, kind in spans:
            ph = self.placeholder(kind, text[s:e])
            out.append(text[pos:s])
            out.append(ph)
            findings.append(Finding(kind, ph, s, e))
            pos = e
        out.append(text[pos:])
        return MaskResult("".join(out), findings)

    def mask_text(self, text: str) -> str:
        return self.mask(text).text

    def mask_obj(self, obj: Any) -> Any:
        """Mask every string (values only) in nested dict/list/tuple structures. The whole value of a
        secret-named field is masked."""
        if isinstance(obj, str):
            return self.mask_text(obj)
        if isinstance(obj, dict):
            return {k: self._mask_secret(v) if _secret_field(k) else self.mask_obj(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self.mask_obj(v) for v in obj]
        if isinstance(obj, tuple):
            return tuple(self.mask_obj(v) for v in obj)
        return obj

    def _mask_secret(self, value: Any) -> Any:
        if isinstance(value, bool) or not isinstance(value, (str, int, float)):
            return self.mask_obj(value)
        text = str(value)
        if not text or PLACEHOLDER_RE.fullmatch(text):
            return value
        return self.placeholder("SECRET", text)
