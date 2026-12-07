
from python.followup_management import record_lead_response


if __name__ == "__main__":

    lead_id = int(input("Enter an existing lead ID: "))

    try:
        result = record_lead_response(
            lead_id=lead_id,
            channel="whatsapp",
            response_message=(
                "Thank you for contacting me. "
                "I would like to discuss your services."
            ),
            recorded_by="Ali Ahmed"
        )

        print("\nLead response recorded successfully!")
        print("Lead ID:", result["lead_id"])
        print("Activity ID:", result["activity_id"])
        print("Cancelled task IDs:", result["cancelled_task_ids"])
        print("Total cancelled:", result["cancelled_count"])

    except ValueError as error:
        print("\nError:", error)
