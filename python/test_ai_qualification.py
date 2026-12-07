
from types import SimpleNamespace

from ai_qualification import qualify_lead


test_lead = SimpleNamespace(
    organization_name="Ayesha Fashion Store",
    industry="E-commerce / Fashion",
    first_name="Ayesha",
    last_name="Khan",
    service_interest="Instagram Marketing",
    budget_min=40000,
    budget_max=50000,
    currency="PKR",
    urgency="Within 2 weeks",
    lead_source="Website Form"
)


if __name__ == "__main__":
    print("Testing SmartLead AI Qualification Engine...")

    result = qualify_lead(test_lead)

    print("\nAI Qualification Result")
    print("-----------------------")

    for key, value in result.items():
        print(f"{key}: {value}")
