
from python.appointment_service import update_appointment_status


if __name__ == "__main__":

    appointment_id = int(
        input("Enter an appointment ID: ")
    )

    new_status = input(
        "Enter new status (confirmed/cancelled/completed/no_show): "
    )

    try:
        result = update_appointment_status(
            appointment_id=appointment_id,
            new_status=new_status,
            changed_by="Ali Ahmed"
        )

        print("\nAppointment status updated!")
        print("Appointment ID:", result["appointment_id"])
        print("Previous status:", result["previous_status"])
        print("New status:", result["new_status"])
        print("Activity ID:", result["activity_id"])

    except ValueError as error:
        print("\nUpdate failed:", error)
