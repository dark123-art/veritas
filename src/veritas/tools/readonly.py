"""Read-only enforcement: write/exec verb guard and the ReadOnlyTools facade.

The facade is the only object handed to probes. It has no generic ``request()``
escape hatch: a call is ``tools.call("<tool>", "<op>", **params)`` and both the
tool and the op must be registered, and no argument may contain a write/exec verb.
The verb guard is defence in depth on top of the allow-list (design §1.1 L2/L3).
"""
from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any, Iterable

if TYPE_CHECKING:  # pragma: no cover
    from .base import Tool


class ReadOnlyViolation(PermissionError):
    """Raised whenever a call is not provably read-only. Never caught inside the agent."""


_SQL_OBJ = (
    r"(?:TABLE|VIEW|MATERIALIZED\s+VIEW|SCHEMA|DATABASE|DATASET|FUNCTION|PROCEDURE|"
    r"INDEX|ROLE|USER|MODEL|SEQUENCE|TRIGGER|EXTERNAL\s+TABLE|SNAPSHOT\s+TABLE|"
    r"TEMP(?:ORARY)?\s+TABLE|ROW\s+ACCESS\s+POLICY|CAPACITY|RESERVATION)"
)
_ID = r"[\w.`\"\[\]-]+"

_RAW_PATTERNS: list[tuple[str, str]] = [
    # --- SQL DML / DDL / DCL / scripting
    ("sql:INSERT", r"\bINSERT\s+(?:OR\s+\w+\s+)?(?:INTO\b|OVERWRITE\b)"),
    ("sql:UPDATE", rf"\bUPDATE\s+{_ID}(?:\s+(?:AS\s+)?\w+)?\s+SET\b"),
    ("sql:DELETE", r"\bDELETE\s+(?:FROM\b|\w+\s+WHERE\b)"),
    ("sql:MERGE", r"\bMERGE\s+(?:INTO\s+)?" + _ID + r"\s+(?:AS\s+\w+\s+)?USING\b"),
    ("sql:TRUNCATE", r"\bTRUNCATE\b"),
    ("sql:DROP", r"\bDROP\s+(?:IF\s+EXISTS\s+)?" + _SQL_OBJ),
    ("sql:ALTER", r"\bALTER\s+" + _SQL_OBJ),
    ("sql:CREATE", r"\bCREATE\s+(?:OR\s+REPLACE\s+)?" + _SQL_OBJ),
    ("sql:GRANT", r"\b(?:GRANT|REVOKE)\s+[\w\s,.*`'\"-]+?\s+(?:ON|TO|FROM)\b"),
    ("sql:EXPORT", r"\bEXPORT\s+DATA\b"),
    ("sql:LOAD", r"\bLOAD\s+DATA\b"),
    ("sql:CALL", r"(?:^|;)\s*CALL\s+" + _ID + r"\s*\("),
    ("sql:EXECUTE", r"\bEXECUTE\s+IMMEDIATE\b"),
    ("sql:SCRIPT", r"\bBEGIN\s+(?:TRANSACTION|TRAN)\b|\bCOMMIT\s+TRANSACTION\b"),
    ("sql:INTO", r"\bSELECT\b[^;]*\bINTO\s+(?:OUTFILE|DUMPFILE|TEMP|TABLE)\b"),
    # --- shell
    ("sh:rm", r"(?:^|[;&|`(\s])rm\s+(?:-\S+\s+)*\S"),
    ("sh:rmdir", r"(?:^|[;&|`(\s])(?:rmdir|unlink|shred)\s+\S"),
    ("sh:mv-cp", r"(?:^|[;&|`(\s])(?:mv|cp|ln|touch|mkdir|tee|truncate|dd|mkfs\S*)\s+\S"),
    ("sh:perm", r"(?:^|[;&|`(\s])(?:chmod|chown|chgrp)\s+\S"),
    ("sh:sudo", r"(?:^|[;&|`(\s])(?:sudo|su)\s+\S"),
    ("sh:redirect", r"\s\d?>>?\s*(?:/(?!dev/null)|~|\.\.?/)\S"),
    ("sh:sed-i", r"\bsed\s+(?:-\w*\s+)*-i\b"),
    ("sh:power", r"(?:^|[;&|`(\s])(?:shutdown|reboot|halt|poweroff|kill|killall|pkill)\b"),
    ("sh:systemctl", r"\b(?:systemctl|service)\s+(?:\S+\s+)?(?:start|stop|restart|reload|enable|disable|mask)\b"),
    ("sh:pkg", r"\b(?:apt(?:-get)?|yum|dnf|pip3?|npm|brew)\s+(?:install|remove|uninstall|upgrade)\b"),
    ("sh:curl-write", r"\b(?:curl|wget|http)\b[^|;&]*(?:-X\s*|--request\s+)(?:POST|PUT|PATCH|DELETE)\b"),
    ("sh:curl-data", r"\bcurl\b[^|;&]*\s(?:-d|--data(?:-\w+)?|-F|--form|-T|--upload-file)\b"),
    ("sh:eval", r"(?:^|[;&|`(\s])(?:eval|exec|source)\s+\S|\bbash\s+-c\b|\bsh\s+-c\b|\bpowershell\b[^;]*-c(?:ommand)?\b"),
    ("sh:subst", r"\$\([^)]*\)"),
    ("sh:chain", r";\s*(?:rm|mv|cp|dd|curl|wget|kill|sudo|chmod|chown|git|kubectl|gcloud|gsutil|bq|terraform|docker)\b"),
    # --- git
    ("git:write", r"\bgit\s+(?:-\S+\s+(?:\S+\s+)?)*(?:push|commit|add|rm|mv|reset|checkout|switch|restore|merge|rebase|"
                  r"cherry-pick|revert|pull|fetch|clone|init|clean|stash|tag|branch\s+-[dDmM]|config|apply|am|"
                  r"filter-branch|gc|prune|update-ref|worktree|submodule\s+update|remote\s+(?:add|remove|set-url))\b"),
    # --- kubernetes / cloud / infra
    ("k8s:write", r"\bkubectl\s+(?:-\S+\s+(?:\S+\s+)?)*(?:apply|create|delete|patch|replace|edit|scale|annotate|label|"
                  r"taint|cordon|uncordon|drain|exec|cp|run|expose|set|rollout|autoscale|debug|attach|port-forward|"
                  r"certificate|auth\s+reconcile)\b"),
    ("helm:write", r"\bhelm\s+(?:install|upgrade|uninstall|delete|rollback)\b"),
    ("tf:write", r"\b(?:terraform|tofu|pulumi)\s+(?:apply|destroy|import|taint|untaint|state\s+(?:rm|mv|push)|up|refresh)\b"),
    ("docker:write", r"\bdocker\s+(?:run|rm|rmi|kill|stop|start|restart|exec|push|build|cp|commit|prune|compose\s+(?:up|down))\b"),
    ("gcloud:write", r"\bgcloud\b[^|;&]*?\b(?:update|delete|create|patch|deploy|import|export|cancel|resize|"
                     r"add-iam-policy-binding|remove-iam-policy-binding|set-iam-policy|set-[\w-]+|add-[\w-]+|"
                     r"remove-[\w-]+|enable|disable|start|stop|reset|restart|suspend|resume|run|execute|"
                     r"trigger|submit|ssh|scp|copy-files|move|rename|undelete|restore|promote|rollback|"
                     r"login|revoke|set-value|unset)\b"),
    ("gsutil:write", r"\bgsutil\s+(?:-\S+\s+)*(?:rm|cp|mv|rsync|setmeta|acl|iam|defacl|label|lifecycle|notification|"
                     r"retention|rewrite|compose|mb|rb|versioning|cors|logging|web|kms|hmac)\b"),
    ("gcs:write", r"\bgcloud\s+storage\s+(?:rm|cp|mv|rsync|buckets\s+(?:create|delete|update))\b"),
    ("bq:write", r"\bbq\s+(?:--\S+\s+)*(?:rm|load|insert|update|mk|cp|extract|truncate|cancel|undelete|wait\s+--wait)\b"),
    ("aws:write", r"\baws\b[^|;&]*?\b(?:put-\S+|delete-\S+|create-\S+|update-\S+|terminate-\S+|run-\S+|"
                  r"start-\S+|stop-\S+|attach-\S+|detach-\S+|modify-\S+|invoke|rm|cp|mv|sync|rb|mb)\b"),
    ("az:write", r"\baz\b[^|;&]*?\b(?:create|delete|update|set|start|stop|restart|deploy|remove|add|assign)\b"),
    ("airflow:write", r"\bairflow\s+(?:dags\s+(?:trigger|pause|unpause|delete|backfill)|tasks\s+(?:run|clear|test)|"
                      r"db\s+(?:migrate|reset|upgrade|downgrade)|connections\s+(?:add|delete)|variables\s+(?:set|delete)|"
                      r"users\s+(?:create|delete))\b"),
    # --- HTTP verb passed as data
    ("http:method", r"^\s*(?:POST|PUT|PATCH|DELETE)\s+(?:https?://|/)\S*"),
]

