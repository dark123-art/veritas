"""Tests of a suspected cause: onset, related jobs, versions, recurrence. The incidents here are invented for the tests."""
import json
import re
from datetime import datetime, timedelta, timezone

import pytest

from veritas.core.evidence_store import EvidenceStore
from veritas.models import Claim
from veritas.probes import REGISTRY, run_probe
from veritas.reasoning.benign import why_not_benign
from veritas.reasoning.shape import GRADUAL, NORMAL, REPEATS, STEP, TOO_FEW, shape_of
from veritas.reasoning.suspects import examine, for_prompt, judge
from veritas.tools.adapters import build_file_tools

DAY0 = datetime(2026, 1, 1, 6, tzinfo=timezone.utc)
DAYS = 14
NOISE = [0, 3, -2, 4, -4, 1, -1, 2, -3, 3, 0, -2, 1, 2]


def at(day, hour=0.0):
    return DAY0 + timedelta(days=day, hours=hour)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def pts(values):
    return [(at(i), v) for i, v in enumerate(values)]


# ----------------------------------------------------------------------------- arithmetic
def test_a_jump_is_dated_to_its_first_day_not_to_the_newest():
    s = shape_of(pts([100, 101, 99, 100, 102, 98, 100, 60, 61, 59]))
    assert (s.pattern, s.direction, s.first_at, s.last_usual_at) == (STEP, "down", at(7), at(6)) and s.usual == 100


def test_normal_variation_is_not_a_problem():
    assert shape_of(pts([100, 101, 99, 100, 112, 98, 100, 91, 104])).pattern == NORMAL
    assert shape_of(pts([5] * 9)).pattern == NORMAL and shape_of(pts([0] * 9)).pattern == NORMAL


def test_a_slow_rise_is_dated_to_where_it_began():
    s = shape_of(pts([100, 101, 99, 100, 102, 99, 110, 121, 133, 146, 160, 176]))
    assert s.pattern == GRADUAL and s.direction == "up" and at(4) <= s.first_at <= at(6)


def test_a_fall_on_the_last_day_is_a_jump_even_after_a_small_slide():
    assert shape_of(pts([100, 102, 99, 101, 103, 102, 101, 100, 99, 0])).first_at == at(9)


def test_the_same_value_again_stands_out_only_if_it_never_happened_before():
    assert shape_of(pts([100, 103, 105, 108, 111, 114, 114])).pattern == REPEATS
    assert shape_of(pts([100, 100, 105, 108, 111, 114, 114])).pattern != REPEATS


def test_earlier_deviations_of_the_same_size_are_listed():
    s = shape_of(pts([100, 99, 20, 101, 100, 98, 102, 100, 21, 99, 101, 100, 19]))
    assert s.pattern == STEP and s.first_at == at(12) and s.seen_before == [at(2), at(8)]


def test_too_few_points_say_nothing():
    assert shape_of(pts([1, 2, 300])).pattern == TOO_FEW and shape_of([]).pattern == TOO_FEW


