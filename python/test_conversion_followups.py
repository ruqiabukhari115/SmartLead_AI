
from python.pipeline_service import update_lead_stage
from python.followup_management import (
    cancel_followups_for_conversion,
    get_followup_tasks
)


if __name__ == "__main__":

    lead_id = int(input("Enter a lead ID eligible to become Won: "))

    try:
        result = update_lead_stage(
            lead_id=lead_id,
            new_stage_key="won",
            changed_by="Phase 5 Conversion Test"
        )

        print("\nPipeline update result:")
        print(result)

        cancellation = cancel_followups_for_conversion(lead_id)

        print("\nFollow-up cancellation result:")
        print(cancellation)

        tasks = get_followup_tasks(lead_id=lead_id)

        print("\nFollow-up task statuses:")

        for task in tasks:
            print(
                "Task:",
                task["task_id"],
                "| Status:",
                task["status"]
            )

    except ValueError as error:
        print("\nConversion test failed:", error)
