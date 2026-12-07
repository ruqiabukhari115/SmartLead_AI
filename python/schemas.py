
from decimal import Decimal

from pydantic import BaseModel, EmailStr, Field, model_validator


class LeadCreate(BaseModel):

    # Business information
    organization_name: str = Field(
        min_length=2,
        max_length=150
    )

    industry: str | None = Field(
        default=None,
        max_length=100
    )

    # Contact information
    first_name: str = Field(
        min_length=1,
        max_length=80
    )

    last_name: str = Field(
        min_length=1,
        max_length=80
    )

    email: EmailStr

    phone: str | None = Field(
        default=None,
        max_length=25
    )

    # Lead information
    service_interest: str = Field(
        min_length=2,
        max_length=120
    )

    lead_source: str = Field(
        default="Website Form",
        max_length=100
    )

    budget_min: Decimal | None = Field(
        default=None,
        ge=0
    )

    budget_max: Decimal | None = Field(
        default=None,
        ge=0
    )

    currency: str = Field(
        default="PKR",
        min_length=3,
        max_length=3
    )

    urgency: str = Field(
        min_length=1,
        max_length=80
    )

    # Validate the relationship between both budgets
    @model_validator(mode="after")
    def validate_budget_range(self):

        if (
            self.budget_min is not None
            and self.budget_max is not None
            and self.budget_min > self.budget_max
        ):
            raise ValueError(
                "Minimum budget cannot exceed maximum budget."
            )

        return self
