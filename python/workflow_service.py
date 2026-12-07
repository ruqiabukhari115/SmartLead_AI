
from python.db import get_connection

def start_workflow(workflow_name, input_reference=None):

    if not workflow_name or not workflow_name.strip():
        raise ValueError("Workflow name is required.")

    workflow_name = workflow_name.strip()

    if input_reference is not None:
        input_reference = str(input_reference)

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO workflow_runs (
                    workflow_name,
                    execution_status,
                    input_reference
                )
                VALUES (%s, 'running', %s)

                ON CONFLICT (workflow_name, input_reference)
                WHERE execution_status = 'running'
                DO NOTHING

                RETURNING run_id;
                """,
                (workflow_name, input_reference)
            )

            result = cursor.fetchone()

            if result:
                return {
                    "run_id": result[0],
                    "workflow_name": workflow_name,
                    "execution_status": "running",
                    "already_running": False
                }

            cursor.execute(
                """
                SELECT run_id
                FROM workflow_runs
                WHERE workflow_name = %s
                  AND input_reference IS NOT DISTINCT FROM %s
                  AND execution_status = 'running'
                LIMIT 1;
                """,
                (workflow_name, input_reference)
            )

            existing = cursor.fetchone()

            if existing is None:
                raise RuntimeError(
                    "Unable to retrieve existing workflow."
                )

            return {
                "run_id": existing[0],
                "workflow_name": workflow_name,
                "execution_status": "running",
                "already_running": True
            }


def complete_workflow(run_id):
    """
    Mark a running workflow as successful.
    """

    if run_id <= 0:
        raise ValueError("Run ID must be positive.")

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE workflow_runs
                SET
                    execution_status = 'success',
                    finished_at = NOW(),
                    error_message = NULL
                WHERE run_id = %s
                  AND execution_status = 'running'
                RETURNING run_id;
                """,
                (run_id,)
            )

            result = cursor.fetchone()

            if result is None:
                raise ValueError(
                    "Workflow run not found or is no longer running."
                )

    return {
        "run_id": run_id,
        "execution_status": "success"
    }


def fail_workflow(run_id, error_message):
    """
    Mark a running workflow as failed and record the error.
    """

    if run_id <= 0:
        raise ValueError("Run ID must be positive.")

    if not error_message or not str(error_message).strip():
        raise ValueError("Error message is required.")

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE workflow_runs
                SET
                    execution_status = 'failed',
                    error_message = %s,
                    finished_at = NOW()
                WHERE run_id = %s
                  AND execution_status = 'running'
                RETURNING run_id;
                """,
                (str(error_message).strip(), run_id)
            )

            result = cursor.fetchone()

            if result is None:
                raise ValueError(
                    "Workflow run not found or is no longer running."
                )

    return {
        "run_id": run_id,
        "execution_status": "failed"
    }
def check_workflow_running(workflow_name, input_reference=None):

    if not workflow_name or not workflow_name.strip():
        raise ValueError("Workflow name is required.")

    if input_reference is not None:
        input_reference = str(input_reference)

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT run_id
                FROM workflow_runs
                WHERE workflow_name = %s
                  AND input_reference IS NOT DISTINCT FROM %s
                  AND execution_status = 'running'
                ORDER BY started_at DESC
                LIMIT 1;
                """,
                (workflow_name.strip(), input_reference)
            )

            result = cursor.fetchone()

    if result:
        return {
            "is_running": True,
            "run_id": result[0]
        }

    return {
        "is_running": False,
        "run_id": None
    }