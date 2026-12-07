from python.followup_management import cancel_followups_for_conversion
from python.db import get_connection


# Define the allowed sales pipeline transitions.
ALLOWED_TRANSITIONS = {
    "new": ["qualified", "lost"],
    "qualified": ["contacted", "lost"],
    "contacted": ["appointment_booked", "lost"],
    "appointment_booked": ["proposal_sent", "lost"],
    "proposal_sent": ["won", "lost"],
    "won": [],
    "lost": []
}


def update_lead_stage(
    lead_id,
    new_stage_key,
    changed_by="SmartLead AI API"
):
    """
    Move a lead to a new pipeline stage.

    Validate the transition and record it in activities.
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # STEP 1: Find and lock the existing lead.
            cursor.execute(
                """
                SELECT
                    l.lead_id,
                    l.stage_id,
                    ps.stage_key,
                    ps.stage_name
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

            current_stage_key = lead[2]
            current_stage_name = lead[3]

            # STEP 2: Find the requested destination stage.
            cursor.execute(
                """
                SELECT stage_id, stage_name, stage_key
                FROM pipeline_stages
                WHERE stage_key = %s;
                """,
                (new_stage_key.strip().lower(),)
            )

            target_stage = cursor.fetchone()

            if not target_stage:
                raise ValueError(
                    f"Pipeline stage '{new_stage_key}' does not exist."
                )

            new_stage_id = target_stage[0]
            new_stage_name = target_stage[1]
            normalized_new_key = target_stage[2]

            # STEP 3: Check whether the transition is allowed.
            allowed_stages = ALLOWED_TRANSITIONS[current_stage_key]

            if normalized_new_key == current_stage_key:
                raise ValueError(
                    "Lead is already in this pipeline stage."
                )

            if normalized_new_key not in allowed_stages:
                raise ValueError(
                    f"Cannot move a lead from "
                    f"{current_stage_name} to {new_stage_name}."
                )

            # STEP 4: Update the lead's pipeline stage.
            cursor.execute(
                """
                UPDATE leads
                SET
                    stage_id = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE lead_id = %s;
                """,
                (new_stage_id, lead_id)
            )

            # STEP 5: Record the stage transition.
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
                    "Pipeline Stage Changed",
                    "internal",
                    f"{current_stage_name} to {new_stage_name}",
                    (
                        f"Lead moved from {current_stage_name} "
                        f"to {new_stage_name}."
                    ),
                    changed_by
                )
            )

            activity_id = cursor.fetchone()[0]
            if new_stage_key == "won":
                 cancel_followups_for_conversion(lead_id)
            return {
                "lead_id": lead_id,
                "previous_stage": current_stage_name,
                "current_stage": new_stage_name,
                "activity_id": activity_id,
                "status": "success"
            }
