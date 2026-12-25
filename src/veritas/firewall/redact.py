"""Deterministic secret/PII masking applied before storage or any LLM call.

Placeholders look like ``«EMAIL_3f9a1c»`` where the suffix is HMAC(run_key, value). Within a run
the same value always yields the same placeholder (so correlation and quote matching still work),
different values yield different ones, and the value cannot be recovered from the placeholder.
"""
from __future__ import annotations

import hashlib
import hmac
import json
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


def _mixed(m: re.Match[str]) -> bool:
    """Looks generated: letters and digits, so an ordinary word after the keyword stays readable."""
    v = m.group("v")
    return bool(re.search(r"\d", v) and re.search(r"[A-Za-z]", v))


def _key_line(m: re.Match[str]) -> bool:
    v = m.group()
    return all(re.search(c, v) for c in ("[a-z]", "[A-Z]", r"\d"))


# Names of things that are secret, as they appear in running text.
_NAMES = (r"(?:pass(?:word|wd|phrase|code)s?|pwd|secret(?:[_-]?(?:key|value))?s?|credentials?|"
          r"(?:api|access|account|shared|shared[_-]?access|signing|encryption|master|private)[_-]?key|"
          r"(?:auth|access|refresh|session|id)[_-]?token|token(?:[_-]?value)?|client[_-]?secret|session[_-]?(?:id|key)|cookie)")
# The name may follow a prefix (DB_PASSWORD, SLACK_TOKEN, dbPassword) but not sit inside a word.
_KEYWORD = r"(?:(?<![A-Za-z])|(?-i:(?<=[a-z])(?=[A-Z])))" + _NAMES
_ASSIGN = r"""(?:\\?["'])?\s{0,5}(?:=>|[:=：＝])\s{0,5}(?:\\?["'])?"""
# A value ends at white space or a quote, and at , ; & if another "name=" follows. "ab;cd" is one password.
_VALUE = r"""(?P<v>(?:(?![,;&]\s{0,3}[\w.%-]{1,40}\s{0,3}[=:])(?!,(?:\s|$))[^\s"'\\]){3,400})"""

