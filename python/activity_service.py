
from db import get_connection


def record_activity(
    lead_id,
    activity_type,
    direction=None,
    subject=None,
    details=None,
    created_by="SmartLead AI"
):
    """
    Record an activity associated with a CRM lead.
    """

    with get_connection() as connection:

        with connection.cursor() as cursor:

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
                RETURNING activity_id, created_at;
                """,
                (
                    lead_id,
                    activity_type,
                    direction,
                    subject,
                    details,
                    created_by
                )
            )

            result = cursor.fetchone()

            return {
                "activity_id": result[0],
                "created_at": result[1].isoformat()
            }
