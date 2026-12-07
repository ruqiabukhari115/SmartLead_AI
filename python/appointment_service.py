
from datetime import datetime, timezone

from python.db import get_connection


def create_appointment(
    lead_id,
    appointment_start,
    appointment_end,
    meeting_notes=None
):
    """
    Create an appointment for an existing lead.

    Prevent overlapping requested or confirmed appointments
    for the same lead.
    """

    # STEP 1: Validate appointment times.
    if (
        appointment_start.tzinfo is None
        or appointment_start.utcoffset() is None
        or appointment_end.tzinfo is None
        or appointment_end.utcoffset() is None
    ):
        raise ValueError(
            "Appointment times must include a timezone."
        )

    if appointment_start >= appointment_end:
        raise ValueError(
            "Appointment end must be after appointment start."
        )

    if appointment_start <= datetime.now(timezone.utc):
        raise ValueError(
            "Appointment cannot be scheduled in the past."
        )

    # STEP 2: Validate meeting notes.
    if meeting_notes is not None:
        meeting_notes = meeting_notes.strip()

        if not meeting_notes:
            meeting_notes = None

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # STEP 3: Verify and lock the lead.
            cursor.execute(
                """
                SELECT lead_id
                FROM leads
                WHERE lead_id = %s
                FOR UPDATE;
                """,
                (lead_id,)
            )

            lead = cursor.fetchone()

            if not lead:
                raise ValueError(
                    f"Lead with ID {lead_id} was not found."
                )

            # STEP 4: Check for overlapping appointments.
            cursor.execute(
                """
                SELECT appointment_id
                FROM appointments
                WHERE lead_id = %s
                  AND status IN ('requested', 'confirmed')
                  AND appointment_start < %s
                  AND appointment_end > %s
                LIMIT 1;
                """,
                (
                    lead_id,
                    appointment_end,
                    appointment_start
                )
            )

            conflict = cursor.fetchone()

            if conflict:
                raise ValueError(
                    "This lead already has an overlapping "
                    f"active appointment. "
                    f"Existing appointment ID: {conflict[0]}."
                )

            # STEP 5: Save the appointment.
            cursor.execute(
                """
                INSERT INTO appointments (
                    lead_id,
                    appointment_start,
                    appointment_end,
                    status,
                    meeting_notes
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING
                    appointment_id,
                    lead_id,
                    appointment_start,
                    appointment_end,
                    status;
                """,
                (
                    lead_id,
                    appointment_start,
                    appointment_end,
                    "requested",
                    meeting_notes
                )
            )

            appointment = cursor.fetchone()

            return {
                "appointment_id": appointment[0],
                "lead_id": appointment[1],
                "appointment_start": appointment[2],
                "appointment_end": appointment[3],
                "status": appointment[4]
            }

def update_appointment_status(
    appointment_id,
    new_status,
    changed_by="SmartLead AI"
):
    """
    Update an appointment status using allowed transitions.
    Record the change in the lead activity history.
    """

    allowed_transitions = {
        "requested": ["confirmed", "cancelled"],
        "confirmed": ["completed", "cancelled", "no_show"],
        "completed": [],
        "cancelled": [],
        "no_show": []
    }

    new_status = new_status.strip().lower()
    changed_by = changed_by.strip()

    if new_status not in allowed_transitions:
        raise ValueError("Invalid appointment status.")

    if not changed_by:
        raise ValueError("Changed by cannot be empty.")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # STEP 1: Find and lock the appointment.
            cursor.execute(
                """
                SELECT appointment_id, lead_id, status
                FROM appointments
                WHERE appointment_id = %s
                FOR UPDATE;
                """,
                (appointment_id,)
            )

            appointment = cursor.fetchone()

            if not appointment:
                raise ValueError(
                    f"Appointment {appointment_id} was not found."
                )

            lead_id = appointment[1]
            current_status = appointment[2]

            # STEP 2: Validate the status transition.
            if new_status not in allowed_transitions[current_status]:
                raise ValueError(
                    f"Cannot change appointment status from "
                    f"'{current_status}' to '{new_status}'."
                )

            # STEP 3: Update the appointment.
            cursor.execute(
                """
                UPDATE appointments
                SET status = %s
                WHERE appointment_id = %s;
                """,
                (new_status, appointment_id)
            )

            # STEP 4: Record the status change.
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
                    "Appointment Status Changed",
                    "internal",
                    f"Appointment {appointment_id} status updated",
                    (
                        f"Status changed from {current_status} "
                        f"to {new_status}."
                    ),
                    changed_by
                )
            )

            activity_id = cursor.fetchone()[0]

            return {
                "appointment_id": appointment_id,
                "lead_id": lead_id,
                "previous_status": current_status,
                "new_status": new_status,
                "activity_id": activity_id
            }

