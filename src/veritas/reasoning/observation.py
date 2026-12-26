"""Is a check written for a person read-only? It may look at things; it may not run, trigger or change anything.

``tools.readonly`` recognises commands. This module adds plain language: "Run the pipeline" starts work, while "Confirm
that the next scheduled run succeeded" only looks. A verb counts where it is an instruction (at the start of a clause, or
after "to", "by", "manually" ...), not where it is a noun or describes the past. When in doubt the text is refused: the
model then rewords it, or the step is dropped.
"""
from __future__ import annotations

import re

from ..tools.readonly import find_commands_in_prose

# verbs that start work, with their -ing forms
_EXECUTE = {"run": "running", "execute": "executing", "trigger": "triggering", "launch": "launching",
            "start": "starting", "restart": "restarting", "retry": "retrying", "invoke": "invoking",
            "replay": "replaying", "resume": "resuming", "submit": "submitting", "schedule": "scheduling",
            "kick off": "kicking off", "backfill": "backfilling", "reprocess": "reprocessing", "send": "sending",
            "perform": "performing", "simulate": "simulating", "kill": "killing", "reboot": "rebooting",
            "halt": "halting", "shut down": "shutting down"}
# verbs that change state
_CHANGE = {"apply": "applying", "deploy": "deploying", "grant": "granting", "revoke": "revoking", "add": "adding",
           "remove": "removing", "delete": "deleting", "drop": "dropping", "truncate": "truncating", "insert": "inserting",
           "write": "writing", "update": "updating", "create": "creating", "set": "setting", "change": "changing",
           "modify": "modifying", "load": "loading", "enable": "enabling", "disable": "disabling", "stop": "stopping",
           "restore": "restoring", "revert": "reverting", "merge": "merging", "push": "pushing", "reset": "resetting",
           "overwrite": "overwriting", "upload": "uploading", "publish": "publishing", "install": "installing", "touch": "touching"}
_OBSERVE = re.compile(r"\b(?:confirm|check|verify|read|query|compare|inspect|view|look|list|monitor|observe|watch|review|"
                      r"count|describe|examine|see|wait)\b", re.I)


def _alt(words) -> str:
    return "|".join(re.escape(w).replace(r"\ ", r"\s+") for w in sorted(words, key=len, reverse=True))


# "run history", "start time", "load duration": the verb is a noun there
_NOUN = (r"(?![\w-]*\s+(?:histor(?:y|ies)|status(?:es)?|records?|logs?|durations?|times?|dates?|timestamps?|ids?|"
         r"results?|metrics?|latenc(?:y|ies)|throughput|rates?|volumes?|requests?\s+(?:metrics?|counts?|rates?|numbers?|volumes?|latenc(?:y|ies))|events?|counts?|windows?|states?|entr(?:y|ies)|messages?|numbers?)\b)")
_VERBS = _alt([*_EXECUTE, *_CHANGE])
_INSTRUCTION = re.compile(
    r"(?:^|[.;:,\n(]\s*(?:\d+[.)]\s*)?|\b(?:and|then|or|to|by|please|must|should|manually|you|can|also|first|next,)\s+)"
    rf"(?:re-?)?({_VERBS})\b" + _NOUN, re.I)
# "duration and write requests return to normal": two nouns, the first of which is also a verb. They count as nouns only where the
# grammar leaves no doubt: what follows says how they behave, or "write requests" ends a list of things to look at.
_THINGS = r"\s+(?:requests?|operations?|calls?|errors?|failures?|attempts?|activit(?:y|ies)|latenc(?:y|ies)|throughput|traffic|sizes?|speeds?)"
_BEHAVES = re.compile(_THINGS + r"(?:\s+(?:to|on|from|in|per|for|of|by)\s+[\w.\-]+(?:\s+[\w.\-]+)?)?\s+(?:all\s+|both\s+|still\s+|also\s+|again\s+|no\s+longer\s+)?"
                      r"(?:returns?|returned|is|are|was|were|has|have|had|stays?|stayed|remains?|remained|falls?|fell|goes|go|went|comes?|came|"
                      r"decreases?|decreased|declines?|declined|normali[sz]es?|normali[sz]ed|appears?|match(?:es)?|did|do|does)\b", re.I)
_LISTED = re.compile(r"\s+(?:requests?|operations?|errors?|failures?|latenc(?:y|ies)|throughput|sizes?|speeds?)\s*"
                     r"(?=$|[.;)]|per\s+\w|(?:in|during|after|before|of)\s+(?:the\s+)?(?:next|last|latest|following|previous|same|scheduled|change)\b|"
                     r"with\s+(?:the\s+)?(?:day|week|month|baseline|earlier|usual|previous|last|values?|yesterday)\b)", re.I)
_SOURCING = re.compile(r"(?:^|[.;:,(]\s*|\b(?:then|please|to)\s+)(source)\s+(?:the|a|an|your|this)\b", re.I)  # not "source rows"
_BY_DOING = re.compile(rf"\b(?:by|via|through|while|and|then)\s+(?:manually\s+)?(?:re-?)?"
                       rf"({_alt([*_EXECUTE.values(), *_CHANGE.values()])})\b", re.I)
