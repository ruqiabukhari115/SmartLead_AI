
from db import get_connection


def create_lead(lead):
    """
    Save an incoming lead in PostgreSQL.

    Reuse an existing organization and contact when possible.
    Reject the same service inquiry within 24 hours.
    Record successful lead creation in the activities table.
    """

    normalized_email = str(lead.email).strip().lower()
    normalized_service = lead.service_interest.strip()

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # STEP 1: Find or create the organization.
            cursor.execute(
                """
                SELECT organization_id
                FROM organizations
                WHERE LOWER(organization_name) = LOWER(%s)
                ORDER BY organization_id
                LIMIT 1;
                """,
                (lead.organization_name.strip(),)
            )

            organization = cursor.fetchone()

            if organization:
                organization_id = organization[0]
            else:
                cursor.execute(
                    """
                    INSERT INTO organizations (
                        organization_name,
                        industry
                    )
                    VALUES (%s, %s)
                    RETURNING organization_id;
                    """,
                    (
                        lead.organization_name.strip(),
                        lead.industry
                    )
                )

                organization_id = cursor.fetchone()[0]

            # STEP 2: Find or create the contact.
            cursor.execute(
                """
                SELECT contact_id, organization_id
                FROM contacts
                WHERE LOWER(email) = %s
                LIMIT 1;
                """,
                (normalized_email,)
            )

            contact = cursor.fetchone()

            if contact:
                contact_id = contact[0]
                existing_organization_id = contact[1]

                if existing_organization_id != organization_id:
                    raise ValueError(
                        "This email is already associated "
                        "with another organization."
                    )

                # Refresh existing contact information.
                cursor.execute(
                    """
                    UPDATE contacts
                    SET
                        first_name = %s,
                        last_name = %s,
                        phone = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE contact_id = %s;
                    """,
                    (
                        lead.first_name.strip(),
                        lead.last_name.strip(),
                        lead.phone,
                        contact_id
                    )
                )

            else:
                cursor.execute(
                    """
                    INSERT INTO contacts (
                        organization_id,
                        first_name,
                        last_name,
                        email,
                        phone
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING contact_id;
                    """,
                    (
                        organization_id,
                        lead.first_name.strip(),
                        lead.last_name.strip(),
                        normalized_email,
                        lead.phone
                    )
                )

                contact_id = cursor.fetchone()[0]

            # STEP 3: Protect against duplicate inquiries.
            # Serialize requests for the same contact and service.
            dedupe_key = (
                f"{contact_id}:{normalized_service.casefold()}"
            )

            cursor.execute(
                """
                SELECT pg_advisory_xact_lock(
                    hashtextextended(%s, 0)
                );
                """,
                (dedupe_key,)
            )

            # Check for the same service inquiry in the last 24 hours.
            cursor.execute(
                """
                SELECT lead_id, created_at
                FROM leads
                WHERE contact_id = %s
                  AND LOWER(BTRIM(service_interest)) = LOWER(%s)
                  AND created_at >=
                      CURRENT_TIMESTAMP - INTERVAL '24 hours'
                ORDER BY created_at DESC
                LIMIT 1;
                """,
                (contact_id, normalized_service)
            )

            duplicate_lead = cursor.fetchone()

            if duplicate_lead:
                raise ValueError(
                    f"Duplicate inquiry detected. "
                    f"Existing lead ID: {duplicate_lead[0]}. "
                    f"The same service inquiry was submitted "
                    f"within 24 hours."
                )

            # STEP 4: Find the New pipeline stage.
            cursor.execute(
                """
                SELECT stage_id
                FROM pipeline_stages
                WHERE stage_key = %s;
                """,
                ("new",)
            )

            stage = cursor.fetchone()

            if not stage:
                raise ValueError(
                    "The New pipeline stage was not found."
                )

            new_stage_id = stage[0]

            # STEP 5: Create the lead.
            cursor.execute(
                """
                INSERT INTO leads (
                    organization_id,
                    contact_id,
                    service_interest,
                    lead_source,
                    budget_min,
                    budget_max,
                    currency,
                    urgency,
                    qualification_score,
                    stage_id
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING lead_id;
                """,
                (
                    organization_id,
                    contact_id,
                    normalized_service,
                    lead.lead_source,
                    lead.budget_min,
                    lead.budget_max,
                    lead.currency.upper(),
                    lead.urgency,
                    0,
                    new_stage_id
                )
            )

            lead_id = cursor.fetchone()[0]

            # STEP 6: Record lead creation activity.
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
                    "Lead Created",
                    "inbound",
                    "New lead received",
                    (
                        f"New inquiry for {normalized_service}. "
                        f"Source: {lead.lead_source}."
                    ),
                    "SmartLead AI API"
                )
            )

            activity = cursor.fetchone()

            return {
                "lead_id": lead_id,
                "organization_id": organization_id,
                "contact_id": contact_id,
                "activity_id": activity[0],
                "pipeline_stage": "New",
                "email": normalized_email
            }
