"""When did a measured value stop looking like its own past? Pure arithmetic on (time, value) points.

A value is compared only with earlier values of the same measurement, with the median and the median deviation, so a few
odd days do not move the baseline. Nothing here knows what is being measured.
"""
from __future__ import annotations

import statistics
from dataclasses import dataclass, field
from datetime import datetime

MIN_BASE = 4  # earlier points needed before anything can be called unusual
SPREADS = 5.0  # median deviations that still count as normal variation
FLOOR = 0.15  # ... and never less than this share of the usual value
MIN_TREND = 5  # points a gradual change must span
RISING = 0.9  # share of pairs that must go the same way
JUMP = 0.5  # a rise with more than this share of it in one step is a jump, not gradual
ALIKE = 0.35  # an earlier deviation is "the same" if it differs from the newest by less than this share of it

NORMAL, STEP, GRADUAL, REPEATS, TOO_FEW = "normal", "step", "gradual", "repeats_previous", "too_few_points"
Point = tuple[datetime, float]


@dataclass(frozen=True)
class Shape:
    pattern: str
    newest: float | None = None
    newest_at: datetime | None = None
    usual: float | None = None
    direction: str | None = None  # up | down
    first_at: datetime | None = None  # the first point of the present deviation
    last_usual_at: datetime | None = None  # the point before it
    seen_before: list[datetime] = field(default_factory=list)  # earlier deviations of the same kind that went away

    @property
    def unusual(self) -> bool:
        return self.pattern in (STEP, GRADUAL, REPEATS)


def _band(base: list[float]) -> tuple[float, float]:
    mid = statistics.median(base)
    spread = statistics.median(abs(v - mid) for v in base) * 1.4826
    return mid, max(SPREADS * spread, FLOOR * abs(mid))


def _off(v: float, base: list[float]) -> int:
    """-1 below the usual range, 1 above it, 0 inside."""
    mid, width = _band(base)
    return 0 if abs(v - mid) <= width else (1 if v > mid else -1)


def _trend(vals: list[float]) -> int | None:
    """Index where a gradual rise or fall that is still going on began, or None."""
    n = len(vals)
    for start in range(MIN_BASE, n - MIN_TREND + 1):  # the longest one first
        part = vals[start:]
        pairs = [(a, b) for i, a in enumerate(part) for b in part[i + 1:]]
        up = sum(b > a for a, b in pairs) / len(pairs)
        down = sum(b < a for a, b in pairs) / len(pairs)
        sign = 1 if up >= RISING else -1 if down >= RISING else 0
        total = abs(part[-1] - part[0])
        if sign and _off(part[-1], vals[:start]) == sign and total and \
                max(abs(b - a) for a, b in zip(part, part[1:])) <= JUMP * total:
            return start
    return None


def shape_of(points: list[Point]) -> Shape:
    pts = sorted(points, key=lambda p: p[0])
    vals = [v for _, v in pts]
    n = len(vals)
    if n == 0:
        return Shape(TOO_FEW)
    newest, at = vals[-1], pts[-1][0]
    if n <= MIN_BASE:
        return Shape(TOO_FEW, newest, at)
    usual = statistics.median(vals[:-1])
    earlier = vals[:-1]
    # a count that has never been the same twice, and now is exactly the one before
    if newest > 0 and newest == earlier[-1] and len(set(earlier)) == len(earlier):
        return Shape(REPEATS, newest, at, usual, None, at, pts[-2][0])
    if (t := _trend(vals)) is not None and _off(vals[t], vals[:t]) == 0:  # it began inside the usual range: no jump
        base = statistics.median(vals[:t])
        return Shape(GRADUAL, newest, at, base, "up" if newest > base else "down", pts[t][0], pts[t - 1][0])
    side = _off(newest, vals[:-1])
    if side == 0 and newest == 0 and min(earlier) > 0:  # nothing at all, where there always was something
        side = -1
    if side == 0:
        return Shape(NORMAL, newest, at, usual)
    k = n - 1
    while k > MIN_BASE and _off(vals[k - 1], vals[:k - 1]) == side:
        k -= 1
    base = vals[:k]
    usual = statistics.median(base)
    before = [pts[i][0] for i in range(k) if _off(vals[i], base) == side
              and abs(vals[i] - newest) <= ALIKE * abs(newest - usual)]
    return Shape(STEP, newest, at, usual, "up" if side > 0 else "down", pts[k][0], pts[k - 1][0], before)