WRITE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (name, re.compile(pat, re.IGNORECASE | re.DOTALL)) for name, pat in _RAW_PATTERNS
]

_SQL_BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
_SQL_LINE_COMMENT = re.compile(r"(?:--|#)[^\n]*")
_WS = re.compile(r"\s+")

# Operation names that are write-ish by construction. Checked when a Tool subclass is defined
# and when an op is invoked, so a write op can neither be allow-listed nor called.
_WRITE_OP_TOKENS = frozenset(
    "insert update upsert delete drop alter create write put post patch set apply exec execute run "
    "remove rm push truncate grant revoke kill restart start stop deploy import load upload copy move "
    "merge commit reset rollback cancel trigger enable disable replace edit scale attach detach call "
    "request raw send publish submit add clear purge git kubectl gcloud gsutil bq shell sh bash".split()
)

# An operation is allowed only if its name starts with a word that reads. Any other name is refused, known or not.
_READ_VERBS = frozenset("get list query read search find fetch lookup show describe inspect count history log logs series "
                        "changes diff compare upstream downstream status view peek".split())
MAX_ARGUMENT = 4_000  # characters; names, times and filters are far shorter

# Words inside a name: acronym runs (DROP), Capitalised/lowercase words, digit runs.
_OP_WORD = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|[0-9]+")


