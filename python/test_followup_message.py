
from python.followup_service import generate_followup_draft


if __name__ == "__main__":

    lead_id = int(input("Enter an existing lead ID: "))

    for channel in ["email", "whatsapp", "sms"]:
        try:
            result = generate_followup_draft(
                lead_id=lead_id,
                channel=channel
            )

            print(f"\n--- {channel.upper()} DRAFT ---")
            print(result["message_draft"])

        except ValueError as error:
            print(error)
