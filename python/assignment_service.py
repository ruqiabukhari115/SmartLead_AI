
from python.db import get_connection


def assign_lead(lead_id, user_id, changed_by="SmartLead AI API"):
    """
    Assign a lead to an active sales team member.
    Record the assignment in the activity history.
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # STEP 1: Check whether the lead exists.
            cursor.execute(
                """
                SELECT lead_id, assigned_to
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

            previous_user_id = lead[1]

            # STEP 2: Check whether the sales user exists and is active.
            cursor.execute(
                """
                SELECT user_id, full_name, email
                FROM sales_users
                WHERE user_id = %s
                  AND is_active = TRUE;
                """,
                (user_id,)
            )

            sales_user = cursor.fetchone()

            if not sales_user:
                raise ValueError(
                    f"Active sales user with ID {user_id} was not found."
                )

            assigned_user_id = sales_user[0]
            assigned_user_name = sales_user[1]
            assigned_user_email = sales_user[2]

            # STEP 3: Prevent unnecessary reassignment.
            if previous_user_id == assigned_user_id:
                raise ValueError(
                    "This lead is already assigned to this sales user."
                )

            # STEP 4: Update lead ownership.
            cursor.execute(
                """
                UPDATE leads
                SET assigned_to = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE lead_id = %s;
                """,
                (assigned_user_id, lead_id)
            )

            # STEP 5: Record ownership change in activity history.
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
                    "Lead Assigned",
                    "internal",
                    f"Lead assigned to {assigned_user_name}",
                    (
                        f"Previous user ID: {previous_user_id}. "
                        f"New owner: {assigned_user_name} "
                        f"({assigned_user_email})."
                    ),
                    changed_by
                )
            )

            activity_id = cursor.fetchone()[0]

            return {
                "lead_id": lead_id,
                "previous_user_id": previous_user_id,
                "assigned_user_id": assigned_user_id,
                "assigned_user_name": assigned_user_name,
                "assigned_user_email": assigned_user_email,
                "activity_id": activity_id,
                "status": "success"
            }
