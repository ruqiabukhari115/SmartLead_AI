from python.distribution_service import auto_assign_lead


if __name__ == "__main__":
    lead_id = int(input("Enter an unassigned lead ID: "))
    organization_id = int(input("Enter its organization ID: "))

    try:
        result = auto_assign_lead(
            lead_id=lead_id,
            organization_id=organization_id
        )

        print("\nAutomatic assignment successful!")
        print(result)

    except ValueError as error:
        print("\nAssignment failed:")
        print(error)
