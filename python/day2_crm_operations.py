from db import get_connection


def get_or_create_organization(cursor):
    name = "Ayesha Fashion Store"

    cursor.execute(
        """
        SELECT organization_id
        FROM organizations
        WHERE organization_name = %s;
        """,
        (name,)
    )

    result = cursor.fetchone()

    if result:
        print("Organization already exists.")
        return result[0]

    cursor.execute(
        """
        INSERT INTO organizations (
            organization_name,
            industry
        )
        VALUES (%s, %s)
        RETURNING organization_id;
        """,
        (name, "E-commerce / Fashion")
    )

    organization_id = cursor.fetchone()[0]

    print("Organization created.")

    return organization_id


def get_or_create_contact(cursor, organization_id):
    email = "ayesha@example.com"

    cursor.execute(
        """
        SELECT contact_id
        FROM contacts
        WHERE LOWER(email) = LOWER(%s);
        """,
        (email,)
    )

    result = cursor.fetchone()

    if result:
        print("Contact already exists.")
        return result[0]

    cursor.execute(
        """
        INSERT INTO contacts (
            organization_id,
            first_name,
            last_name,
            email,
            marketing_consent
        )
        VALUES (%s, %s, %s, %s, %s)
        RETURNING contact_id;
        """,
        (
            organization_id,
            "Ayesha",
            "Khan",
            email,
            False
        )
    )

    contact_id = cursor.fetchone()[0]

    print("Contact created.")

    return contact_id


def get_or_create_lead(cursor, organization_id, contact_id):
    service = "Instagram Marketing"

    cursor.execute(
        """
        SELECT lead_id
        FROM leads
        WHERE contact_id = %s
          AND service_interest = %s;
        """,
        (contact_id, service)
    )

    result = cursor.fetchone()

    if result:
        print("Lead already exists.")
        return result[0]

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
            stage_id
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING lead_id;
        """,
        (
            organization_id,
            contact_id,
            service,
            "Website Inquiry",
            40000,
            50000,
            "PKR",
            "Within 2 weeks",
            new_stage_id
        )
    )

    lead_id = cursor.fetchone()[0]

    print("Lead created.")

    return lead_id


def main():
    connection = get_connection()

    try:
        with connection:
            with connection.cursor() as cursor:

                organization_id = get_or_create_organization(
                    cursor
                )

                contact_id = get_or_create_contact(
                    cursor,
                    organization_id
                )

                lead_id = get_or_create_lead(
                    cursor,
                    organization_id,
                    contact_id
                )

                cursor.execute(
                    """
                    SELECT
                        l.lead_id,
                        o.organization_name,
                        c.first_name,
                        c.last_name,
                        c.email,
                        l.service_interest,
                        l.budget_min,
                        l.budget_max,
                        l.currency,
                        p.stage_name
                    FROM leads l
                    JOIN organizations o
                        ON l.organization_id = o.organization_id
                    JOIN contacts c
                        ON l.contact_id = c.contact_id
                    JOIN pipeline_stages p
                        ON l.stage_id = p.stage_id
                    WHERE l.lead_id = %s;
                    """,
                    (lead_id,)
                )

                lead = cursor.fetchone()

                print("\n--- SMARTLEAD AI CRM RECORD ---")
                print("Lead ID:", lead[0])
                print("Business:", lead[1])
                print("Contact:", lead[2], lead[3])
                print("Email:", lead[4])
                print("Service:", lead[5])
                print(
                    "Budget:",
                    lead[6], "-", lead[7], lead[8]
                )
                print("Pipeline Stage:", lead[9])

    finally:
        connection.close()
        print("\nDatabase connection closed.")


if __name__ == "__main__":
    main()
