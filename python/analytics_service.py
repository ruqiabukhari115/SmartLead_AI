
from python.db import get_connection


def fetch_all_as_dict(cursor):
    """Convert database rows into dictionaries."""

    columns = [column[0] for column in cursor.description]

    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]


def get_overview():
    """Return the main CRM dashboard statistics."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    COUNT(*) AS total_leads,

                    COUNT(*) FILTER (
                        WHERE qualification_score IS NOT NULL
                    ) AS qualified_leads,

                    COUNT(*) FILTER (
                        WHERE qualification_score IS NULL
                    ) AS unqualified_leads,

                    ROUND(
                        AVG(qualification_score)::numeric,
                        2
                    ) AS average_qualification_score,

                    COUNT(*) FILTER (
                        WHERE ps.is_won = TRUE
                    ) AS won_leads,

                    COUNT(*) FILTER (
                        WHERE ps.is_closed = TRUE
                          AND ps.is_won = FALSE
                    ) AS lost_leads

                FROM leads l
                JOIN pipeline_stages ps
                    ON l.stage_id = ps.stage_id;
                """
            )

            result = fetch_all_as_dict(cursor)[0]

            cursor.execute(
                """
                SELECT
                    COUNT(*) AS total_workflows,

                    COUNT(*) FILTER (
                        WHERE execution_status = 'success'
                    ) AS successful_workflows,

                    COUNT(*) FILTER (
                        WHERE execution_status = 'failed'
                    ) AS failed_workflows,

                    COUNT(*) FILTER (
                        WHERE execution_status = 'running'
                    ) AS running_workflows

                FROM workflow_runs;
                """
            )

            workflow_stats = fetch_all_as_dict(cursor)[0]

    return {
        "leads": result,
        "workflows": workflow_stats
    }


def get_pipeline_report():
    """Count leads in every pipeline stage."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    ps.stage_key,
                    ps.stage_name,
                    ps.sort_order,
                    COUNT(l.lead_id) AS total_leads

                FROM pipeline_stages ps

                LEFT JOIN leads l
                    ON ps.stage_id = l.stage_id

                GROUP BY
                    ps.stage_id,
                    ps.stage_key,
                    ps.stage_name,
                    ps.sort_order

                ORDER BY ps.sort_order;
                """
            )

            return fetch_all_as_dict(cursor)



def get_qualification_report():
    """Group leads by their AI qualification scores."""
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    category,
                    COUNT(*) AS total_leads
                FROM (
                    SELECT
                        CASE
                            WHEN qualification_score >= 70
                                THEN 'High'
                            WHEN qualification_score >= 40
                                THEN 'Medium'
                            WHEN qualification_score IS NOT NULL
                                THEN 'Low'
                            ELSE 'Not Qualified'
                        END AS category
                    FROM leads
                ) AS qualification_categories
                GROUP BY category
                ORDER BY
                    CASE category
                        WHEN 'High' THEN 1
                        WHEN 'Medium' THEN 2
                        WHEN 'Low' THEN 3
                        ELSE 4
                    END;
                """
            )
            return fetch_all_as_dict(cursor)



def get_assignment_report():
    """Show how leads are distributed among sales users."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    su.user_id,
                    su.full_name,
                    su.is_active,
                    COUNT(l.lead_id) AS assigned_leads

                FROM sales_users su

                LEFT JOIN leads l
                    ON su.user_id = l.assigned_to

                GROUP BY
                    su.user_id,
                    su.full_name,
                    su.is_active

                ORDER BY assigned_leads DESC, su.full_name;
                """
            )

            return fetch_all_as_dict(cursor)


def get_followup_report():
    """Report follow-up tasks by their current status."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    status,
                    COUNT(*) AS total_tasks

                FROM follow_up_tasks

                GROUP BY status

                ORDER BY status;
                """
            )

            return fetch_all_as_dict(cursor)


def get_appointment_report():
    """Report appointments by their current status."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    status,
                    COUNT(*) AS total_appointments

                FROM appointments

                GROUP BY status

                ORDER BY status;
                """
            )

            return fetch_all_as_dict(cursor)


def get_workflow_report():
    """Report automation workflow execution outcomes."""

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    execution_status,
                    COUNT(*) AS total_runs

                FROM workflow_runs

                GROUP BY execution_status

                ORDER BY execution_status;
                """
            )

            return fetch_all_as_dict(cursor)
