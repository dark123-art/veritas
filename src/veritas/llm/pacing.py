"""Request pacing for rate-limited providers (e.g. free tiers with a requests-per-minute cap).

``PacedClient`` is an ``LLMClient`` that waits before every LIVE request so no more than ``per_minute``
requests start in any 60 s window. It adds to, and does not replace, the provider's own 429 retry:
retries performed inside the provider are not counted here, so keep ``per_minute`` below the real cap.
"""
from __future__ import annotations

import os
import time
from collections import deque
from typing import Callable

from .client import LLMClient

DEFAULT_PER_MINUTE = 12  # the free-tier cap this project targets is 15/min; stay under it


class RateLimiter:
    def __init__(self, per_minute: int = DEFAULT_PER_MINUTE, *, window: float = 60.0,
                 clock: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], None] = time.sleep):
        if per_minute < 1:
            raise ValueError("per_minute must be >= 1")
        self.per_minute, self.window, self._clock, self._sleep = per_minute, window, clock, sleep
        self._starts: deque[float] = deque()
        self.waited = 0.0

    def acquire(self) -> float:
        """Block until a request may start; returns the seconds waited."""
        waited = 0.0
        while True:
            now = self._clock()
            while self._starts and now - self._starts[0] >= self.window:
                self._starts.popleft()
            if len(self._starts) < self.per_minute:
                self._starts.append(now)
                self.waited += waited
                return waited
            delay = self.window - (now - self._starts[0]) + 0.05
            self._sleep(delay)
            waited += delay


class PacedClient(LLMClient):
    def __init__(self, *args, per_minute: int | None = None, limiter: RateLimiter | None = None, **kw):
        super().__init__(*args, **kw)
        rpm = per_minute or int(os.environ.get("VERITAS_RPM", DEFAULT_PER_MINUTE))
        self.limiter = limiter or RateLimiter(rpm)

    def _dispatch(self, s, system, messages, tools, max_tokens, prompt_hash, cache_key, json_mode=False):
        if self.mode == "live":  # replay and record-hits never touch the network
            self.limiter.acquire()
        return super()._dispatch(s, system, messages, tools, max_tokens, prompt_hash, cache_key, json_mode=json_mode)
