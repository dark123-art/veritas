"""Investigation budget: tool calls, LLM steps, wall-clock, BigQuery bytes and tokens (design 1.1)."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Budget:
    max_tool_calls: int = 18  # up to 11 of them are the automatic checks before the first step
    max_steps: int = 8  # step-selector iterations
    max_seconds: float = 300.0
    max_bq_bytes: int = 10 * 1024**3
    max_tokens: int = 400_000
    clock: Callable[[], float] = time.monotonic
    tool_calls: int = 0
    steps: int = 0
    bq_bytes: int = 0
    tokens: int = 0
    _t0: float = field(default=0.0, init=False)

    def __post_init__(self) -> None:
        self._t0 = self.clock()

    def scaled(self, factor: float) -> "Budget":
        """A reduced copy (used when triage is 'uncertain'); spent amounts carry over."""
        b = Budget(max(1, int(self.max_tool_calls * factor)), max(1, int(self.max_steps * factor)),
                   self.max_seconds, self.max_bq_bytes, self.max_tokens, self.clock)
        b.tool_calls, b.steps, b.bq_bytes, b.tokens, b._t0 = self.tool_calls, self.steps, self.bq_bytes, self.tokens, self._t0
        return b

    @property
    def elapsed(self) -> float:
        return self.clock() - self._t0

    def charge_tokens(self, n: int) -> None:
        self.tokens += n

    def charge_tool(self, bq_bytes: int = 0) -> None:
        self.tool_calls += 1
        self.bq_bytes += bq_bytes

    def tools_left(self) -> int:
        return max(0, self.max_tool_calls - self.tool_calls)

    def exhausted_reason(self) -> str | None:
        """Why the loop must stop now, or None. Tool-call exhaustion is separate (tools_left)."""
        if self.steps >= self.max_steps:
            return "step budget exhausted"
        if self.elapsed >= self.max_seconds:
            return "time budget exhausted"
        if self.tokens >= self.max_tokens:
            return "token budget exhausted"
        if self.bq_bytes >= self.max_bq_bytes:
            return "bigquery bytes budget exhausted"
        return None

    def remaining(self) -> dict:
        return {"tool_calls": self.tools_left(), "steps": max(0, self.max_steps - self.steps),
                "seconds": round(max(0.0, self.max_seconds - self.elapsed), 1),
                "bq_bytes": max(0, self.max_bq_bytes - self.bq_bytes),
                "tokens": max(0, self.max_tokens - self.tokens)}
