from python.db import get_connection
from python.workflow_service import start_workflow, complete_workflow
from python.workflow_recovery import recover_stale_workflows
from python.workflow_service import start_workflow
from python.workflow_recovery import get_stale_workflows


def test_stale_workflow_validation():

    try:
        get_stale_workflows(timeout_minutes=0)

        assert False, "Zero timeout should not be accepted."

    except ValueError:
        print("Stale workflow timeout validation passed.")


def test_stale_workflow_detection():

    workflow = start_workflow(
        workflow_name="Stale Workflow Detection Test",
        input_reference="Day 27"
    )

    result = get_stale_workflows(timeout_minutes=30)

    assert isinstance(result, list)

    print("Stale workflow detection executed successfully.")

    return workflow["run_id"]

def test_recover_stale_workflows():

    recovered = recover_stale_workflows(timeout_minutes=30)

    assert isinstance(recovered, list)

    for workflow in recovered:
        assert workflow["execution_status"] == "failed"
        assert "Automatically recovered" in workflow["error_message"]

    print("Stale workflow recovery test passed.")
def test_recent_workflow_not_recovered():

    workflow = start_workflow(
        workflow_name="Recent Workflow Test",
        input_reference="Day 27"
    )

    recovered = recover_stale_workflows(timeout_minutes=30)

    assert all(
        item["run_id"] != workflow["run_id"]
        for item in recovered
    )

    print("Recent workflow protection passed.")

    complete_workflow(workflow["run_id"])
def test_completed_workflow_not_recovered():

    workflow = start_workflow(
        workflow_name="Completed Workflow Recovery Test",
        input_reference="Day 27"
    )

    complete_workflow(workflow["run_id"])

    recovered = recover_stale_workflows(timeout_minutes=30)

    assert all(
        item["run_id"] != workflow["run_id"]
        for item in recovered
    )

    print("Completed workflow protection passed.")

if __name__ == "__main__":

    test_stale_workflow_validation()
    test_stale_workflow_detection()
    test_recover_stale_workflows()
    test_recent_workflow_not_recovered()
    test_completed_workflow_not_recovered()
    print("\nAll Day 27 recovery tests passed.")
