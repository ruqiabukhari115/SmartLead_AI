from db import get_connection


EXPECTED_TABLES = {
    "organizations",
    "contacts",
    "pipeline_stages",
    "leads",
    "activities",
    "follow_up_tasks",
    "appointments",
    "workflow_runs"
}

EXPECTED_STAGES = {
    "new",
    "qualified",
    "contacted",
    "appointment_booked",
    "proposal_sent",
    "won",
    "lost"
}


def check_tables(cursor):
    cursor.execute(
        """
        SELECT table_name
        FROM information_schema.tables
        WHERE table_schema = 'public'
          AND table_type = 'BASE TABLE';
        """
    )

    actual_tables = {
        row[0] for row in cursor.fetchall()
    }

    missing_tables = EXPECTED_TABLES - actual_tables

    passed = len(missing_tables) == 0

    print(
        "PASS: All 8 database tables exist."
        if passed
        else f"FAIL: Missing tables: {missing_tables}"
    )

    return passed


def check_pipeline_stages(cursor):
    cursor.execute(
        """
        SELECT stage_key
        FROM pipeline_stages;
        """
    )

    actual_stages = {
        row[0] for row in cursor.fetchall()
    }

    missing_stages = EXPECTED_STAGES - actual_stages

    passed = len(missing_stages) == 0

    print(
        "PASS: All 7 pipeline stages exist."
        if passed
        else f"FAIL: Missing stages: {missing_stages}"
    )

    return passed


def check_foreign_keys(cursor):
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.table_constraints
        WHERE table_schema = 'public'
          AND constraint_type = 'FOREIGN KEY';
        """
    )

    count = cursor.fetchone()[0]

    passed = count >= 7

    print(
        f"{'PASS' if passed else 'FAIL'}: "
        f"{count} foreign key constraints found."
    )

    return passed


def check_unique_email_index(cursor):
    cursor.execute(
        """
        SELECT EXISTS (
            SELECT 1
            FROM pg_indexes
            WHERE schemaname = 'public'
              AND tablename = 'contacts'
              AND indexdef ILIKE '%UNIQUE%'
              AND indexdef ILIKE '%email%'
        );
        """
    )

    passed = cursor.fetchone()[0]

    print(
        "PASS: Unique email index exists."
        if passed
        else "FAIL: Unique email index not found."
    )

    return passed


def check_sample_lead(cursor):
    cursor.execute(
        """
        SELECT EXISTS (
            SELECT 1
            FROM leads l
            JOIN contacts c
                ON l.contact_id = c.contact_id
            JOIN organizations o
                ON l.organization_id = o.organization_id
            JOIN pipeline_stages p
                ON l.stage_id = p.stage_id
            WHERE LOWER(c.email) = LOWER(%s)
              AND o.organization_name = %s
        );
        """,
        (
            "ayesha@example.com",
            "Ayesha Fashion Store"
        )
    )

    passed = cursor.fetchone()[0]

    print(
        "PASS: Sample CRM record and relationships verified."
        if passed
        else "FAIL: Sample CRM record not found."
    )

    return passed


def check_budget_values(cursor):
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM leads
        WHERE budget_min < 0
           OR budget_max < 0
           OR budget_min > budget_max;
        """
    )

    invalid_count = cursor.fetchone()[0]

    passed = invalid_count == 0

    print(
        "PASS: All lead budgets are valid."
        if passed
        else f"FAIL: {invalid_count} invalid budgets found."
    )

    return passed


def main():
    connection = None

    try:
        connection = get_connection()

        print("\n--- SMARTLEAD AI DATABASE HEALTH CHECK ---\n")

        with connection.cursor() as cursor:

            results = [
                check_tables(cursor),
                check_pipeline_stages(cursor),
                check_foreign_keys(cursor),
                check_unique_email_index(cursor),
                check_sample_lead(cursor),
                check_budget_values(cursor)
            ]

        passed = sum(results)
        total = len(results)

        print("\n--- FINAL REPORT ---")
        print(f"Passed: {passed}/{total}")

        if passed == total:
            print("DATABASE STATUS: HEALTHY")
        else:
            print("DATABASE STATUS: NEEDS ATTENTION")

    except Exception as error:
        print("\nDATABASE CHECK FAILED:")
        print(error)

    finally:
        if connection is not None:
            connection.close()
            print("\nDatabase connection closed.")


if __name__ == "__main__":
    main()
