
from python.followup_service import (
    create_personalized_followup_task
)


if __name__ == "__main__":

    lead_id = int(input("Enter an existing lead ID: "))

    try:
        result = create_personalized_followup_task(
            lead_id=lead_id,
            channel="email",
            delay_days=2
        )

        print("\nFollow-up created successfully!")
        print("Task ID:", result["task"]["task_id"])
        print("Lead ID:", result["task"]["lead_id"])
        print("Channel:", result["task"]["channel"])
        print("Status:", result["task"]["status"])
        print("Scheduled at:", result["task"]["scheduled_at"])

        print("\nPersonalized message:")
        print(result["message_draft"])

    except ValueError as error:
        print("\nError:", error)