# ----------------------------------------------------------------------------- incidents
class Incident:
    """job_main reads tab_in and runs on pool_a; job_twin reads tab_in too, on pool_b; job_pool shares only pool_a."""

    def __init__(self, tmp_path):
        self.dir = tmp_path / "incident"
        self.dir.mkdir()
        self.rows = {j: [1000 + n for n in NOISE] for j in ("job_main", "job_twin", "job_pool")}
        self.extra = {j: [{} for _ in NOISE] for j in self.rows}
        self.config, self.git, self.audit, self.metrics = [], [], [], []
        self.edges = [("tab_in", "job_main"), ("pool_a", "job_main"), ("job_main", "tab_out"), ("tab_in", "job_twin"),
                      ("pool_b", "job_twin"), ("pool_a", "job_pool"), ("job_twin", "tab_twin")]
        self.start = {"job_main": 0.0, "job_twin": 0.2, "job_pool": 0.1}
        self.seconds = {j: [600] * DAYS for j in self.rows}
        for n in ("job_main", "job_twin", "job_pool"):
            self.setting(n, -20, image="app:1", limit=10)

    def setting(self, name, day, hour=0.0, **data):
        self.config.append({"ts": iso(at(day, hour)), "name": name, "kind": "config", "data": data})

    def commit(self, day, sha, path, hour=0.0):
        self.git.append({"ts": iso(at(day, hour)), "sha": sha, "message": "x", "files": [{"path": path}]})

    def report(self):
        runs = [{"run_id": f"{j}-{d}", "pipeline": j, "start_ts": iso(at(d, self.start[j])), "duration_s": self.seconds[j][d],
                 "status": "success", "rows": v, **self.extra[j][d]} for j, vs in self.rows.items() for d, v in enumerate(vs)]
        for name, rows in (("runs", runs), ("config_snapshots", self.config), ("git_history", self.git), ("audit", self.audit),
                           ("metrics", self.metrics), ("logs", [])):
            (self.dir / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
        (self.dir / "lineage.json").write_text(json.dumps({"edges": [{"src": a, "dst": b} for a, b in self.edges]}), encoding="utf-8")
        self.alert_at = at(DAYS - 1, 1)
        self.store, tools = EvidenceStore(), build_file_tools(self.dir)
        for name, days in (("run_history", 1), ("lineage", 1), ("change_timeline", 30), ("related_components", 1)):
            p = REGISTRY[name]
            run_probe(p, p.Params(run_id="r", entity="job_main", window_start=self.alert_at - timedelta(days=days),
                                  window_end=self.alert_at), tools, self.store)
        return examine("job_main", self.alert_at, self.store.list("r"))

    def judge(self, report, needle, linked=False):
        """A diagnosis that cites the record holding ``needle`` as the cause and the newest run as the effect."""
        evs = {e.id: e for e in self.store.list("r")}

        def cite(text):
            return next({"evidence_id": e.id, "quote": l[:400]} for e in evs.values() if not e.probe.startswith("related")
                        for l in e.content.split("\n") if text in l)
        claims = [Claim(id="C-001", type="observation", text="a", refs=[cite(needle)]),
                  Claim(id="C-002", type="observation", text="b", refs=[cite(f'"job_main-{DAYS - 1}"')]),
                  Claim(id="C-003", type="causal_link", text="c", refs=[cite(needle)], depends_on=["C-001", "C-002"]),
                  Claim(id="C-004", type="root_cause", text="d", refs=[cite(needle)], depends_on=["C-003"])]
        return judge(report, "C-004", claims, evs, "job_main", linked)


@pytest.fixture
def inc(tmp_path):
    return Incident(tmp_path)


def of(report, text):
    c = next(c for c in report.candidates if text in c.what)
    return c, {t.test: t.result for t in c.tests}


def drop(inc, *jobs, day=DAYS - 1):
    for j in jobs:
        for d in range(day, DAYS):
            inc.rows[j][d] = 400 + d


def test_a_change_after_the_real_onset_is_ruled_out_although_it_came_before_the_alert(inc):
    drop(inc, "job_main", day=10)
    inc.setting("job_main", 9, 12, image="app:1", limit=5)
    inc.setting("job_main", 12, 12, image="app:2", limit=5)
    r = inc.report()
    assert r.onset.first_bad == at(10) and r.onset.before_alert_h == 73
    late, tests = of(r, "app:2")
    assert tests["timing"] == "fail" and late.outcome == "ruled_out"
    assert of(r, "limit 10 -> 5")[0].outcome == "supported"
    v = inc.judge(r, '"after": "app:2"', linked=True)
    assert v.result == "failed" and "after the problem had begun" in v.gaps[0]


def test_a_change_that_healthy_jobs_share_and_sick_jobs_lack_is_ruled_out(inc):
    drop(inc, "job_main", "job_twin")
    inc.setting("pool_a", -20, workers=8)
    inc.setting("pool_a", 12, 12, workers=4)
    inc.setting("tab_in", -20, keep_days=30)
    inc.setting("tab_in", 12, 6, keep_days=7)
    inc.metrics = [{"ts": iso(at(d, -1)), "metric": "days_held", "entity": "tab_in", "value": 30 if d < 13 else 7} for d in range(DAYS)]
    r = inc.report()
    assert set(r.related_jobs) == {"job_pool: healthy", "job_twin: affected"}
    pool, tests = of(r, "workers 8 -> 4")
    assert (tests["timing"], tests["related_jobs"], pool.outcome) == ("pass", "fail", "ruled_out")
    table, tests = of(r, "keep_days 30 -> 7")
    assert (tests["related_jobs"], tests["path"], table.outcome) == ("pass", "pass", "supported")
    assert inc.judge(r, "keep_days").result == "passed" and inc.judge(r, "keep_days").connected
    assert inc.judge(r, '"name": "pool_a"').result == "failed"


def test_a_commit_that_the_failing_run_did_not_use_is_ruled_out(inc):
    drop(inc, "job_main")
    inc.commit(-5, "aaaaaaa1111", "sql/job_main.sql")
    inc.commit(12, "bbbbbbb2222", "sql/job_main.sql", 12)
    for e in inc.extra["job_main"]:
        e["revision"] = "aaaaaaa1111"
    c, tests = of(inc.report(), "commit bbbbbbb2222")
    assert tests["version_in_use"] == "fail" and c.outcome == "ruled_out"


def test_the_same_commit_counts_once_the_failing_run_used_it(inc):
    drop(inc, "job_main")
    inc.commit(-5, "aaaaaaa1111", "sql/job_main.sql")
    inc.commit(12, "bbbbbbb2222", "sql/job_main.sql", 12)
    for d, e in enumerate(inc.extra["job_main"]):
        e["revision"] = "aaaaaaa1111" if d < 13 else "bbbbbbb2222"
    c, tests = of(inc.report(), "commit bbbbbbb2222")
    assert tests["version_in_use"] == "pass" and c.outcome == "supported"


def test_shared_code_is_judged_by_the_jobs_that_got_the_new_version(inc):
    """A library commit reaches the jobs through a new image; the one job without that image fails as well."""
    drop(inc, "job_main", "job_twin")
    inc.commit(12, "ccccccc3333", "lib/reader.py", 8)
    for j in ("job_main", "job_pool"):
        inc.setting(j, 12, 12, image="app:2", limit=10)
    r = inc.report()
    for what in ("commit ccccccc3333", "config of job_main: image"):
        c, tests = of(r, what)
        assert tests["related_jobs"] == "fail" and c.outcome == "ruled_out", what


def test_a_deviation_that_came_and_went_before_the_change_does_not_need_it(inc):
    for d in (3, 8, 13):
        inc.rows["job_main"][d] = 300 + d
    inc.commit(12, "ddddddd4444", "sql/job_main.sql", 12)
    r = inc.report()
    c, tests = of(r, "commit ddddddd4444")
    assert tests["seen_before"] == "fail" and c.outcome == "ruled_out" and r.onset.seen_before == [at(3), at(8)]


def test_a_job_that_no_longer_waits_for_its_input_is_found_behind_the_drift(inc):
    inc.edges.append(("job_feed", "tab_in"))
    inc.rows["job_feed"] = [500 + n for n in NOISE]
    inc.extra["job_feed"], inc.start["job_feed"] = [{} for _ in NOISE], -1.0
    inc.seconds["job_feed"] = [1800, 1810, 1790, 1805, 1800, 1795, 1900, 2100, 2350, 2600, 2900, 3150, 3400, 3700]
    inc.rows["job_main"] = [1000 + 7 * d for d in range(DAYS - 1)] + [1000 + 7 * (DAYS - 2)]
    r = inc.report()
    c, tests = of(r, "job_main started before the latest run of job_feed had finished")
    assert c.component == "job_feed" and c.outcome == "supported" and c.at < at(8)
    assert "exactly the value of the run before" in r.onset.signs[0]


def test_an_unconnected_or_document_change_is_never_supported(inc):
    drop(inc, "job_main")
    inc.commit(12, "eeeeeee5555", "docs/guide.md", 12)
    inc.audit.append({"ts": iso(at(12, 12)), "method": "SetIamPolicy", "resource": "datasets/elsewhere", "delta": [{"action": "REMOVE"}]})
    r = inc.report()
    assert of(r, "docs/guide.md")[0].outcome == "ruled_out" and of(r, "elsewhere")[0].outcome == "open"
    v = inc.judge(r, "datasets/elsewhere")
    assert v.result == "untested" and "could not be tested" in v.gaps[0]


def test_healthy_runs_after_a_change_leave_it_open(inc):
    drop(inc, "job_main")
    inc.commit(6, "fffffff6666", "sql/job_main.sql")
    c, tests = of(inc.report(), "commit fffffff6666")
    assert tests["timing"] == "unclear" and c.outcome == "open"


def test_it_is_recorded_why_there_is_no_second_candidate(inc):
    drop(inc, "job_main")
    r = inc.report()
    assert r.candidates == [] and "no second candidate" in r.note
    inc.setting("job_main", 12, 12, image="app:2", limit=10)
    for f in inc.dir.iterdir():
        f.unlink()
    r = inc.report()
    assert len(r.candidates) == 1 and "Only one recorded change" in r.note


def test_a_closed_source_is_named_not_taken_for_silence(inc):
    drop(inc, "job_main")
    inc.report()
    (inc.dir / "audit.jsonl").unlink()
    store, tools = EvidenceStore(), build_file_tools(inc.dir)
    p = REGISTRY["change_timeline"]
    run_probe(p, p.Params(run_id="r", entity="job_main", window_start=at(-20), window_end=inc.alert_at), tools, store)
    assert "could not be read: audit" in examine("job_main", inc.alert_at, store.list("r")).note


def test_without_any_evidence_nothing_is_claimed():
    r = examine("job_main", at(1), [])
    assert not r.onset.known and r.candidates == [] and "could not be measured" in r.note
    json.dumps(for_prompt(r))


def test_wrong_output_is_not_benign_unless_it_comes_and_goes(inc):
    drop(inc, "job_main")
    r = inc.report()
    evs = inc.store.list("r")
    run = next(e for e in evs if e.tool == "runs.history")
    refs = [type("R", (), {"stance": "supports", "evidence_id": run.id})()]
    assert why_not_benign("job_main", refs, evs) is None
    assert "not as usual" in why_not_benign("job_main", refs, evs, r)
    again = r.model_copy(update={"onset": r.onset.model_copy(update={"seen_before": [at(1), at(5)]})})
    assert why_not_benign("job_main", refs, evs, again) is None


def test_a_failing_table_is_compared_through_the_job_that_writes_it(inc):
    drop(inc, "job_main")
    inc.metrics = [{"ts": iso(at(d, 0.3)), "metric": "rows_loaded", "entity": "tab_out", "value": v} for d, v in enumerate(inc.rows["job_main"])]
    inc.report()
    p, store = REGISTRY["related_components"], EvidenceStore()
    run_probe(p, p.Params(run_id="r", entity="tab_out", window_start=at(12), window_end=inc.alert_at), build_file_tools(inc.dir), store)
    r = examine("tab_out", inc.alert_at, store.list("r"))
    assert r.onset.known and "job_twin: healthy" in r.related_jobs


def test_a_run_that_never_happened_is_noticed_upstream(inc):
    """The feeding job has no failed run and no odd number: its run of the last day is simply not there."""
    inc.edges.append(("job_feed", "tab_in"))
    inc.rows["job_feed"], inc.extra["job_feed"], inc.start["job_feed"] = [500 + n for n in NOISE][:-1], [{} for _ in NOISE], -3.0
    inc.seconds["job_feed"] = [60] * DAYS
    drop(inc, "job_main")
    c, tests = of(inc.report(), "job_feed has had no run since")
    assert c.outcome == "supported" and c.component == "job_feed" and c.at == at(13, -3)


def test_a_pause_that_happened_before_is_no_missing_run():
    from veritas.probes.related import overdue
    daily = [at(d) for d in range(10)]
    assert overdue(daily, at(10, -1)) is None and overdue(daily, at(10, 3)) == at(10)
    weekdays = [at(d) for d in range(15) if d % 7 < 5]
    assert overdue(weekdays, at(14 + 2)) is None  # as long as a weekend
    assert overdue([at(0), at(1)], at(9)) is None  # too few to say how often it runs


def test_growth_up_to_a_failure_is_kept_apart_from_the_failure(inc):
    from veritas.probes.related import run_measures
    rows = [100, 101, 99, 100, 102, 110, 121, 133, 146, 160, 176, 194, 213, 0]
    runs = [{"pipeline": "j", "run_id": str(d), "start_ts": iso(at(d)), "duration_s": 60, "rows": v,
             "status": "success" if v else "FAILED"} for d, v in enumerate(rows)]
    ms = {m["measure"]: m for m in run_measures("j", runs, at(13, 1))}
    assert ms["rows"]["pattern"] == STEP and ms["rows_before_the_failure"]["pattern"] == GRADUAL
    assert ms["rows_before_the_failure"]["newest"] == 213 and ms["status"]["state"] == "unusual"


def test_a_date_in_the_settings_that_falls_on_the_onset_is_a_candidate(inc):
    drop(inc, "job_main", "job_twin")
    inc.setting("tab_in", -20, valid_until=iso(at(12, 12)), other="2025-05-05")
    r = inc.report()
    c, tests = of(r, "valid_until of tab_in")
    assert c.kind == "date" and c.outcome == "supported" and tests["related_jobs"] == "pass"
    assert not any("2025-05-05" in x.what for x in r.candidates)


def test_a_job_that_shares_an_input_further_up_is_compared_too(inc):
    inc.edges += [("raw", "job_feed"), ("job_feed", "tab_in"), ("raw", "job_far")]
    for j in ("job_feed", "job_far"):
        inc.rows[j], inc.extra[j], inc.start[j], inc.seconds[j] = [500 + n for n in NOISE], [{} for _ in NOISE], -2.0, [60] * DAYS
    drop(inc, "job_main", "job_far")
    r = inc.report()
    assert "job_far: affected" in r.related_jobs


def test_no_name_of_a_known_scenario_is_in_the_code_or_the_prompts():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    names = {json.loads(p.read_text(encoding="utf-8"))["entity"] for p in root.glob("fixtures/*/*/alert.json")}
    names |= {p.parent.name for p in root.glob("fixtures/*/*/alert.json")}
    words = {w for n in names for w in re.split(r"[_.]", n) if len(w) >= 5}
    text = "\n".join(p.read_text(encoding="utf-8") for d, g in (("src", "*.py"), ("prompts", "*.md")) for p in (root / d).rglob(g))
    assert len(names) >= 28 and not [w for w in words if w in text]


@pytest.mark.parametrize("turned", [True, False])
def test_slow_growth_alone_does_not_pass_if_a_measurement_shows_what_turned(inc, turned):
    """The feeding job gets slower every day; on the last day the main job starts before it has ended."""
    inc.edges += [("raw", "job_feed"), ("job_feed", "tab_in")]
    grow = [100, 101, 99, 100, 101, 104, 108, 112, 116, 120, 124, 128, 132, 136]
    inc.metrics += [{"ts": iso(at(d, -1.5)), "metric": "rows_available", "entity": "raw", "value": v} for d, v in enumerate(grow)]
    inc.rows["job_feed"], inc.extra["job_feed"], inc.start["job_feed"] = [500 + n for n in NOISE], [{} for _ in NOISE], -1.0
    inc.seconds["job_feed"] = [60] * (DAYS - 1) + [3900 if turned else 60]
    drop(inc, "job_main")
    c, tests = of(inc.report(), "rows_available of raw")
    assert c.outcome == ("open" if turned else "supported")
    assert ("turning_point" in tests) == turned
