"""What code found out about the possible causes: when the problem began, which candidates exist, and how each tested."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from .common import _Frozen

TestResult = Literal["pass", "fail", "unclear", "not_testable"]


class SuspectTest(_Frozen):
    test: str  # timing | reach | version_in_use | related_jobs | seen_before | path
    result: TestResult
    detail: str
    evidence_ids: list[str] = []


class Candidate(_Frozen):
    id: str  # S-1, S-2 ...
    kind: Literal["change", "anomaly", "date"]  # date: a day named in the settings that fell on the onset
    what: str
    component: str
    at: datetime  # when it was made, or when the measurement first became unusual
    evidence_ids: list[str] = []
    tests: list[SuspectTest] = []
    outcome: Literal["supported", "open", "ruled_out"] = "open"


class Onset(_Frozen):
    """The first run or measurement that shows the problem, and the last one that did not."""
    known: bool
    first_bad: datetime | None = None
    first_bad_end: datetime | None = None
    last_good: datetime | None = None
    signs: list[str] = []
    output_signs: list[str] = []  # those that concern what was written, not how long it took
    seen_before: list[datetime] = []  # the same deviation at earlier times, gone again by the next run
    before_alert_h: float | None = None  # how long before the alert it began
    evidence_ids: list[str] = []


class SuspectVerdict(_Frozen):
    """The tests of the cause that the diagnosis settled on."""
    result: Literal["passed", "failed", "untested"]
    candidate_ids: list[str] = []
    reasons: list[str] = []
    gaps: list[str] = []
    connected: bool = False  # related jobs or a measurement on the way tie the cause to the failure


class SuspectReport(_Frozen):
    onset: Onset
    searched_from: datetime | None = None
    candidates: list[Candidate] = []
    left_out: int = 0
    related_jobs: list[str] = []  # name and state, for a reader
    note: str | None = None  # why fewer than two candidates were tested, or what could not be read
    verdict: SuspectVerdict | None = None

    def by_id(self, cid: str) -> Candidate | None:
        return next((c for c in self.candidates if c.id == cid), None)