def tokenize_op(op: str) -> list[str]:
    """Split an op name into lowercase words on non-alphanumerics, ``_``, ``-`` and camelCase."""
    return [w.lower() for w in _OP_WORD.findall(op)]


def normalize(text: str) -> str:
    """Strip SQL comments and collapse whitespace so ``DROP/**/TABLE`` is seen as ``DROP TABLE``."""
    t = _SQL_BLOCK_COMMENT.sub(" ", text)
    t = t.replace("\\n", " ").replace("\\t", " ")
    return _WS.sub(" ", t).strip()


def find_write_verbs(text: str) -> list[str]:
    """Return the names of every write/exec pattern found in ``text`` (empty if none)."""
    candidates = {normalize(text)}
    # Line comments are stripped in a second view: keeps `-- note` benign but still scans code.
    candidates.add(normalize(_SQL_LINE_COMMENT.sub(" ", text)))
    hits: list[str] = []
    for cand in candidates:
        for name, rx in WRITE_PATTERNS:
            if name not in hits and rx.search(cand):
                hits.append(name)
    return hits


# Commands whose names are also ordinary words: "the source table", "service account", "commits that touch a file".
_ALSO_A_WORD = re.compile(r"\b(?:source|exec|eval|touch|kill|halt|shutdown|reboot|unlink|service|grant|revoke)\b", re.I)
_PATH = r"""["'`]?(?:\.{0,2}/|~|\$|-\w|\S*(?:\.(?:sh|bash|zsh|env|bashrc|profile|service)\b|/activate\b|/bin/))"""
_LOOKS_LIKE_ARGUMENT = {
    "source": re.compile(_PATH), "eval": re.compile(_PATH), "touch": re.compile(_PATH), "unlink": re.compile(_PATH),
    "exec": re.compile(_PATH + r"|(?:ba|z)?sh\b|python\w*\b"),
    "kill": re.compile(r"-\w|%?\d|\$"), "halt": re.compile(r"-\w"), "reboot": re.compile(r"-\w"),
    "shutdown": re.compile(r"-\w|now\b|\+\d"),
    "service": re.compile(r"[\w@.-]+\s+(?:start|stop|restart|reload)\s*(?:$|[;&|.`'\"])", re.I),
}


