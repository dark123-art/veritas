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
         r"results?|metrics?|events?|counts?|windows?|states?|entr(?:y|ies)|messages?|numbers?)\b)")
_VERBS = _alt([*_EXECUTE, *_CHANGE])
_INSTRUCTION = re.compile(
    r"(?:^|[.;:,\n(]\s*(?:\d+[.)]\s*)?|\b(?:and|then|or|to|by|please|must|should|manually|you|can|also|first|next,)\s+)"
    rf"(?:re-?)?({_VERBS})\b" + _NOUN, re.I)
_SOURCING = re.compile(r"(?:^|[.;:,(]\s*|\b(?:then|please|to)\s+)(source)\s+(?:the|a|an|your|this)\b", re.I)  # not "source rows"
_BY_DOING = re.compile(rf"\b(?:by|via|through|while|and|then)\s+(?:manually\s+)?(?:re-?)?"
                       rf"({_alt([*_EXECUTE.values(), *_CHANGE.values()])})\b", re.I)
_AFTER_RUNNING = re.compile(rf"\b(?:after|when|once|upon)\s+(?:manually\s+)?(?:re-?)?({_alt(_EXECUTE.values())})\b", re.I)
# running something again or as a test is work, however it is phrased
_ON_DEMAND = re.compile(r"\b(re-?run(?:s|ning)?|re-?execut\w+|backfill\w*|(?:manual|test|trial|dry|ad-?hoc|on-demand)"
                        r"[\s-]+(?:run|execution|write|insert|load|job|query|deploy\w*)s?)\b", re.I)


def action_in(text: str) -> str | None:
    """The first thing the text asks someone to run or change, or None."""
    commands = find_commands_in_prose(text)
    if commands:
        return commands[0]
    for rx in (_INSTRUCTION, _SOURCING, _BY_DOING, _AFTER_RUNNING, _ON_DEMAND):
        m = rx.search(text)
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
