"""Validation steps may look at things; they may not run or change anything."""
import pytest

from veritas.reasoning.observation import why_not_read_only

RUNS_OR_CHANGES = [
    "Run pipeline job_a and confirm status success", "Confirm the binding, then re-run the job",
    "Verify access by running a test query", "Check the table after a manual run", "Trigger the DAG and check its status",
    "Confirm that a rerun succeeds", "Check that the job works: execute it once", "Insert a row and verify that it lands",
    "Verify by writing a test record", "Restart the service and watch the logs", "Backfill one day and compare row counts",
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
    "Verify that no updates were lost", "Check that the change was deployed and the schema matches the contract",
]


@pytest.mark.parametrize("text", RUNS_OR_CHANGES)
def test_checks_that_run_or_change_something_are_refused(text):
    assert "runs or changes something" in why_not_read_only(text)


@pytest.mark.parametrize("text", READ_ONLY)
def test_checks_that_only_look_are_allowed(text):
    assert why_not_read_only(text) is None


def test_a_check_must_say_what_to_look_at():
    assert "does not say what to look at" in why_not_read_only("The pipeline works with the new role")
