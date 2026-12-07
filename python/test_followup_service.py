
from datetime import datetime, timedelta, timezone

from python.followup_service import create_followup_task


if __name__ == "__main__":

    lead_id = int(input("Enter an existing lead ID: "))

    scheduled_at = (
        datetime.now(timezone.utc) + timedelta(days=1)
    )

    message = (
        "Hi Ayesha, thank you for your interest in "
        "Instagram Marketing. We would love to discuss "
        "how we can help grow your business."
    )

    try:
        result = create_followup_task(
            lead_id=lead_id,
            channel="email",
            scheduled_at=scheduled_at,
            message_draft=message
        )

        print("\nFollow-up task created successfully!")
        print(result)

    except ValueError as error:
        print("\nTask creation failed:")
        print(error)
