"""Code compares the times of the cited records: a cause after its effect is rejected, "during the run" is checked."""
import json

import pytest

from conftest import make_draft
from veritas.core.evidence_store import EvidenceStore
from veritas.models import Claim, ClaimStatus, EvidenceKind
from veritas.tools.adapters._base import canonical
from veritas.validator import OUTSIDE_RUN, record_span, validate_claims

RUN = {"pipeline": "job_a", "start_ts": "2026-01-02T06:00:00Z", "duration_s": 1800, "status": "FAILED"}  # to 06:30
OLD = {**RUN, "start_ts": "2026-01-01T06:00:00Z", "status": "success"}


def ev(rec, **kw):
    return make_draft(canonical(rec) if isinstance(rec, dict) else rec, **kw)


@pytest.fixture
def grade():
    s = EvidenceStore()
    ids = {}

    def add(name, rec, **kw):
        ids[name] = (s.append(ev(rec, **kw)).id, canonical(rec) if isinstance(rec, dict) else rec)
    add("runs", canonical(OLD) + "\n" + canonical(RUN), kind=EvidenceKind.JOB_STATE)
    ids["run"] = (ids["runs"][0], canonical(RUN))
    ids["old"] = (ids["runs"][0], canonical(OLD))
    for name, t in (("before", "05:40"), ("inside", "06:10"), ("after", "06:50")):
        add(name, {"message": f"disk error {name}", "ts": f"2026-01-02T{t}:00Z"})
    add("effect", {"example": "write failed", "first_seen": "2026-01-02T06:05:00Z", "last_seen": "2026-01-02T06:29:00Z"})
    add("snapshot", {"name": "db", "previous_ts": "2026-01-01T00:00:00Z", "ts": "2026-01-02T12:00:00Z", "diff": []})

    def go(cause, effect, text="the disk error made the job fail", link="one led to the other"):
        def refs(names):
            return [{"evidence_id": ids[n][0], "quote": ids[n][1]} for n in names.split()]
        claims = [Claim(id="C-001", type="observation", text=text, refs=refs(cause)),
                  Claim(id="C-002", type="observation", text="the job failed", refs=refs(effect)),
                  Claim(id="C-003", type="causal_link", text=link, refs=refs(cause),
                        depends_on=["C-001", "C-002"])]
        return validate_claims(claims, s, "run-1")
    return go


@pytest.mark.parametrize("cause,effect,ok", [
    ("before", "run", True),
    ("inside", "run", True),  # a run has its result at its end, so a cause inside it is not late
    ("after", "run", False),
    ("inside", "effect", False),  # 06:10, but the writes failed from 06:05
    ("before", "effect", True),
    ("before", "old run", True),  # an older run cited for comparison is not an effect that came first
])
def test_a_cause_after_its_effect_is_rejected(grade, cause, effect, ok):
    r = grade(cause, effect).results["C-003"]
    assert (r.status is not ClaimStatus.INVALID) is ok and bool(r.errors) is not ok
    assert ok or "is after effect time" in r.errors[0]


def test_a_later_snapshot_of_an_earlier_change_is_not_called_late(grade):
    assert grade("snapshot", "effect").results["C-003"].errors == []  # it changed some time after the snapshot before


def test_a_time_that_is_not_certain_is_unverified_and_not_wrong():
    s = EvidenceStore()
    same = "\n".join(canonical({"ts": f"2026-01-02T0{h}:00:00Z", "message": "disk error"}) for h in (7, 8))
    a, b = s.append(ev(same)).id, s.append(ev({"ts": "2026-01-02T06:00:00Z", "message": "the job failed"})).id
    claims = [Claim(id="C-001", type="observation", text="a", refs=[{"evidence_id": a, "quote": '"message": "disk error"'}]),
              Claim(id="C-002", type="observation", text="b", refs=[{"evidence_id": b, "quote": "the job failed"}]),
              Claim(id="C-003", type="causal_link", text="c", refs=[{"evidence_id": b, "quote": "the job failed"}],
                    depends_on=["C-001", "C-002"])]
    r = validate_claims(claims, s, "run-1").results["C-003"]  # the quote fits two records
    assert r.errors == [] and r.temporal_verified is False


@pytest.mark.parametrize("text,flagged", [
    ("the disk error occurred during the run", True), ("a disk error happened while job_a was running", True),
    ("a disk error came up during the execution of job_a", True), ("a disk error occurred before the run", False)])
def test_during_the_run_is_compared_with_the_times_of_the_run(grade, text, flagged):
    for cause, out in (("before", flagged), ("after", flagged), ("inside", False)):
        r = grade(cause, "run", text).results["C-001"]
        notes = [w for w in r.weak_reasons if w.startswith(OUTSIDE_RUN)]
        assert bool(notes) is out and r.status is (ClaimStatus.WEAK if out else ClaimStatus.VALID)
    if flagged:
        note = next(w for w in grade("before", "run", text).results["C-001"].weak_reasons)
        assert "05:40:00" in note and "06:00:00" in note and "06:30:00" in note


def test_a_run_without_a_known_length_flags_nothing():
    assert not record_span(json.dumps({**RUN, "duration_s": None})).is_run


CHANGED = "the setting was changed"


@pytest.mark.parametrize("text", [
    "the changed setting caused writes to fail during the run of job_a",
    "the changed setting led to write errors while job_a was running",
    "writes failed during the execution of job_a because the setting was changed",
    "writes failed while job_a was running, due to the changed setting",
    "After the setting was changed, writes failed during the run",
    "the changed setting prevented any write during the run"])
def test_an_older_cause_of_something_that_fails_during_the_run_is_not_flagged(grade, text):
    """The words "during the run" are about the failure. The change came first, as a cause does."""
    r = grade("before", "effect", CHANGED, text)
    assert not [w for x in r.results.values() for w in x.weak_reasons if w.startswith(OUTSIDE_RUN)]


@pytest.mark.parametrize("text", [
    "a disk error during the run of job_a caused the writes to fail",
    "the writes failed because of a disk error that came up while job_a was running",
    "After a disk error during the run, the writes failed"])
def test_a_cause_that_is_said_to_be_inside_the_run_is_still_checked(grade, text):
    for cause, out in (("before", True), ("inside", False)):
        r = grade(cause, "run", "a disk error came up", text).results["C-003"]
        assert any(w.startswith(OUTSIDE_RUN) for w in r.weak_reasons) is out


def test_an_effect_that_is_dated_outside_the_run_it_is_placed_in_is_flagged(grade):
    r = grade("before", "after run", CHANGED, "the changed setting caused a disk error during the run").results["C-003"]
    assert any(w.startswith(OUTSIDE_RUN) for w in r.weak_reasons)
