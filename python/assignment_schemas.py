
from pydantic import BaseModel, Field


class LeadAssignmentRequest(BaseModel):
    user_id: int = Field(gt=0)
