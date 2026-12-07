
from python.approval_service import review_followup_task


if __name__ == "__main__":

    task_id = int(input("Enter a pending follow-up task ID: "))

    decision = input(
        "Enter decision (approve/reject): "
    )

    reviewer = input("Enter reviewer name: ")

    try:
        result = review_followup_task(
            task_id=task_id,
            decision=decision,
            reviewed_by=reviewer
        )

        print("\nTask reviewed successfully!")
        print("Task ID:", result["task_id"])
        print("Previous status:", result["previous_status"])
        print("New status:", result["new_status"])
        print("Reviewed by:", result["reviewed_by"])
        print("Activity ID:", result["activity_id"])

    except ValueError as error:
        print("\nReview failed:", error)
