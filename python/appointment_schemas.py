
from datetime import datetime

from pydantic import BaseModel, Field


class AppointmentCreate(BaseModel):
    lead_id: int = Field(gt=0)
    appointment_start: datetime
    appointment_end: datetime
    meeting_notes: str | None = None


class AppointmentStatusUpdate(BaseModel):
    status: str = Field(min_length=1, max_length=30)
    changed_by: str = Field(
        default="SmartLead AI API",
        max_length=150
    )


class AppointmentReschedule(BaseModel):
    new_start: datetime
    new_end: datetime
    changed_by: str = Field(
        default="SmartLead AI API",
        max_length=150
    )
