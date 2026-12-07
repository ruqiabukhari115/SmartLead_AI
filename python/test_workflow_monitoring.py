from python.workflow_monitoring import (
    get_workflow_history,
    get_workflow_statistics
)


def test_workflow_history():

    history = get_workflow_history(limit=10)

    assert isinstance(history, list)

    print("\nWorkflow History:")

    for workflow in history:
        print(workflow)


def test_workflow_statistics():

    statistics = get_workflow_statistics()

    assert statistics["total_runs"] >= 0

    assert (
        statistics["successful_runs"]
        + statistics["failed_runs"]
        + statistics["running_runs"]
        == statistics["total_runs"]
    )

    print("\nWorkflow Statistics:")
    print(statistics)


if __name__ == "__main__":
    test_workflow_history()
    test_workflow_statistics()

    print("\nAll workflow monitoring tests passed.")