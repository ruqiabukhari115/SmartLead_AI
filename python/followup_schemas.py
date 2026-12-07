
from pydantic import BaseModel, Field


class FollowupApprovalRequest(BaseModel):
    decision: str = Field(min_length=1, max_length=20)
    reviewed_by: str = Field(min_length=1, max_length=150)


class LeadResponseRequest(BaseModel):
    channel: str = Field(min_length=1, max_length=30)
    response_message: str = Field(min_length=1)
    recorded_by: str = Field(
        default="SmartLead AI",
        max_length=150
    )
class FollowupCreateRequest(BaseModel):
    channel: str = Field(min_length=1, max_length=30)
    delay_days: int = Field(default=1, ge=0)