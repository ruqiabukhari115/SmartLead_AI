
from python.db import get_connection


def get_followup_tasks(status=None, lead_id=None):
    """
    Retrieve follow-up tasks, optionally filtered by status or lead.
    """

    allowed_statuses = [
        "pending", "approved", "sent",
        "completed", "cancelled", "failed"
    ]

    if status is not None:
        status = status.strip().lower()

        if status not in allowed_statuses:
            raise ValueError("Invalid follow-up status.")

    query = """
        SELECT
            task_id,
            lead_id,
            channel,
            scheduled_at,
            status,
            message_draft,
            sent_at,
            completed_at,
            created_at
        FROM follow_up_tasks
        WHERE 1 = 1
    """

    parameters = []

    if status:
        query += " AND status = %s"
        parameters.append(status)

    if lead_id is not None:
        if lead_id <= 0:
            raise ValueError("Lead ID must be positive.")

        query += " AND lead_id = %s"
        parameters.append(lead_id)

    query += " ORDER BY scheduled_at ASC;"

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)
            rows = cursor.fetchall()

            return [
                {
                    "task_id": row[0],
                    "lead_id": row[1],
                    "channel": row[2],
                    "scheduled_at": row[3],
                    "status": row[4],
                    "message_draft": row[5],
                    "sent_at": row[6],
                    "completed_at": row[7],
                    "created_at": row[8]
                }
                for row in rows
            ]

def record_lead_response(
    lead_id,
    channel,
    response_message,
    recorded_by="SmartLead AI"
):
    """
    Record an incoming lead response and cancel
    outstanding pending or approved follow-ups.
    """

    allowed_channels = ["email", "whatsapp", "sms"]
    normalized_channel = channel.strip().lower()

    if normalized_channel not in allowed_channels:
        raise ValueError("Invalid response channel.")

    if not response_message or not response_message.strip():
        raise ValueError("Response message cannot be empty.")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # 1. Verify the lead exists.
            cursor.execute(
                """
                SELECT lead_id
                FROM leads
                WHERE lead_id = %s
                FOR UPDATE;
                """,
                (lead_id,)
            )

            lead = cursor.fetchone()

            if not lead:
                raise ValueError(
                    f"Lead with ID {lead_id} was not found."
                )

            # 2. Record the incoming response.
            cursor.execute(
                """
                INSERT INTO activities (
                    lead_id,
                    activity_type,
                    direction,
                    subject,
                    details,
                    created_by
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING activity_id;
                """,
                (
                    lead_id,
                    "Lead Response Received",
                    "inbound",
                    f"Incoming {normalized_channel} response",
                    response_message.strip(),
                    recorded_by
                )
            )

            activity_id = cursor.fetchone()[0]

            # 3. Cancel outstanding follow-ups.
            cursor.execute(
                """
                UPDATE follow_up_tasks
                SET status = 'cancelled'
                WHERE lead_id = %s
                  AND status IN ('pending', 'approved')
                RETURNING task_id;
                """,
                (lead_id,)
            )

            cancelled_tasks = cursor.fetchall()

            return {
                "lead_id": lead_id,
                "activity_id": activity_id,
                "response_channel": normalized_channel,
                "cancelled_task_ids": [
                    row[0] for row in cancelled_tasks
                ],
                "cancelled_count": len(cancelled_tasks)
            }

def cancel_followups_for_conversion(lead_id):
    """
    Cancel outstanding follow-ups when a lead is converted.
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT l.lead_id, ps.stage_key
                FROM leads l
                JOIN pipeline_stages ps
                    ON l.stage_id = ps.stage_id
                WHERE l.lead_id = %s
                FOR UPDATE OF l;
                """,
                (lead_id,)
            )

            lead = cursor.fetchone()

            if not lead:
                raise ValueError(
                    f"Lead with ID {lead_id} was not found."
                )

            if lead[1] != "won":
                raise ValueError(
                    "Follow-ups can only be stopped for a Won lead."
                )

            cursor.execute(
                """
                UPDATE follow_up_tasks
                SET status = 'cancelled'
                WHERE lead_id = %s
                  AND status IN ('pending', 'approved')
                RETURNING task_id;
                """,
                (lead_id,)
            )

            cancelled = cursor.fetchall()

            return {
                "lead_id": lead_id,
                "cancelled_task_ids": [row[0] for row in cancelled],
                "cancelled_count": len(cancelled)
            }
