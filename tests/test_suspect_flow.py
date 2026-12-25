"""What a run does with the suspect tests, end to end, with a scripted model."""
import json

from agent_kit import ref, run_agent
from test_agent import DENIED, perm_diag, perm_script

from veritas.approval.package import build_package, render_markdown, render_review
from veritas.bench.runner import summarize
from veritas.bench.scenarios import by_category

CAT = "permissions_failure"
UNRELATED = '"resource": "datasets/ds_unrelated"'
README = '"path": "docs/README.md"'


def blaming(needle, text):
    """A diagnosis that blames another recorded change than the one that fits."""
    def diag(prompt, n):
        d = perm_diag(prompt, n)
        cause, _, link, root = d["claims"]
        cause.update(refs=[ref(prompt, needle)], text=text)
        link.update(refs=[ref(prompt, needle), link["refs"][1]], text=f"{text}, and writes failed after it")
        root.update(refs=[ref(prompt, needle)], text=f"{text}, which made the writes fail")
        return d
    return diag


def events(tmp_path, name):
    return [e for l in (tmp_path / "traces" / "inc-test.jsonl").read_text(encoding="utf-8").splitlines()
            if (e := json.loads(l))["event"] == name]


def run(tmp_path, *diags):
    script = perm_script(by_category(CAT))
    script["diagnoser"] = lambda prompt, n: diags[min(n, len(diags) - 1)](prompt, n)
    return run_agent(CAT, script, tmp_path)


def test_a_cause_that_the_data_rules_out_is_sent_back_once_and_the_right_one_goes_through(tmp_path):
    res, prov, _, _ = run(tmp_path, blaming(README, "A file was changed"), perm_diag)
    assert prov.counts["diagnoser"] == 2 and prov.counts["verifier"] == 1  # the refused one never reached the verifier
    assert "did not pass the tests" in prov.prompts("diagnoser")[1] and "candidates_that_passed" in prov.prompts("diagnoser")[1]
    assert [e["result"] for e in events(tmp_path, "suspect_verdict")][0] == "failed"
    assert res.suspects.verdict.result == "passed" and res.remediation.strategy == "rollback" and not res.diagnosis.abstained


def test_a_cause_that_keeps_failing_is_not_asserted(tmp_path):
    res, prov, orch, sc = run(tmp_path, blaming(README, "A file was changed"))
    d = res.diagnosis
    assert prov.counts["diagnoser"] == 2 and d.abstained and d.root_cause_claim_id is None and d.confidence <= 0.30
    assert "suspect_failed_its_tests" in d.caps_applied and "failed a test" in d.abstention_reason
    assert "failed a test against the recorded data" in d.missing_evidence[0]
    assert "remediator" not in prov.counts and not any(s.mutates for s in res.remediation.steps)


def test_a_cause_that_cannot_be_tested_is_capped_and_leads_to_checks_only(tmp_path):
    res, prov, orch, sc = run(tmp_path, blaming(UNRELATED, "A role was added on another dataset"))
    d = res.diagnosis
    assert res.suspects.verdict.result == "untested" and "suspect_not_tested" in d.caps_applied
    assert d.confidence <= 0.55 and d.confidence_band == "low" and "could not be tested" in d.missing_evidence[0]
    assert "remediator" not in prov.counts  # no model is asked for a change
    r = res.remediation
    assert r.strategy == "investigate_further" and r.steps and all(not s.mutates and s.reversible for s in r.steps)
    assert "suspected but not proven" in r.summary and "could not be tested" in r.steps[0].proposed_change


def test_every_stage_sees_the_tests_as_data(tmp_path):
    _, prov, _, _ = run(tmp_path, perm_diag)
    for role in ("triage", "hypothesis", "step_selector", "diagnoser", "verifier"):
        text = prov.prompts(role)[0]
        at = text.index('source="suspect_tests"')
        assert '"outcome": "supported"' in text[at:] and '"timing"' in text[at:], role


def test_the_package_shows_each_test_and_its_result(tmp_path):
    res, _, orch, sc = run(tmp_path, perm_diag)
    s = {**summarize(sc, res, orch, {}, 1.0), "run_id": "run-test"}
    p = build_package(s)
    assert p["suspect_tests"]["verdict"]["result"] == "passed" and p["package_version"] == 4
    assert p["suspect_tests"]["candidates"][0]["tests"][0]["test"] == "timing"
    md = render_markdown(p)
    assert "## Tests of the suspected cause" in md and "The named cause passed its tests" in md
    assert "reach: FAILED" in md and "The problem began at 2026-04-19T06:08:00Z" in md
    text = render_review(p)
    assert "Cause tested : it passed its tests" in text and "Ruled out    : commit" in text


def test_an_older_result_without_the_tests_can_still_be_packaged(tmp_path):
    res, _, orch, sc = run(tmp_path, perm_diag)
    s = summarize(sc, res, orch, {}, 1.0)
    s.pop("suspect_tests")
    md = render_markdown(build_package(s))
    assert md.split("## Tests of the suspected cause")[1].strip().startswith("Not recorded")
    assert DENIED in md


def test_a_fault_in_the_tests_never_counts_as_passed_and_never_ends_the_run(tmp_path, monkeypatch):
    from veritas.reasoning import suspects

    def broken(*a, **k):
        raise TypeError("unexpected record")

    monkeypatch.setattr(suspects, "examine", broken)
    res, *_ = run(tmp_path, perm_diag)
    assert "could not be run" in res.suspects.note and res.suspects.verdict.result != "failed"
    assert events(tmp_path, "suspect_tests_error")
    monkeypatch.setattr(suspects, "judge", broken)
    (tmp_path / "2").mkdir()
    res, *_ = run(tmp_path / "2", perm_diag)
    assert res.suspects.verdict.result == "untested" and "suspect_not_tested" in res.diagnosis.caps_applied
    assert not any(s.mutates for s in res.remediation.steps)
