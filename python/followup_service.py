
from python.db import get_connection

from pydantic import BaseModel, Field


class FollowupCreateRequest(BaseModel):
    channel: str = Field(min_length=1, max_length=30)
    delay_days: int = Field(default=1, ge=0)


def create_followup_task(
    lead_id,
    channel,
    scheduled_at,
    message_draft
):
    """
    Create and save a follow-up task for an existing lead.
    """

    allowed_channels = ["email", "whatsapp", "sms"]

    normalized_channel = channel.strip().lower()

    if normalized_channel not in allowed_channels:
        raise ValueError(
            "Channel must be email, whatsapp, or sms."
        )

    if not message_draft or not message_draft.strip():
        raise ValueError("Message draft cannot be empty.")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # STEP 1: Verify the lead exists.
            cursor.execute(
                """
                SELECT lead_id
                FROM leads
                WHERE lead_id = %s;
                """,
                (lead_id,)
            )

            lead = cursor.fetchone()

            if not lead:
                raise ValueError(
                    f"Lead with ID {lead_id} was not found."
                )

            # STEP 2: Create the follow-up task.
            cursor.execute(
                """
                INSERT INTO follow_up_tasks (
                    lead_id,
                    channel,
                    scheduled_at,
                    status,
                    message_draft
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING task_id, lead_id, channel,
                          scheduled_at, status;
                """,
                (
                    lead_id,
                    normalized_channel,
                    scheduled_at,
                    "pending",
                    message_draft.strip()
                )
            )

            task = cursor.fetchone()

            return {
                "task_id": task[0],
                "lead_id": task[1],
                "channel": task[2],
                "scheduled_at": task[3],
                "status": task[4]
            }

def generate_followup_draft(lead_id, channel):
    """
    Generate a personalized follow-up draft using lead information.
    This creates a draft only; it does not send any message.
    """

    allowed_channels = ["email", "whatsapp", "sms"]
    normalized_channel = channel.strip().lower()

    if normalized_channel not in allowed_channels:
        raise ValueError(
            "Channel must be email, whatsapp, or sms."
        )

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    c.first_name,
                    o.organization_name,
                    l.service_interest,
                    l.urgency
                FROM leads l
                JOIN contacts c
                    ON l.contact_id = c.contact_id
                JOIN organizations o
                    ON l.organization_id = o.organization_id
                WHERE l.lead_id = %s;
                """,
                (lead_id,)
            )

            lead = cursor.fetchone()

            if not lead:
                raise ValueError(
                    f"Lead with ID {lead_id} was not found."
                )

            first_name = lead[0]
            organization_name = lead[1]
            service_interest = lead[2]
            urgency = lead[3]

    if normalized_channel == "email":
        message = (
            f"Subject: Following up on your inquiry about "
            f"{service_interest}\n\n"
            f"Hi {first_name},\n\n"
            f"Thank you for your interest in {service_interest} "
            f"for {organization_name}. "
            f"We would love to discuss your goals and explore "
            f"how we can help.\n\n"
            f"We understand your timeline is {urgency}. "
            f"Please let us know a convenient time to connect.\n\n"
            f"Best regards,\n"
            f"SmartLead AI Team"
        )

    elif normalized_channel == "whatsapp":
        message = (
            f"Hi {first_name}! Thank you for your interest in "
            f"{service_interest} for {organization_name}. "
            f"We'd love to discuss your goals and how we can help. "
            f"Would you be available for a quick conversation?"
        )

    else:
        message = (
            f"Hi {first_name}, following up on your "
            f"{service_interest} inquiry for {organization_name}. "
            f"Let us know a convenient time to discuss."
        )

    return {
        "lead_id": lead_id,
        "channel": normalized_channel,
        "message_draft": message
    }

from datetime import datetime, timedelta, timezone


def create_personalized_followup_task(
    lead_id,
    channel,
    delay_days=1
):
    """
    Generate a personalized message and save it
    as a pending follow-up task.
    """

    if delay_days < 0:
        raise ValueError("Delay days cannot be negative.")

    # STEP 1: Generate the personalized message.
    draft_result = generate_followup_draft(
        lead_id=lead_id,
        channel=channel
    )

    # STEP 2: Schedule the follow-up.
    scheduled_at = (
        datetime.now(timezone.utc)
        + timedelta(days=delay_days)
    )

    # STEP 3: Save the task in PostgreSQL.
    task_result = create_followup_task(
        lead_id=lead_id,
        channel=draft_result["channel"],
        scheduled_at=scheduled_at,
        message_draft=draft_result["message_draft"]
    )

    return {
        "status": "success",
        "message": "Personalized follow-up created.",
        "task": task_result,
        "message_draft": draft_result["message_draft"]
    }
