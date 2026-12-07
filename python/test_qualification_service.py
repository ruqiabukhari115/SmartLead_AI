
from qualification_service import qualify_and_save_lead


if __name__ == "__main__":
    lead_id = int(input("Enter an existing lead ID: "))

    result = qualify_and_save_lead(lead_id)

    print("\nLead successfully qualified and updated!")
    print("----------------------------------------")

    for key, value in result.items():
        print(f"{key}: {value}")
