
from python.followup_management import get_followup_tasks


if __name__ == "__main__":

    print("1. View all tasks")
    print("2. View pending tasks")
    print("3. View approved tasks")
    print("4. View tasks for a specific lead")

    choice = input("Choose an option: ").strip()

    try:
        if choice == "1":
            tasks = get_followup_tasks()

        elif choice == "2":
            tasks = get_followup_tasks(status="pending")

        elif choice == "3":
            tasks = get_followup_tasks(status="approved")

        elif choice == "4":
            lead_id = int(input("Enter lead ID: "))
            tasks = get_followup_tasks(lead_id=lead_id)

        else:
            raise ValueError("Invalid menu option.")

        print(f"\nFound {len(tasks)} task(s).")

        for task in tasks:
            print("\n-------------------------")
            print("Task ID:", task["task_id"])
            print("Lead ID:", task["lead_id"])
            print("Channel:", task["channel"])
            print("Scheduled:", task["scheduled_at"])
            print("Status:", task["status"])
            print("Message:", task["message_draft"])

    except ValueError as error:
        print("Error:", error)
