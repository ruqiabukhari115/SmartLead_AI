
from db import get_connection
from ai_qualification import qualify_lead


def qualify_and_save_lead(lead_id):
    """
    Retrieve an existing lead, qualify it with AI,
    and save the results in PostgreSQL.
    """

    # STEP 1: Retrieve lead information.
    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    l.lead_id,
                    o.organization_name,
                    o.industry,
                    c.first_name,
                    c.last_name,
                    l.service_interest,
                    l.budget_min,
                    l.budget_max,
                    l.currency,
                    l.urgency,
                    l.lead_source
                FROM leads l
                JOIN organizations o
                    ON l.organization_id = o.organization_id
                JOIN contacts c
                    ON l.contact_id = c.contact_id
                WHERE l.lead_id = %s;
                """,
                (lead_id,)
            )

            row = cursor.fetchone()

            if not row:
                raise ValueError(
                    f"Lead with ID {lead_id} was not found."
                )

    # STEP 2: Convert database data into an object
    # that our AI qualification function can use.
    from types import SimpleNamespace

    lead_data = SimpleNamespace(
        organization_name=row[1],
        industry=row[2],
        first_name=row[3],
        last_name=row[4],
        service_interest=row[5],
        budget_min=row[6],
        budget_max=row[7],
        currency=row[8],
        urgency=row[9],
        lead_source=row[10]
    )

    # STEP 3: Run AI qualification.
    result = qualify_lead(lead_data)

    # STEP 4: Save AI results in PostgreSQL.
    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                UPDATE leads
                SET
                    qualification_score = %s,
                    ai_summary = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE lead_id = %s
                RETURNING lead_id;
                """,
                (
                    result["qualification_score"],
                    result["ai_summary"],
                    lead_id
                )
            )

            updated_lead = cursor.fetchone()

            if not updated_lead:
                raise ValueError(
                    "Lead could not be updated."
                )

    return {
        "lead_id": lead_id,
        **result
    }
