from datetime import datetime, timezone
from python.db import get_connection


def get_stale_workflows(timeout_minutes=30):

    if timeout_minutes <= 0:
        raise ValueError("Timeout must be greater than zero.")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    run_id,
                    workflow_name,
                    input_reference,
                    started_at
                FROM workflow_runs
                WHERE execution_status = 'running'
                  AND started_at < NOW() - (%s * INTERVAL '1 minute')
                ORDER BY started_at ASC;
                """,
                (timeout_minutes,)
            )

            rows = cursor.fetchall()

    return [
        {
            "run_id": row[0],
            "workflow_name": row[1],
            "input_reference": row[2],
            "started_at": row[3]
        }
        for row in rows
    ]
def recover_stale_workflows(timeout_minutes=30):

    if timeout_minutes <= 0:
        raise ValueError("Timeout must be greater than zero.")

    stale_workflows = get_stale_workflows(timeout_minutes)

    recovered = []

    for workflow in stale_workflows:

        run_id = workflow["run_id"]

        error_message = (
            f"Automatically recovered: workflow exceeded "
            f"{timeout_minutes} minutes without completion."
        )

        with get_connection() as connection:
            with connection.cursor() as cursor:

                cursor.execute(
                    """
                    UPDATE workflow_runs
                    SET execution_status = 'failed',
                        error_message = %s,
                        finished_at = NOW()
                    WHERE run_id = %s
                      AND execution_status = 'running'
                      AND started_at < NOW() - (%s * INTERVAL '1 minute')
                    RETURNING run_id;
                    """,
                    (error_message, run_id, timeout_minutes)
                )

                result = cursor.fetchone()

                if result:
                    recovered.append({
                        "run_id": result[0],
                        "execution_status": "failed",
                        "error_message": error_message
                    })

    return recovered