def reschedule_appointment(
    appointment_id,
    new_start,
    new_end,
    changed_by="SmartLead AI"
):
    """
    Reschedule an existing requested or confirmed appointment.
    Prevent overlapping appointments for the same lead.
    """

    # STEP 1: Validate the new time range.
    if (
        new_start.tzinfo is None
        or new_start.utcoffset() is None
        or new_end.tzinfo is None
        or new_end.utcoffset() is None
    ):
        raise ValueError(
            "Appointment times must include a timezone."
        )

    if new_start >= new_end:
        raise ValueError(
            "Appointment end must be after appointment start."
        )

    if new_start <= datetime.now(timezone.utc):
        raise ValueError(
            "New appointment time cannot be in the past."
        )

    if not changed_by.strip():
        raise ValueError("Changed by cannot be empty.")

    with get_connection() as connection:
        with connection.cursor() as cursor:

            # STEP 2: Find the lead associated with the appointment.
            cursor.execute(
                """
                SELECT lead_id
                FROM appointments
                WHERE appointment_id = %s;
                """,
                (appointment_id,)
            )

            existing = cursor.fetchone()

            if not existing:
                raise ValueError(
                    f"Appointment {appointment_id} was not found."
                )

            lead_id = existing[0]

            # STEP 3: Lock the lead first.
            cursor.execute(
                """
                SELECT lead_id
                FROM leads
                WHERE lead_id = %s
                FOR UPDATE;
                """,
                (lead_id,)
            )

            if not cursor.fetchone():
                raise ValueError("Associated lead was not found.")

            # STEP 4: Lock and verify the appointment.
            cursor.execute(
                """
                SELECT status
                FROM appointments
                WHERE appointment_id = %s
                  AND lead_id = %s
                FOR UPDATE;
                """,
                (appointment_id, lead_id)
            )

            appointment = cursor.fetchone()

            if not appointment:
                raise ValueError("Appointment was not found.")

            current_status = appointment[0]

            if current_status not in ["requested", "confirmed"]:
                raise ValueError(
                    "Only requested or confirmed appointments "
                    "can be rescheduled."
                )

            # STEP 5: Check for conflicts, excluding this appointment.
            cursor.execute(
                """
                SELECT appointment_id
                FROM appointments
                WHERE lead_id = %s
                  AND appointment_id != %s
                  AND status IN ('requested', 'confirmed')
                  AND appointment_start < %s
                  AND appointment_end > %s
                LIMIT 1;
                """,
                (
                    lead_id,
                    appointment_id,
                    new_end,
                    new_start
                )
            )

            conflict = cursor.fetchone()

            if conflict:
                raise ValueError(
                    "The new time overlaps with another active "
                    f"appointment: {conflict[0]}."
                )

            # STEP 6: Save the new schedule.
            cursor.execute(
                """
                UPDATE appointments
                SET appointment_start = %s,
                    appointment_end = %s
                WHERE appointment_id = %s;
                """,
                (new_start, new_end, appointment_id)
            )

            # STEP 7: Record the rescheduling activity.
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
                    "Appointment Rescheduled",
                    "internal",
                    f"Appointment {appointment_id} rescheduled",
                    (
                        f"New start: {new_start.isoformat()}. "
                        f"New end: {new_end.isoformat()}."
                    ),
                    changed_by
                )
            )

            activity_id = cursor.fetchone()[0]

            return {
                "appointment_id": appointment_id,
                "lead_id": lead_id,
                "appointment_start": new_start,
                "appointment_end": new_end,
                "status": current_status,
                "activity_id": activity_id
            }

def get_appointments(status=None, lead_id=None):
    """
    Retrieve appointments with optional status and lead filters.
    """

    allowed_statuses = [
        "requested",
        "confirmed",
        "completed",
        "cancelled",
        "no_show"
    ]

    if status is not None:
        status = status.strip().lower()

        if status not in allowed_statuses:
            raise ValueError("Invalid appointment status.")

    if lead_id is not None and lead_id <= 0:
        raise ValueError("Lead ID must be positive.")

    query = """
        SELECT
            appointment_id,
            lead_id,
            appointment_start,
            appointment_end,
            status,
            meeting_notes,
            created_at
        FROM appointments
        WHERE 1 = 1
    """

    parameters = []

    if status:
        query += " AND status = %s"
        parameters.append(status)

    if lead_id is not None:
        query += " AND lead_id = %s"
        parameters.append(lead_id)

    query += " ORDER BY appointment_start ASC;"

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, parameters)
            rows = cursor.fetchall()

            return [
                {
                    "appointment_id": row[0],
                    "lead_id": row[1],
                    "appointment_start": row[2],
                    "appointment_end": row[3],
                    "status": row[4],
                    "meeting_notes": row[5],
                    "created_at": row[6]
                }
                for row in rows
            ]
