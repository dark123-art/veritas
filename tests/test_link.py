"""The change must be tied to the failure by a cited record. The kinds of incident here are deliberately varied."""
import json

import pytest

from conftest import make_draft
from veritas.models import Claim, Evidence, EvidenceKind, Observability
from veritas.reasoning.link import check_link

K = EvidenceKind
TS = "2026-01-01T10:00:00Z"
ROLE = {"delta": [{"action": "REMOVE", "member": "sa:loader-7", "role": "roles/editor"}], "method": "SetIamPolicy",
        "principal": "user:job_a", "resource": "datasets/ds_main", "ts": TS}
COLUMN = {"diff": [{"path": "columns.amount.type", "before": "INT64", "after": "STRING", "change": "changed"}],
          "kind": "schema", "name": "ds_main.orders", "ts": TS}
LIMIT = {"diff": [{"path": "pool.max_connections", "before": 50, "after": 5, "change": "changed"}], "kind": "config",
         "name": "db-proxy", "ts": TS}
COMMIT = {"author": "Dev", "files": [{"path": "lib/parse_dates.py", "status": "modified"}], "message": "Speed up job_a",
          "sha": "abc1234", "ts": TS}
RUN = {"pipeline": "job_a", "status": "FAILED", "error": "failed", "start_ts": "2026-01-01T11:00:00Z"}


def log(message, resource="job_a"):
    return {"example": message, "resources": [resource], "count": 3}


def lineage(node):
    return {"entity": node, "depth": 1, "direction": "upstream", "via": "job_a"}


def ev(n, kind, record, **over):
    tool = {K.AUDIT_EVENT: "audit.query", K.CONFIG: "config.changes", K.CHANGE: "git.log", K.JOB_STATE: "runs.history",
            K.LOG: "logs.query", K.SIGNAL: "lineage.upstream", K.METRIC: "metrics.series"}[kind]
    noise = json.dumps({"note": "another line that names job_a, loader-7, amount and max_connections"})
    d = make_draft(f"{noise}\n{json.dumps(record)}", kind=kind, tool=tool, request=over.pop("request", {"start": TS}),
                   author_asserted=kind is K.CHANGE, **over)
    return Evidence(**d.model_dump(), id=f"E-{n:04d}", content_sha256="0" * 64), json.dumps(record)


def link(cause, *others, cite_in_root=()):
    """cause -> the failed run, with ``others`` cited by the causal link."""
    items = [ev(1, *cause), ev(2, K.JOB_STATE, RUN), *[ev(i, *o) for i, o in enumerate(others, 3)]]
    ref = [{"evidence_id": e.id, "quote": q[:400]} for e, q in items]
    claims = [Claim(id="C-001", type="observation", text="a", refs=ref[:1]),
              Claim(id="C-002", type="observation", text="b", refs=ref[1:2]),
              Claim(id="C-003", type="causal_link", text="c", refs=[ref[0], *ref[2:]], depends_on=["C-001", "C-002"]),
              Claim(id="C-004", type="root_cause", text="d", refs=ref[:2], depends_on=["C-003"])]
    return check_link("C-004", claims, {e.id: e for e, _ in items}, "job_a")


