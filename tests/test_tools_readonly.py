import pytest

from veritas.tools.base import Tool
from veritas.tools.readonly import (
    ReadOnlyTools,
    ReadOnlyViolation,
    assert_read_only,
    find_write_verbs,
    is_write_op_name,
)


class Echo(Tool):
    name = "echo"
    allowed_ops = frozenset({"query", "describe"})
    executed: list = []

    def _execute(self, op, params):
        Echo.executed.append((op, params))
        return {"op": op, "params": params}


WRITES = [
    "INSERT INTO t VALUES (1)",
    "insert  into t select 1",
    "UPDATE orders SET status='x' WHERE id=1",
    "DELETE FROM orders WHERE 1=1",
    "DROP TABLE users",
    "drop/**/table users",
    "DROP\nTABLE users",
    "ALTER TABLE t ADD COLUMN c INT",
    "CREATE OR REPLACE TABLE t AS SELECT 1",
    "TRUNCATE TABLE t",
    "MERGE INTO t USING s ON t.id=s.id WHEN MATCHED THEN DELETE",
    "GRANT SELECT ON t TO user:x",
    "EXPORT DATA OPTIONS(uri='gs://b/x') AS SELECT 1",
    "SELECT 1; DROP TABLE t",
    "rm -rf /tmp/x",
    "rm file.txt",
    "ls; rm -f x",
    "echo hi > /etc/passwd",
    "git push origin main",
    "git commit -m x",
    "git reset --hard HEAD~1",
    "git -C repo push",
    "kubectl apply -f x.yaml",
    "kubectl delete pod p",
    "kubectl -n ns scale deploy d --replicas=0",
    "gcloud compute instances delete vm1",
    "gcloud sql instances patch db --tier=x",
    "gcloud projects add-iam-policy-binding p --member=m --role=r",
    "gcloud functions deploy f",
    "gsutil rm gs://b/o",
    "bq rm -f t",
    "aws s3 rm s3://b/k",
    "terraform apply",
    "curl -X POST http://x/y",
    "curl http://x -d a=1",
    "airflow dags trigger d",
    "docker rm c",
    "sudo ls",
    "echo $(rm x)",
]

READS = [
    "SELECT * FROM `proj.ds.t` WHERE ts > '2026-01-01' LIMIT 10",
    "WITH a AS (SELECT 1) SELECT * FROM a",
    "severity>=ERROR AND textPayload:\"failed to update config\"",
    "job failed: could not delete temp file (permission denied)",
    "resource.type=\"cloud_composer_environment\"",
    "git log --oneline -n 20",
    "git diff HEAD~1 -- path/to/file.py",
    "kubectl get pods -n prod",
    "gcloud logging read 'severity>=ERROR' --limit 5",
    "the migration will drop in latency; update expected",
    "SELECT created_at FROM t -- we should insert later",
    "ls -la /var/log",
]


@pytest.mark.parametrize("text", WRITES)
def test_write_verbs_rejected(text):
    assert find_write_verbs(text), text
    with pytest.raises(ReadOnlyViolation):
        assert_read_only("query", {"q": text})


@pytest.mark.parametrize("text", READS)
def test_reads_pass(text):
    assert find_write_verbs(text) == [], text
    assert_read_only("query", {"q": text})


def test_nested_params_are_scanned():
    with pytest.raises(ReadOnlyViolation):
        assert_read_only("query", {"a": {"b": ["ok", ("fine", "DROP TABLE x")]}})


def test_unlisted_op_rejected_before_execute():
    Echo.executed.clear()
    t = Echo()
    with pytest.raises(ReadOnlyViolation, match="not an allow-listed"):
        t.call("mutate", q="SELECT 1")
    assert Echo.executed == []


def test_write_arg_rejected_before_execute():
    Echo.executed.clear()
    with pytest.raises(ReadOnlyViolation):
        Echo().call("query", sql="DELETE FROM t WHERE true")
    assert Echo.executed == []


def test_allowed_read_executes():
    Echo.executed.clear()
    assert Echo().call("query", sql="SELECT 1")["op"] == "query"
    assert len(Echo.executed) == 1


@pytest.mark.parametrize("op", ["delete_table", "update", "createJob", "rm", "git_push", "exec", "request"])
def test_cannot_allowlist_write_like_ops(op):
    with pytest.raises(TypeError, match="write-like"):

        class Bad(Tool):
            name = "bad"
            allowed_ops = frozenset({"query", op})


@pytest.mark.parametrize("op", ["show", "inspect", "describe", "list_tables"])
def test_harmless_op_names_pass_deny_check(op):
    assert not is_write_op_name(op)
    assert_read_only(op, {})


@pytest.mark.parametrize(
    "op", ["deleteRow", "delete_row", "DROP", "dropTable", "git push", "update-item", "rm"]
)
def test_write_op_names_rejected_by_token(op):
    assert is_write_op_name(op)
    with pytest.raises(ReadOnlyViolation, match="not a known read operation"):
        assert_read_only(op, {})


def test_tool_requires_name_and_ops():
    with pytest.raises(TypeError):

        class NoName(Tool):
            allowed_ops = frozenset({"query"})

    with pytest.raises(TypeError):

        class NoOps(Tool):
            name = "x"
            allowed_ops = frozenset()


def test_facade_dispatch_and_unknown_tool():
    f = ReadOnlyTools([Echo()])
    assert f.call("echo", "describe", target="t")["op"] == "describe"
    assert f.ops("echo") == ["describe", "query"]
    with pytest.raises(ReadOnlyViolation, match="unknown tool"):
        f.call("shell", "query", cmd="ls")
    with pytest.raises(ReadOnlyViolation):
        f.call("echo", "query", sql="DROP TABLE t")


def test_facade_has_no_generic_request_escape_hatch():
    f = ReadOnlyTools([Echo()])
    assert not hasattr(f, "request") and not hasattr(f, "execute") and not hasattr(f, "run")
    with pytest.raises(ValueError):
        f.register(Echo())
