
from python.db import get_connection


def review_followup_task(task_id, decision, reviewed_by):
    """
    Approve or reject a pending follow-up task.

    Rejection is recorded as cancelled because the
    database does not have a rejected status.
    """

    allowed_decisions = ["approve", "reject"]

    decision = decision.strip().lower()
    reviewed_by = reviewed_by.strip()

    if decision not in allowed_decisions:
        raise ValueError("Decision must be approve or reject.")

    if not reviewed_by:
        raise ValueError("Reviewer name cannot be empty.")

    new_status = (
        "approved" if decision == "approve" else "cancelled"
    )

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # STEP 1: Find and lock the task.
            cursor.execute(
                """
                SELECT task_id, lead_id, status
                FROM follow_up_tasks
                WHERE task_id = %s
                FOR UPDATE;
                """,
                (task_id,)
            )

            task = cursor.fetchone()

            if not task:
                raise ValueError(
                    f"Follow-up task {task_id} was not found."
                )

            lead_id = task[1]
            current_status = task[2]

            # STEP 2: Only pending tasks can be reviewed.
            if current_status != "pending":
                raise ValueError(
                    f"Task cannot be reviewed because its "
                    f"current status is '{current_status}'."
                )

            # STEP 3: Update the task status.
            cursor.execute(
                """
                UPDATE follow_up_tasks
                SET status = %s
                WHERE task_id = %s;
                """,
                (new_status, task_id)
            )

            # STEP 4: Record the review in activity history.
            activity_type = (
                "Follow-up Approved"
                if decision == "approve"
                else "Follow-up Rejected"
            )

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
                    activity_type,
                    "internal",
                    f"Follow-up task {task_id} reviewed",
                    (
                        f"Task status changed from pending "
                        f"to {new_status}. "
                        f"Reviewed by: {reviewed_by}."
                    ),
                    reviewed_by
                )
            )

            activity_id = cursor.fetchone()[0]

            return {
                "task_id": task_id,
                "lead_id": lead_id,
                "previous_status": current_status,
                "new_status": new_status,
                "reviewed_by": reviewed_by,
                "activity_id": activity_id
            }
