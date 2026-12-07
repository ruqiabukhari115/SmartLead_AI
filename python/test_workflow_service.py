
from psycopg.errors import UniqueViolation
from python.workflow_service import check_workflow_running
from python.workflow_service import (
    start_workflow,
    complete_workflow,
    fail_workflow
)


# TEST 1: Successful workflow
print("\nTEST 1: Successful workflow")

success_run = start_workflow(
    workflow_name="Test Lead Qualification",
    input_reference="Lead ID 4"
)

print("Started:", success_run)

success_result = complete_workflow(
    success_run["run_id"]
)

print("Completed:", success_result)


# TEST 2: Failed workflow
print("\nTEST 2: Failed workflow")

failed_run = start_workflow(
    workflow_name="Test Follow-up Workflow",
    input_reference="Lead ID 4"
)

print("Started:", failed_run)

failed_result = fail_workflow(
    failed_run["run_id"],
    "Test error: Follow-up processing failed."
)

print("Failed:", failed_result)


print("\nAll workflow logging tests completed.")


def test_cannot_complete_workflow_twice():

    workflow = start_workflow(
        workflow_name="Duplicate Completion Test",
        input_reference="Day 26"
    )

    run_id = workflow["run_id"]

    first_result = complete_workflow(run_id)

    assert first_result["execution_status"] == "success"

    try:
        complete_workflow(run_id)
        assert False, "Second completion should not be allowed."

    except ValueError as error:
        assert "no longer running" in str(error)

    print("Duplicate completion protection passed.")


def test_cannot_fail_completed_workflow():

    workflow = start_workflow(
        workflow_name="Completed Workflow Failure Test",
        input_reference="Day 26"
    )

    run_id = workflow["run_id"]

    complete_workflow(run_id)

    try:
        fail_workflow(run_id, "Testing failure protection")
        assert False, "A completed workflow must not be failed."

    except ValueError as error:
        assert "no longer running" in str(error)

    print("Completed workflow protection passed.")

def test_duplicate_running_workflow():

    workflow = start_workflow(
        workflow_name="Duplicate Running Test",
        input_reference="Lead ID 10"
    )

    result = check_workflow_running(
        workflow_name="Duplicate Running Test",
        input_reference="Lead ID 10"
    )

    assert result["is_running"] is True
    assert result["run_id"] == workflow["run_id"]

    complete_workflow(workflow["run_id"])

    result_after_completion = check_workflow_running(
        workflow_name="Duplicate Running Test",
        input_reference="Lead ID 10"
    )

    assert result_after_completion["is_running"] is False

    print("Duplicate running workflow detection passed.")
def test_database_duplicate_protection():

    first = start_workflow(
        workflow_name="Database Duplicate Test",
        input_reference="Lead ID 25"
    )

    second = start_workflow(
        workflow_name="Database Duplicate Test",
        input_reference="Lead ID 25"
    )

    assert first["run_id"] == second["run_id"]

    assert first["already_running"] is False

    assert second["already_running"] is True

    complete_workflow(first["run_id"])

    print("Database duplicate protection passed.")

if __name__ == "__main__":
    test_cannot_complete_workflow_twice()

    test_cannot_fail_completed_workflow()

    test_duplicate_running_workflow()
    test_database_duplicate_protection()

    print("\nAll retry safety tests passed.")