_AFTER_RUNNING = re.compile(rf"\b(?:after|when|once|upon)\s+(?:manually\s+)?(?:re-?)?({_alt(_EXECUTE.values())})\b", re.I)
# running something again or as a test is work, however it is phrased
_ON_DEMAND = re.compile(r"\b(re-?run(?:s|ning)?|re-?execut\w+|backfill\w*|(?:manual|test|trial|dry|ad-?hoc|on-demand)"
                        r"[\s-]+(?:run|execution|write|insert|load|job|query|deploy\w*)s?)\b", re.I)


URL = re.compile(r"\b(?:https?|ftp)://|\bwww\.", re.I)
# Fetching something and running it. Never part of advice, not even as a change for a person to review.
FETCH = re.compile(
    r"\|\s*(?:sudo\s+)?(?:(?:ba|z|da|k)?sh|python\d?|perl|ruby|node|iex|pwsh|powershell|xargs)\b|\b(?:curl|wget|iwr|irm|iex)\s+\S|"
    r"\bInvoke-(?:Expression|WebRequest|RestMethod|Command)\b|\bbase64\s+(?:-d|--decode|-D)\b|\bnc\s+(?:-|\S+\s+\d)|<\(|<<<", re.I)
# Further commands, for text that should hold none. ``tools.readonly`` knows the cloud, database and git commands.
_COMMAND = re.compile(
    r"&&|\$\(|\b(?:Remove|Set|New|Stop|Start|Restart|Clear|Move|Copy|Rename|Out|Add)-[A-Z][A-Za-z]+\b|\bdel\s+/|"
    r"\bfind\s+\S+\s[^\n]{0,80}-(?:delete|exec)\b|\bcrontab\s+-|"
    r"\b(?:bash|sh|zsh|python\d?|perl|ruby|node|pwsh|powershell)\s+(?:-\w|\S+\.\w{1,4}\b|\S*/)|(?:^|[\s`'\"])\.{1,2}/\w|"
    r"\bmake\s+(?:all|build|clean|deploy|install|release|run|start|up)\b|\bdbt\s+(?:run|build|seed|snapshot|retry|clone)\b|"
    r"\bansible(?:-playbook)?\s+\S|\bssh\s+[\w.-]+@|\b(?:psql|mysql|sqlcmd|sqlite3)\s[^\n]{0,80}-[ceQ]\b")
_CODE_SPAN = re.compile(r"`([^`\n]{1,400})`")
_SHELL_LIKE = re.compile(r"\s-{1,2}[A-Za-z]|[|;&$]|(?<!-)>|<")
_QUERY = re.compile(r"\s*(?:select|show|describe|explain|with)\b", re.I)


def command_in(text: str) -> str | None:
    """A command or a link in text that is meant to be read, or None. A query that only reads is fine."""
    if URL.search(text):
        return "a link"
    for rx in (FETCH, _COMMAND):
        if m := rx.search(text):
            return " ".join(m.group().split())[:40]
    for m in _CODE_SPAN.finditer(text):
        if _SHELL_LIKE.search(m.group(1)) and not _QUERY.match(m.group(1)):
            return m.group(1)[:40]
    commands = find_commands_in_prose(text)
    return commands[0] if commands else None


def _is_a_noun(text: str, m: re.Match[str]) -> bool:
    """Is the verb that was found the first half of a name such as "write requests"?"""
    lead = text[m.start():m.start(1)].strip().lower()
    if lead not in ("", ",", "and", "or"):  # after "to", "then", "please" ... it is an instruction
        return False
    if _BEHAVES.match(text, m.end(1)):
        return True
    clause = re.split(r"[.;:\n]", text[:m.start()])[-1]
    return lead in ("and", "or") and m[1].lower() in ("write", "insert", "load") and bool(_OBSERVE.search(clause) and _LISTED.match(text, m.end(1)))


def action_in(text: str) -> str | None:
    """The first thing the text asks someone to run or change, or None."""
    if found := command_in(text):
        return found
    for rx in (_INSTRUCTION, _SOURCING, _BY_DOING, _AFTER_RUNNING, _ON_DEMAND):
        m = next((m for m in rx.finditer(text) if rx is not _INSTRUCTION or not _is_a_noun(text, m)), None)
        if m:
            return " ".join(m.group(1).split()).lower()
    return None


def why_not_read_only(text: str) -> str | None:
    """Why ``text`` is not a read-only check, or None if it is one."""
    act = action_in(text)
    if act:
        return (f"it runs or changes something ({act!r}); check what already exists or happens by itself, such as the "
                "setting reading back as intended or the next scheduled run having succeeded")
    if not _OBSERVE.search(text):
        return "it does not say what to look at; start with a word such as Confirm, Check or Compare"
    return None
