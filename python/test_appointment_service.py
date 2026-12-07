
from datetime import datetime, timedelta, timezone

from python.appointment_service import create_appointment


if __name__ == "__main__":

    lead_id = int(input("Enter an existing lead ID: "))

    # Schedule an appointment two days from now.
    appointment_start = (
        datetime.now(timezone.utc) + timedelta(days=2)
    )

    appointment_end = (
        appointment_start + timedelta(minutes=30)
    )

    try:
        result = create_appointment(
            lead_id=lead_id,
            appointment_start=appointment_start,
            appointment_end=appointment_end,
            meeting_notes="Initial sales consultation."
        )

        print("\nAppointment created successfully!")
        print("Appointment ID:", result["appointment_id"])
        print("Lead ID:", result["lead_id"])
        print("Start:", result["appointment_start"])
        print("End:", result["appointment_end"])
        print("Status:", result["status"])

    except ValueError as error:
        print("\nAppointment creation failed:")
        print(error)
