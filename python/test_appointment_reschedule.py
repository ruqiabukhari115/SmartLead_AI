
from datetime import datetime, timedelta, timezone

from python.appointment_service import reschedule_appointment


if __name__ == "__main__":

    appointment_id = int(
        input("Enter a requested or confirmed appointment ID: ")
    )

    new_start = (
        datetime.now(timezone.utc) + timedelta(days=4)
    )

    new_end = new_start + timedelta(minutes=45)

    try:
        result = reschedule_appointment(
            appointment_id=appointment_id,
            new_start=new_start,
            new_end=new_end,
            changed_by="Ali Ahmed"
        )

        print("\nAppointment rescheduled successfully!")
        print("Appointment ID:", result["appointment_id"])
        print("New start:", result["appointment_start"])
        print("New end:", result["appointment_end"])
        print("Status:", result["status"])
        print("Activity ID:", result["activity_id"])

    except ValueError as error:
        print("\nRescheduling failed:", error)
