
from python.appointment_service import get_appointments


if __name__ == "__main__":

    print("1. View all appointments")
    print("2. View requested appointments")
    print("3. View confirmed appointments")
    print("4. View appointments for a specific lead")

    choice = input("Choose an option: ").strip()

    try:
        if choice == "1":
            appointments = get_appointments()

        elif choice == "2":
            appointments = get_appointments(
                status="requested"
            )

        elif choice == "3":
            appointments = get_appointments(
                status="confirmed"
            )

        elif choice == "4":
            lead_id = int(input("Enter lead ID: "))
            appointments = get_appointments(
                lead_id=lead_id
            )

        else:
            raise ValueError("Invalid menu option.")

        print(f"\nFound {len(appointments)} appointment(s).")

        for appointment in appointments:
            print("\n-----------------------")
            print("Appointment ID:", appointment["appointment_id"])
            print("Lead ID:", appointment["lead_id"])
            print("Start:", appointment["appointment_start"])
            print("End:", appointment["appointment_end"])
            print("Status:", appointment["status"])

    except ValueError as error:
        print("Error:", error)
