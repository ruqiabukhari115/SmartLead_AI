
from python.db import get_connection
from python.assignment_service import assign_lead


def auto_assign_lead(lead_id, organization_id):
    """
    Assign a lead to the next active sales user
    using round-robin distribution.
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # 1. Verify the lead and organization.
            cursor.execute(
                """
                SELECT lead_id, assigned_to
                FROM leads
                WHERE lead_id = %s
                  AND organization_id = %s
                FOR UPDATE;
                """,
                (lead_id, organization_id)
            )

            lead = cursor.fetchone()

            if not lead:
                raise ValueError(
                    "Lead was not found in this organization."
                )

            if lead[1] is not None:
                raise ValueError(
                    "This lead already has an assigned owner."
                )

            # 2. Find active sales users.
            cursor.execute(
                """
                SELECT user_id
                FROM sales_users
                WHERE is_active = TRUE
                  AND role IN ('sales_agent', 'sales_manager')
                ORDER BY user_id;
                """
            )

            users = [row[0] for row in cursor.fetchall()]

            if not users:
                raise ValueError(
                    "No active sales users are available."
                )

            # 3. Create the counter if it does not exist.
            cursor.execute(
                """
                INSERT INTO assignment_counters (
                    organization_id, last_user_id
                )
                VALUES (%s, NULL)
                ON CONFLICT (organization_id) DO NOTHING;
                """,
                (organization_id,)
            )

            # 4. Lock the counter.
            cursor.execute(
                """
                SELECT last_user_id
                FROM assignment_counters
                WHERE organization_id = %s
                FOR UPDATE;
                """,
                (organization_id,)
            )

            last_user_id = cursor.fetchone()[0]

            # 5. Select the next user.
            if last_user_id in users:
                current_index = users.index(last_user_id)
                next_index = (current_index + 1) % len(users)
            else:
                next_index = 0

            next_user_id = users[next_index]

            # 6. Save the counter.
            cursor.execute(
                """
                UPDATE assignment_counters
                SET last_user_id = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE organization_id = %s;
                """,
                (next_user_id, organization_id)
            )

    # 7. Assign the lead after the counter transaction commits.
    return assign_lead(
        lead_id=lead_id,
        user_id=next_user_id,
        changed_by="SmartLead AI Auto Distribution"
    )
