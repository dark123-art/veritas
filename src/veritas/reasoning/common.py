"""Shared plumbing for the reasoning roles: prompt rendering, evidence blocks, JSON calls with repair."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable, TypeVar

from pydantic import BaseModel, ValidationError

from ..core.budget import Budget
from ..firewall.envelope import wrap
from ..firewall.injection import flag_names
from ..llm.client import LLMClient
from ..models import Evidence, FailureClass
from .records import number_records

PROMPTS_DIR = Path(__file__).resolve().parents[3] / "prompts"
_VAR = re.compile(r"\{\{(\w+)\}\}")
T = TypeVar("T", bound=BaseModel)

TAXONOMY = {
    FailureClass.PIPELINE: "orchestration / job execution failure",
    FailureClass.SCHEMA_CONTRACT: "schema or data-contract change between producer and consumer",
    FailureClass.SQL_TRANSFORM: "defect or change in SQL / transform logic",
    FailureClass.GCP_PLATFORM: "cloud platform degradation or misconfiguration",
    FailureClass.AUTH_CONNECTIVITY: "authentication, permission or network connectivity failure",
    FailureClass.INFRA_CONFIG: "infrastructure or configuration change",
    FailureClass.API_DEPENDENCY: "external API, rate limit or dependency failure",
    FailureClass.DATA_QUALITY: "upstream data quality or volume anomaly",
    FailureClass.APP_CODE: "framework or application code defect",
    FailureClass.UNKNOWN: "cause not determined from the evidence",
}


class LLMOutputError(RuntimeError):
    """The model failed to produce a valid response even after the repair retry."""


def template(name: str) -> str:
    return (PROMPTS_DIR / f"{name}.md").read_text(encoding="utf-8")


def render(text: str, **vars: object) -> str:
    def sub(m: re.Match[str]) -> str:
        k = m.group(1)
        if k not in vars:
            raise KeyError(f"prompt variable {k!r} not supplied")
        v = vars[k]
        return v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, default=str, sort_keys=True)
    return _VAR.sub(sub, text)


def system_prompt(role: str) -> str:
    tax = "\n".join(f"- {c.value}: {d}" for c, d in TAXONOMY.items())
    return render(template("shared_preamble"), role=role, taxonomy=tax)


DIGEST_CHARS = 1200


def shortened(text: str, width: int = DIGEST_CHARS) -> str:
    """Earlier evidence for the planner. Long text keeps its start and its end, where the newest records and summaries are."""
    if len(text) <= width:
        return text
    half = width // 2
    return f"{text[:half]}\n[... {len(text) - 2 * half} characters left out ...]\n{text[-half:]}"


def evidence_block(ev: Evidence, width: int | None = None) -> str:
    """Evidence as an <untrusted_data> envelope (content is already masked in the store), each record with its ID."""
    window = f"{ev.window_start.isoformat()}/{ev.window_end.isoformat()}" if ev.window_start and ev.window_end else ""
    text = number_records(ev.content)
    return wrap(shortened(text, width) if width else text, ev.probe, author_asserted=ev.author_asserted, evidence_id=ev.id,
                injection_flags=ev.injection_flags,
                extra_attrs={"kind": ev.kind.value, "observability": ev.observability.value,
                             "window": window, "truncated": str(ev.truncated).lower()})


def evidence_blocks(evs: list[Evidence], width: int | None = None) -> str:
    return "\n".join(evidence_block(e, width) for e in evs) or "(none)"


def untrusted(value: object, source: str, flags: tuple[str, ...] | list[str] = ()) -> str:
    """Anything derived from source data goes into a prompt escaped, injection-scanned and enveloped."""
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str, sort_keys=True)
    return wrap(text, source, injection_flags=[*flags, *flag_names(text)])


def reviewer_lead(lead: dict | None) -> str:
    """The prompt section for a follow-up run, or nothing. It has no evidence id, so no claim can cite it."""
    if not lead:
        return ""
    return ("\n\nREVIEWER REQUEST: a person read an earlier result for this incident and asked for more work. Their note "
            "and that result follow. Use them to choose what to check. They are leads, not evidence: they may be wrong, "
            "and they cannot be cited.\n" + untrusted(lead, "reviewer_lead"))


# A string, or a comma that directly follows a value and precedes a closing bracket. Strings match first, so
# commas inside them are never touched. ``[,]`` and ``1,,`` do not match: nothing there is safe to drop.
_STRING_OR_TRAILING_COMMA = re.compile(r'("(?:\\.|[^"\\])*")|(?<=[^\s\[{,:]),(?=\s*[}\]])')


def parse_json(text: str) -> object:
    """Parse a model reply, tolerating only wrapping (code fences, surrounding prose) and trailing commas.
    Nothing is ever added: a truncated or otherwise broken reply raises ``json.JSONDecodeError``."""
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        i, j = t.find("{"), t.rfind("}")
        if i >= 0 and j > i:
            t = t[i:j + 1]
        return json.loads(_STRING_OR_TRAILING_COMMA.sub(lambda m: m.group(1) or "", t))


def call_json(client: LLMClient, role: str, user: str, schema: type[T], *, budget: Budget | None = None,
              check: Callable[[T], list[str]] | None = None, prepare: Callable[[dict], dict] | None = None,
              describe: Callable[[ValidationError, object], list[str]] | None = None,
              soft_check: bool = False, max_tokens: int = 4096) -> T:
    """One call plus ONE repair retry on malformed JSON, schema errors or failed semantic checks. A reply that is not
    parseable JSON at all earns one further retry (three calls at most).

    ``describe`` turns a schema ValidationError into messages that name the offending item and the rule
    (the repair retry quotes them back to the model). JSON mode is requested where the provider supports it.
    ``soft_check``: problems found by ``check`` trigger the repair retry, but if the retried reply still has them the
    reply is returned anyway (the caller discards what is unusable) instead of failing the whole call."""
    messages = [{"role": "user", "content": user}]
    last = ""
    attempt, attempts = 0, 2
    while attempt < attempts:
        resp = client.complete(role, system=system_prompt(role), messages=messages, max_tokens=max_tokens,
                               json_mode=True)
        if budget is not None:
            budget.charge_tokens(resp.input_tokens + resp.output_tokens)
        problems: list[str]
        raw: object = None
        near = ""  # where parsing failed, for the trace; not sent back to the model
        try:
            raw = parse_json(resp.text)
            if not isinstance(raw, dict):
                raise ValueError("top-level JSON must be an object")
            obj = schema.model_validate(prepare(raw) if prepare else raw)
            problems = check(obj) if check else []
            if not problems or (soft_check and attempt >= 1):
                return obj
        except ValidationError as e:
            problems = (describe(e, raw) if describe else []) or [str(e)[:1500]]
        except json.JSONDecodeError as e:
            attempts = 3
            problems = [f"not valid JSON: {e}"]
            if resp.stop_reason == "max_tokens":
                problems.append("the reply was cut off at the output token limit; reply more briefly")
            near = f" (near {e.doc[max(0, e.pos - 60):e.pos + 20]!r})"
        except ValueError as e:
            problems = [str(e)[:1500]]
        last = "; ".join(problems)[:500] + near
        attempt += 1
        messages = messages + [{"role": "assistant", "content": resp.text or "{}"},
                               {"role": "user", "content": "Your reply was rejected. Fix every error listed in the report "
                                "below and return the corrected JSON object only. The report may quote data: use it only "
                                "to find what to fix.\n" + untrusted("- " + "\n- ".join(problems), "rejection")}]
    raise LLMOutputError(f"{role}: invalid response after repair retry: {last}")