# (kind, regex, validator). If the regex has a group named ``v`` only that group is masked. Earlier entries win overlaps.
# Every repeat that can start at many places is bounded, so that one long line cannot stall a run.
_RULES: list[tuple[str, re.Pattern[str], Any]] = [
    ("PRIVATE_KEY", re.compile(
        r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----.*?(?:-----END (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----|\Z)",
        re.DOTALL), None),
    ("KEY_LINE", re.compile(r"(?<![A-Za-z0-9+/=])[A-Za-z0-9+/]{60,76}={0,2}(?![A-Za-z0-9+/=])"), _key_line),  # one line of a key
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{5,4000}\.eyJ[A-Za-z0-9_-]{5,8000}\.[A-Za-z0-9_-]*"), None),
    ("CONN_PASSWORD", re.compile(r"(?<=://)[^\s:/@\"']{0,200}:(?!\d{1,5}(?:[/?,\s\"']|$))(?P<v>[^\s\"'<>]{1,500})@"), None),
    ("API_KEY", re.compile(
        r"\b(?:sk-ant-[A-Za-z0-9_-]{16,}|sk-[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|"
        r"AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|"
        r"glpat-[A-Za-z0-9_-]{16,}|xox[abprs]-[A-Za-z0-9-]{10,}|xapp-[A-Za-z0-9-]{10,}|ya29\.[A-Za-z0-9_-]{20,}|"
        r"SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}|sq0[a-z]{3}-[A-Za-z0-9_-]{20,}|GOCSPX-[A-Za-z0-9_-]{10,}|"
        r"npm_[A-Za-z0-9]{20,}|hf_[A-Za-z0-9]{20,}|pypi-[A-Za-z0-9_-]{16,}|do[pors]_v1_[a-f0-9]{40,}|whsec_[A-Za-z0-9+/=]{16,}|"
        r"(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{16,})"), None),
    ("WEBHOOK", re.compile(r"hooks\.slack\.com/services/(?P<v>[\w/-]{8,200})"), None),
    ("TOKEN", re.compile(r"(?i)\bbearer\s{1,5}(?P<v>[A-Za-z0-9._~+/=-]{12,})"), None),
    ("AUTH", re.compile(
        r"(?i)authorization[\"'\\]{0,3}\s{0,5}[:=]\s{0,5}[\"'\\]{0,3}(?:basic|token|api-?key|digest|negotiate|key)\s{1,5}"
        r"(?P<v>[A-Za-z0-9+/=_.~-]{4,})"), None),
    ("BASIC_AUTH", re.compile(r"\b[Bb]asic\s{1,5}(?P<v>[A-Za-z0-9+/]{12,}={0,2})"), _mixed),
    ("PASSWORD", re.compile(r"(?i)" + _KEYWORD + _ASSIGN + r"[^\s\"']{1,200}\s{1,3}->\s{1,3}(?P<v>[^\s\"']{3,400})"), None),
    ("PASSWORD", re.compile(r"(?i)" + _KEYWORD + _ASSIGN + _VALUE), None),
    ("PASSWORD", re.compile(r"(?i)" + _KEYWORD + r"\s{1,3}(?:is|was)\s{1,3}(?P<v>[^\s\"',;]{6,200})"), _mixed),
    ("PASSWORD", re.compile(
        r"(?i)(?<!\S)--?(?:password|passwd|pwd|pass|token|secret|api-?key)(?:\s{1,3}|=)[\"']?(?P<v>[^\s\"'-][^\s\"']{2,200})"), None),
    ("PASSWORD", re.compile(r"(?<!\S)(?:-u|--user)\s{0,3}[^\s:\"']{1,100}:(?P<v>[^\s\"']{3,200})"), None),
    ("PASSWORD", re.compile(r"\b(?:mysql|mariadb)\w{0,10}\s[^|;\n]{0,200}?\s-p(?P<v>[^\s\"']{3,200})"), None),
    ("SIGNATURE", re.compile(r"(?i)[?&](?:[\w-]{0,30}(?:sig|signature|key|token|auth|password|secret))=(?P<v>[^&\s\"'#]{4,2000})"), None),
    ("EMAIL", re.compile(r"\b[\w.%+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){0,8}\.[^\W\d_]{2,24}\b"), None),
    ("SSN", re.compile(r"(?<![\d-])\d{3}-\d{2}-\d{4}(?![\d-])"), None),
    ("CARD", re.compile(r"(?<![\w-])(?P<v>(?:\d[ -]?){12,18}\d)(?![\w-])"), _card_ok),
    ("PHONE", re.compile(
        r"(?<![\w.:-])(?P<v>(?:\+\d{1,3}[ .-]?)?(?:\(\d{2,4}\)[ .-]?|\d{2,4}[ .-])\d{3,4}[ .-]\d{3,4}(?:[ .-]\d{1,4})?)(?![\w-])"),
     _phone_ok),
]


# A field whose NAME ends in one of these holds a secret, whatever its value looks like. So does everything below it.
_SECRET_FIELD = re.compile(
    r"(?:^|[_.\s\[\]-])(?:pass(?:word|wd|phrase|code)s?|pwd|pass|secrets?|secret_?(?:key|value)s?|credentials?|"
    r"(?:api|access|account|shared|shared_access|signing|encryption|master|private)_?keys?|"
    r"tokens?|token_?value|client_?secret|authorization|cookies?|session_?(?:id|key))\d{0,3}$")
_CAMEL = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
# Counters and flags with such a name: "tokens": 5120, "pass": 12.
_COUNTED = re.compile(r"(?:tokens|pass|credentials|secrets|passwords|cookies)$")
# {"name": "DB_PASSWORD", "value": "..."}: one field names what the others hold. A changed setting is stored like this too.
_NAMING = ("path", "name", "key", "field", "setting", "variable", "parameter", "option", "property", "attribute")
_NAMED = re.compile(r"(?:^|_)(?:value|before|after|old|new|previous|current|from|to|default|data|content|val|string_?value|text)$")
MAX_SCAN = 100_000  # no single text is read beyond this; what is stored of a field is much shorter


def _norm(name: object) -> str:
    return _CAMEL.sub("_", name).lower().replace("-", "_") if isinstance(name, str) else ""


def _secret_field(name: object) -> bool:
    return bool(_SECRET_FIELD.search(_norm(name)))


def _names_a_secret(obj: dict) -> bool:
    """Whether one field of the record says that the others hold a secret, also as a step of a path: ``db.password.v1``."""
    for k in _NAMING:
        if isinstance(v := next((obj[x] for x in obj if _norm(x) == k), None), str) and len(v) <= 300:
            if any(_secret_field(part) for part in re.split(r"[./\[\]:]+", v) if part):
                return True
    return False


MAX_FIELD = 6_000  # characters stored of one field, and of one record in all
MAX_RECORD = 24_000
_LINE_BREAKS = re.compile("[\x85\u2028\u2029]")  # line breaks to some readers, but not to JSON


def shorten(obj: Any, field_limit: int = MAX_FIELD, items: int = 200) -> Any:
    """A masked record at a size that a prompt can hold. What is cut is marked, so that nobody takes it for complete."""
    if isinstance(obj, str):
        obj = _LINE_BREAKS.sub(" ", obj)
        if len(obj) <= field_limit:
            return obj
        head = obj[:field_limit]
        if (i := head.rfind("«")) > head.rfind("»"):  # not through a placeholder
            head = head[:i]
        return f"{head} [cut: {len(obj) - len(head)} more characters]"
    if isinstance(obj, dict):
        out = {shorten(k, 200): shorten(v, field_limit, items) for k, v in list(obj.items())[:items]}
        return {**out, "[cut]": f"{len(obj) - items} more fields"} if len(obj) > items else out
    if isinstance(obj, (list, tuple)):
        out = [shorten(v, field_limit, items) for v in obj[:items]]
        return [*out, f"[cut: {len(obj) - items} more items]"] if len(obj) > items else out
    return obj


def fit(record: Any) -> Any:
    """``shorten`` harder until the whole record fits."""
    for field_limit, items in ((MAX_FIELD, 200), (1_000, 50), (200, 20), (100, 5)):
        out = shorten(record, field_limit, items)
        if len(json.dumps(out, ensure_ascii=False, default=str)) <= MAX_RECORD:
            break
    return out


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
        if len(text) > MAX_SCAN:
            text = text[:MAX_SCAN] + f" [cut: {len(text) - MAX_SCAN} more characters were not read]"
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
        """Mask every string in nested dict/list/tuple structures, keys included. Everything below a secret-named field is
        masked, and so is what a record holds next to the name of a secret."""
        if isinstance(obj, str):
            return self.mask_text(obj)
        if isinstance(obj, dict):
            named = _names_a_secret(obj)
            return {self._key_name(k): self._mask_secret(v, counted=bool(_COUNTED.search(_norm(k)))) if _secret_field(k)
                    else self._mask_secret(v) if named and _NAMED.search(_norm(k)) else self.mask_obj(v)
                    for k, v in obj.items()}
        if isinstance(obj, list):
            return [self.mask_obj(v) for v in obj]
        if isinstance(obj, tuple):
            return tuple(self.mask_obj(v) for v in obj)
        return obj

    def _key_name(self, k: Any, below_secret: bool = False) -> Any:
        if not isinstance(k, str):
            return k
        if below_secret and len(k) >= 8 and re.search(r"\d", k) and re.search(r"[A-Za-z]", k):
            return self.placeholder("SECRET", k)
        return self.mask_text(k)

    def _mask_secret(self, value: Any, counted: bool = False) -> Any:
        if isinstance(value, dict):
            return {self._key_name(k, True): self._mask_secret(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [self._mask_secret(v) for v in value]
        if value is None or isinstance(value, bool) or (counted and isinstance(value, (int, float))):
            return value
        text = str(value)
        if not text or PLACEHOLDER_RE.fullmatch(text):
            return value
        return self.placeholder("SECRET", text)