def find_commands_in_prose(text: str) -> list[str]:
    """``find_write_verbs`` for sentences written for a person. A word that is also a command counts only where it is used
    as one: after a pipe or ``&``, with an argument such as a path or a flag, or, for GRANT and REVOKE, in capitals. Tool
    calls never go through this: ``assert_read_only`` keeps the strict reading."""
    text = normalize(text)

    def keep(m: re.Match[str]) -> str:
        word, rest = m.group(), text[m.end():].lstrip()
        if word.lower() in ("grant", "revoke"):
            used = word.isupper()
        else:
            used = bool(re.search(r"[&|]\s*$", text[:m.start()]) or _LOOKS_LIKE_ARGUMENT[word.lower()].match(rest))
        return word if used else "_"
    return find_write_verbs(_ALSO_A_WORD.sub(keep, text))


def is_write_op_name(op: str) -> bool:
    """True unless the name starts with a known read verb and holds no write verb."""
    words = tokenize_op(op)
    return not words or words[0] not in _READ_VERBS or any(w in _WRITE_OP_TOKENS for w in words)


def _walk_strings(value: Any) -> Iterable[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _walk_strings(v)
    elif isinstance(value, (list, tuple, set, frozenset)):
        for v in value:
            yield from _walk_strings(v)


def assert_read_only(op: str, params: dict[str, Any]) -> None:
    """Raise ReadOnlyViolation if the op name or any string argument carries a write/exec verb."""
    if is_write_op_name(op):
        raise ReadOnlyViolation(f"operation name {op!r} is not a known read operation")
    for s in _walk_strings(params):
        if len(s) > MAX_ARGUMENT:
            raise ReadOnlyViolation(f"argument of {len(s)} characters is too long")
        hits = find_write_verbs(s)
        if hits:
            raise ReadOnlyViolation(f"argument rejected as non-read-only ({', '.join(hits)}): {s[:80]!r}")


class ReadOnlyTools:
    """Facade given to probes. Dispatches only to registered tools and their allow-listed ops."""

    def __init__(self, tools: Iterable["Tool"] = ()):
        self._tools: dict[str, "Tool"] = {}
        for t in tools:
            self.register(t)

    def register(self, tool: "Tool") -> None:
        if tool.name in self._tools:
            raise ValueError(f"tool {tool.name!r} already registered")
        self._tools[tool.name] = tool

    def tool_names(self) -> list[str]:
        return sorted(self._tools)

    def ops(self, tool: str) -> list[str]:
        return sorted(self._tools[tool].allowed_ops) if tool in self._tools else []

    def call(self, tool: str, op: str, **params: Any) -> Any:
        t = self._tools.get(tool)
        if t is None:
            raise ReadOnlyViolation(f"unknown tool {tool!r}; allowed: {self.tool_names()}")
        return t.call(op, **params)
