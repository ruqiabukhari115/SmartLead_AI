
from pipeline_service import update_lead_stage


if __name__ == "__main__":
    lead_id = int(input("Enter a lead ID currently in New: "))

    try:
        result = update_lead_stage(
            lead_id=lead_id,
            new_stage_key="qualified"
        )

        print("\nPipeline update successful!")
        print("---------------------------")

        for key, value in result.items():
            print(f"{key}: {value}")

    except ValueError as error:
        print(f"\nPipeline update rejected: {error}")
