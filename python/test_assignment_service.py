
from python.assignment_service import assign_lead


if __name__ == "__main__":

    lead_id = int(input("Enter a lead ID: "))
    user_id = int(input("Enter a sales user ID: "))

    try:
        result = assign_lead(
            lead_id=lead_id,
            user_id=user_id
        )

        print("\nLead assignment successful!")
        print(result)

    except ValueError as error:
        print("\nAssignment failed:")
        print(error)
