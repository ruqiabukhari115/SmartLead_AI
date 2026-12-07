from python.db import get_connection

from python.workflow_service import (
    start_workflow,
    complete_workflow,
    fail_workflow,
    check_workflow_running
)

from python.workflow_recovery import recover_stale_workflows

def get_workflow_status(run_id):

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT execution_status, error_message, finished_at
                FROM workflow_runs
                WHERE run_id = %s;
                """,
                (run_id,)
            )

            return cursor.fetchone()

def test_successful_workflow():

    workflow = start_workflow(
        "Day 28 Success Test",
        "Reliability Test 1"
    )

    result = complete_workflow(workflow["run_id"])

    assert result["execution_status"] == "success"

    status = get_workflow_status(workflow["run_id"])

    assert status[0] == "success"
    assert status[2] is not None

    print("Successful workflow test passed.")

def test_failed_workflow():

    workflow = start_workflow(
        "Day 28 Failure Test",
        "Reliability Test 2"
    )

    result = fail_workflow(
        workflow["run_id"],
        "Simulated workflow failure."
    )

    assert result["execution_status"] == "failed"

    status = get_workflow_status(workflow["run_id"])

    assert status[0] == "failed"
    assert status[1] == "Simulated workflow failure."
    assert status[2] is not None

    print("Failed workflow test passed.")

def test_duplicate_execution():

    first = start_workflow(
        "Day 28 Duplicate Test",
        "Reliability Test 3"
    )

    second = start_workflow(
        "Day 28 Duplicate Test",
        "Reliability Test 3"
    )

    assert first["run_id"] == second["run_id"]
    assert first["already_running"] is False
    assert second["already_running"] is True

    complete_workflow(first["run_id"])

    print("Duplicate execution protection passed.")

def test_running_workflow_detection():

    workflow = start_workflow(
        "Day 28 Running Test",
        "Reliability Test 4"
    )

    result = check_workflow_running(
        "Day 28 Running Test",
        "Reliability Test 4"
    )

    assert result["is_running"] is True
    assert result["run_id"] == workflow["run_id"]

    complete_workflow(workflow["run_id"])

    print("Running workflow detection passed.")

def test_invalid_workflow_inputs():

    try:
        start_workflow("   ")
        assert False, "Blank workflow name should be rejected."
    except ValueError:
        pass

    try:
        complete_workflow(0)
        assert False, "Invalid run ID should be rejected."
    except ValueError:
        pass

    try:
        fail_workflow(0, "Test error")
        assert False, "Invalid run ID should be rejected."
    except ValueError:
        pass

    print("Invalid workflow input protection passed.")

def test_stale_workflow_recovery():

    workflow = start_workflow(
        "Day 28 Recovery Test",
        "Reliability Test 5"
    )

    run_id = workflow["run_id"]

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                UPDATE workflow_runs
                SET started_at = NOW() - INTERVAL '45 minutes'
                WHERE run_id = %s
                  AND execution_status = 'running';
                """,
                (run_id,)
            )

    recovered = recover_stale_workflows(timeout_minutes=30)

    assert any(
        item["run_id"] == run_id
        for item in recovered
    )

    status = get_workflow_status(run_id)

    assert status[0] == "failed"
    assert "Automatically recovered" in status[1]
    assert status[2] is not None

    print("Stale workflow recovery integration passed.")

if __name__ == "__main__":

    test_successful_workflow()
    test_failed_workflow()
    test_duplicate_execution()
    test_running_workflow_detection()
    test_invalid_workflow_inputs()
    test_stale_workflow_recovery()

    print("\nAll Day 28 reliability tests passed.")