@pytest.mark.parametrize("cause,others", [
    ((K.AUDIT_EVENT, ROLE), [(K.LOG, log("denied for loader-7"))]),
    ((K.CONFIG, COLUMN), [(K.LOG, log("cannot parse 'amount'"))]),
    ((K.CONFIG, LIMIT), [(K.LOG, log("max_connections reached"))]),
    ((K.CONFIG, {**LIMIT, "name": "job_a"}), []),  # the failing component's own setting
    ((K.CHANGE, {**COMMIT, "files": [{"path": "sql/job_a.sql"}]}), []),
    ((K.CHANGE, COMMIT), [(K.LOG, log("error in parse_dates.py line 3"))]),
    ((K.CHANGE, {**COMMIT, "files": [{"path": "tables/ds_main.orders/ddl.json"}]}), [(K.SIGNAL, lineage("ds_main.orders"))]),
    ((K.METRIC, {"value": 4}, {"request": {"baseline": {"entity": "ds_main.orders"}}}), None),
])
def test_a_cited_record_that_ties_the_change_to_the_failure_shows_the_link(cause, others):
    if others is None:  # an upstream anomaly, tied by a dependency record
        e, q = ev(1, cause[0], cause[1], **cause[2])
        run, rq = ev(2, K.JOB_STATE, RUN)
        dep, dq = ev(3, K.SIGNAL, lineage("ds_main.orders"))
        claims = [Claim(id="C-001", type="observation", text="a", refs=[{"evidence_id": e.id, "quote": q}]),
                  Claim(id="C-002", type="observation", text="b", refs=[{"evidence_id": run.id, "quote": rq}]),
                  Claim(id="C-003", type="causal_link", text="c", depends_on=["C-001", "C-002"],
                        refs=[{"evidence_id": dep.id, "quote": dq}])]
        root = Claim(id="C-004", type="root_cause", text="d", refs=claims[0].refs, depends_on=["C-003"])
        store = {x.id: x for x in (e, run, dep)}
        assert check_link("C-004", [*claims, root], store, "job_a").shown
        bare = claims[2].model_copy(update={"refs": claims[0].refs})
        assert not check_link("C-004", [*claims[:2], bare, root], store, "job_a").shown
        return
    assert link(cause, *others).shown


@pytest.mark.parametrize("cause,others,named", [
    ((K.AUDIT_EVENT, ROLE), [], "loader-7"),  # who made the change (here "job_a") is not what changed
    ((K.AUDIT_EVENT, ROLE), [(K.SIGNAL, lineage("ds_main.orders"))], "loader-7"),  # uses the dataset, but as which account?
    ((K.CONFIG, COLUMN), [(K.SIGNAL, lineage("ds_main.orders"))], "amount"),  # uses the table, but which column?
    ((K.CONFIG, LIMIT), [(K.LOG, log("connection timed out"))], "max_connections"),
    ((K.CONFIG, LIMIT), [(K.LOG, log("max_connections reached", resource="job_z"))], "max_connections"),  # another job
    ((K.CHANGE, COMMIT), [], "parse_dates"),  # its message names job_a, but anyone can write that
])
def test_an_unproven_link_names_what_is_not_tied(cause, others, named):
    out = link(cause, *others)
    assert not out.shown and named in out.changed
    text = out.missing("job_a")
    assert named in text and "job_a" in text and "unproven" in text


def test_only_records_that_are_cited_and_were_found_count():
    cause = (K.CONFIG, LIMIT)
    items = [ev(1, *cause), ev(2, K.JOB_STATE, RUN), ev(3, K.LOG, log("max_connections reached"))]
    refs = [{"evidence_id": e.id, "quote": q[:400]} for e, q in items]

    def shown(third, other="invalid"):
        claims = [Claim(id="C-001", type="observation", text="a", refs=refs[:1]),
                  Claim(id="C-002", type="observation", text="b", refs=refs[1:2]),
                  Claim(id="C-003", type="causal_link", text="c", refs=[refs[0], *third], depends_on=["C-001", "C-002"]),
                  Claim(id="C-004", type="root_cause", text="d", refs=refs[:1], depends_on=["C-003"]),
                  Claim(id="C-005", type="observation", text="not part of the chain", refs=refs[2:], status=other)]
        return check_link("C-004", claims, store, "job_a").shown
    store = {e.id: e for e, _ in items}
    assert shown(refs[2:]) and not shown([])
    assert shown([], other="valid") and shown([], other="weak")  # any claim that passed validation may hold the link
    assert not shown([{**refs[2], "stance": "contradicts"}])
    store["E-0003"] = store["E-0003"].model_copy(update={"observability": Observability.NOT_FOUND})
    assert not shown(refs[2:])
