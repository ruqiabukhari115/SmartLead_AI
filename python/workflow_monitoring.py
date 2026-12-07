from python.db import get_connection


def get_workflow_history(limit=50, status=None):

    if limit < 1 or limit > 500:
        raise ValueError("Limit must be between 1 and 500.")

    allowed_statuses = ["running", "success", "failed"]

    if status is not None:
        status = status.strip().lower()

        if status not in allowed_statuses:
            raise ValueError("Invalid workflow status.")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            if status:
                cursor.execute(
                    """
                    SELECT
                        run_id,
                        workflow_name,
                        execution_status,
                        input_reference,
                        error_message,
                        started_at,
                        finished_at
                    FROM workflow_runs
                    WHERE execution_status = %s
                    ORDER BY started_at DESC
                    LIMIT %s;
                    """,
                    (status, limit)
                )
            else:
                cursor.execute(
                    """
                    SELECT
                        run_id,
                        workflow_name,
                        execution_status,
                        input_reference,
                        error_message,
                        started_at,
                        finished_at
                    FROM workflow_runs
                    ORDER BY started_at DESC
                    LIMIT %s;
                    """,
                    (limit,)
                )

            rows = cursor.fetchall()

    return [
        {
            "run_id": row[0],
            "workflow_name": row[1],
            "execution_status": row[2],
            "input_reference": row[3],
            "error_message": row[4],
            "started_at": row[5],
            "finished_at": row[6]
        }
        for row in rows
    ]


def get_workflow_statistics():

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    COUNT(*) AS total_runs,
                    COUNT(*) FILTER (
                        WHERE execution_status = 'success'
                    ) AS successful_runs,
                    COUNT(*) FILTER (
                        WHERE execution_status = 'failed'
                    ) AS failed_runs,
                    COUNT(*) FILTER (
                        WHERE execution_status = 'running'
                    ) AS running_runs
                FROM workflow_runs;
                """
            )

            row = cursor.fetchone()

    return {
        "total_runs": row[0],
        "successful_runs": row[1],
        "failed_runs": row[2],
        "running_runs": row[3]
    }