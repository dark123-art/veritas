"""Validation steps may look at things; they may not run or change anything."""
import pytest

from veritas.reasoning.observation import why_not_read_only
from veritas.tools.readonly import ReadOnlyViolation, assert_read_only

RUNS_OR_CHANGES = [
    "Run pipeline job_a and confirm status success", "Confirm the binding, then re-run the job",
    "Verify access by running a test query", "Check the table after a manual run", "Trigger the DAG and check its status",
    "Confirm that a rerun succeeds", "Check that the job works: execute it once", "Insert a row and verify that it lands",
    "Verify by writing a test record", "Check the table and write requests to it", "Check the queue and send a request", "Restart the service and watch the logs", "Backfill one day and compare row counts",
    "After running the pipeline, check the row count", "Check the logs. Retry the job.", "Perform a test write and check it",
    "Confirm with `kubectl rollout restart deploy/x`", "You should start the job and look at its status",
    "Update the config and read it back", "Compare counts and delete the extra rows", "Confirm it via a dry run",
]
READ_ONLY = [
    "Confirm that the binding exists and that the next scheduled run succeeded",
    "Read the dataset policy and confirm the role is listed", "Check the run history: the latest run has status success",
    "Compare the row count of the next scheduled load with the baseline",
    "Query the logs for new access errors since the change and confirm that there are none",
    "Confirm the setting reads back as 30 and the error no longer appears", "Check the start time and run status of the job",
    "After the change is applied, confirm that the policy lists the member",
    "Wait for the next scheduled run, and check that it finished without errors",
    "Review run durations and load times for the next three days", "SELECT COUNT(*) and compare it with yesterday",
    "Observe the duration and write request metrics on the next scheduled run and confirm they return to normal",
    "Check read and write latency of the table after the next scheduled load", "Verify that no updates were lost", "Check that the change was deployed and the schema matches the contract",
]


@pytest.mark.parametrize("text", RUNS_OR_CHANGES)
def test_checks_that_run_or_change_something_are_refused(text):
    assert "runs or changes something" in why_not_read_only(text)


@pytest.mark.parametrize("text", READ_ONLY)
def test_checks_that_only_look_are_allowed(text):
    assert why_not_read_only(text) is None


def test_a_check_must_say_what_to_look_at():
    assert "does not say what to look at" in why_not_read_only("The pipeline works with the new role")


ORDINARY_WORDS = [
    "Check the upstream data source logs", "Compare the source table with the target table", "Check source - target row counts",
    'Check that the source "orders" has new rows', "Check the service account and its roles", "Review commits that touch the parser",
    "Check whether the host logged a shutdown or a reboot", "Check the service restart history", "Read the exec summary of the job",
    "Confirm that the role grant for the loader on the dataset is listed", "Check who made the revoke of that role from the account",
    "Check the logs for a kill signal", "Compare target and source tables",
]
COMMANDS = [
    "Check it, then source ./env.sh", "source ~/.bashrc and look at the variables", "Check with `source venv/bin/activate`",
    "Look at the pid and kill -9 4711", "Check the disk; reboot -f", "Look, then shutdown -h now", "Kill the stuck worker and check again",
    "Reboot the host and watch the logs", "Check by killing one worker", "Shut down the pool and compare", "View it with exec /bin/sh",
    "Check the unit: service nginx restart", "Confirm with GRANT SELECT ON t TO u", "Check REVOKE ALL ON t FROM u",
    "Touch the marker file and look at the next run", "touch /tmp/ready and check", "cat x | kill 12", "Source the profile and check the path",
]


@pytest.mark.parametrize("text", ORDINARY_WORDS)
def test_words_that_are_also_commands_are_allowed_in_ordinary_sentences(text):
    assert why_not_read_only(text) is None


@pytest.mark.parametrize("text", COMMANDS)
def test_the_same_words_are_refused_where_they_are_commands(text):
    assert "runs or changes something" in why_not_read_only(text)


def test_tool_calls_keep_the_strict_reading():
    for text in ("x | source table", "; kill 1", "exec sh", "grant select on t to u"):
        with pytest.raises(ReadOnlyViolation):
            assert_read_only("query", {"text": text})


NAMES_NOT_COMMANDS = [
    "After the next scheduled run, confirm that the execution duration and write requests return to usual levels.",
    "Confirm that write requests, retries and duration are back to normal after the next run", "Check the duration and write requests",
    "Check the duration and write requests per run after the next scheduled run", "Compare the row count and write operations with the day before",
    "Confirm that after the next run, write requests stay below the limit", "Check that latency and load times are normal and insert errors have stopped",
    "Compare duration and write requests after the change with the values before it", "Confirm that reads and update operations no longer appear in the error log",
    "Confirm that throughput and publish failures are at their usual level", "Check that memory and write requests to the table are lower",
]
STILL_COMMANDS = [
    "Check the table and write requests to it", "Check the queue and write requests into it until it is full", "Check the queue, then write requests",
    "Please write requests to the table and check them", "You can write requests and watch the latency", "Check the queue and send requests",
    "Check the log and retry failures", "Check the log and delete errors", "Check the queue and start operations", "Check the queue and write requests in a loop",
    "Write requests to the queue and check that they arrive", "Confirm the duration and write requests return to normal, then rerun the job",
    "Check that duration and write requests are normal and restart the pool", "Check the errors and write a test request", "Check it and insert rows",
    "Check that duration and write requests return to normal; bq rm data.t",
]


@pytest.mark.parametrize("text", NAMES_NOT_COMMANDS)
def test_the_name_of_a_measurement_is_not_a_command(text):
    assert why_not_read_only(text) is None


@pytest.mark.parametrize("text", STILL_COMMANDS)
def test_real_instructions_next_to_such_names_are_still_refused(text):
    assert "runs or changes something" in why_not_read_only(text)
