
from python.analytics_service import (
    get_overview,
    get_pipeline_report,
    get_qualification_report,
    get_assignment_report,
    get_followup_report,
    get_appointment_report,
    get_workflow_report
)


def test_analytics_service():

    print("\nTEST 1: Dashboard overview")
    overview = get_overview()
    print(overview)
    assert overview["leads"]["total_leads"] >= 0
    assert overview["workflows"]["total_workflows"] >= 0

    print("\nTEST 2: Pipeline report")
    pipeline = get_pipeline_report()
    print(pipeline)
    assert len(pipeline) == 7

    print("\nTEST 3: Qualification report")
    qualification = get_qualification_report()
    print(qualification)
    assert sum(row["total_leads"] for row in qualification) == 9

    print("\nTEST 4: Assignment report")
    assignments = get_assignment_report()
    print(assignments)
    assert isinstance(assignments, list)

    print("\nTEST 5: Follow-up report")
    followups = get_followup_report()
    print(followups)
    assert isinstance(followups, list)

    print("\nTEST 6: Appointment report")
    appointments = get_appointment_report()
    print(appointments)
    assert isinstance(appointments, list)

    print("\nTEST 7: Workflow report")
    workflows = get_workflow_report()
    print(workflows)
    assert sum(row["total_runs"] for row in workflows) == 64

    print("\nALL 7 ANALYTICS TESTS PASSED!")


if __name__ == "__main__":
    test_analytics_service()
