from pathlib import Path
from fastapi.staticfiles import StaticFiles
from python.analytics_service import (
    get_overview,
    get_pipeline_report,
    get_qualification_report,
    get_assignment_report,
    get_followup_report,
    get_appointment_report,
    get_workflow_report
)
from python.workflow_recovery import recover_stale_workflows
from python.workflow_monitoring import (
    get_workflow_history,
    get_workflow_statistics
)
from python.workflow_service import (
    start_workflow,
    complete_workflow,
    fail_workflow
)
from python.followup_service import create_personalized_followup_task
from python.db import get_connection
from python.appointment_service import (
    create_appointment,
    update_appointment_status,
    reschedule_appointment,
    get_appointments
)

from python.appointment_schemas import (
    AppointmentCreate,
    AppointmentStatusUpdate,
    AppointmentReschedule
)
from fastapi import Query
from python.followup_management import cancel_followups_for_conversion
from python.followup_management import (
    get_followup_tasks,
    record_lead_response
)

from python.approval_service import review_followup_task
from python.followup_schemas import (
    FollowupApprovalRequest,
    LeadResponseRequest,
    FollowupCreateRequest
)
from python.lead_service import create_lead
from python.distribution_service import auto_assign_lead
from python.assignment_service import assign_lead
from python.assignment_schemas import LeadAssignmentRequest
from pipeline_service import update_lead_stage
from pipeline_schemas import PipelineStageUpdate
from qualification_service import qualify_and_save_lead
from fastapi import FastAPI, HTTPException

from schemas import LeadCreate



app = FastAPI(
    title="SmartLead AI API",
    description="Lead capture API for SmartLead AI CRM",
    version="1.0.0"
)
app.mount(
    "/dashboard",
    StaticFiles(
        directory=Path(__file__).resolve().parent.parent / "frontend",
        html=True
    ),
    name="dashboard"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to SmartLead AI API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SmartLead AI"
    }


@app.post("/leads", status_code=201)
def capture_lead(lead: LeadCreate):

    workflow = start_workflow(
        workflow_name="Lead Creation",
        input_reference="New lead request"
    )

    try:
        saved_lead = create_lead(lead)

        complete_workflow(workflow["run_id"])

        return {
            "status": "success",
            "message": "Lead successfully saved in PostgreSQL.",
            "data": saved_lead
        }

    except ValueError as error:
        fail_workflow(workflow["run_id"], str(error))
        raise HTTPException(status_code=409, detail=str(error))

    except Exception as error:
        try:
            fail_workflow(workflow["run_id"], str(error))
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="An unexpected database error occurred."
        )


@app.post("/leads/{lead_id}/qualify")
def qualify_existing_lead(lead_id: int):

    workflow = start_workflow(
        workflow_name="AI Lead Qualification",
        input_reference=f"Lead ID {lead_id}"
    )

    # Prevent duplicate execution if this workflow is
    # already running for the same lead.
    if workflow["already_running"]:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "AI qualification is already running for this lead.",
                "run_id": workflow["run_id"]
            }
        )

    try:
        result = qualify_and_save_lead(lead_id)

        complete_workflow(workflow["run_id"])

        return {
            "status": "success",
            "message": "Lead successfully qualified by AI.",
            "data": result
        }

    except ValueError as error:
        try:
            fail_workflow(workflow["run_id"], str(error))
        except Exception:
            pass

        message = str(error)

        if "was not found" in message:
            raise HTTPException(status_code=404, detail=message)

        raise HTTPException(status_code=422, detail=message)

    except Exception:
        try:
            fail_workflow(
                workflow["run_id"],
                "AI qualification failed."
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=502,
            detail="AI qualification failed. Please try again."
        )

@app.patch("/leads/{lead_id}/stage")
def change_pipeline_stage(
    lead_id: int,
    request: PipelineStageUpdate
):
    try:
        result = update_lead_stage(
            lead_id=lead_id,
            new_stage_key=request.stage_key
        )
        if request.stage_key == "won":
            cancel_followups_for_conversion(lead_id)
        return {
            "status": "success",
            "message": "Pipeline stage updated successfully.",
            "data": result
        }

    except ValueError as error:
        message = str(error)

        if "was not found" in message:
            raise HTTPException(
                status_code=404,
                detail=message
            )

        raise HTTPException(
            status_code=409,
            detail=message
        )

@app.post("/leads/{lead_id}/assign")
def assign_lead_to_sales_user(
    lead_id: int,
    request: LeadAssignmentRequest
):
    try:
        result = assign_lead(
            lead_id=lead_id,
            user_id=request.user_id
        )

        return {
            "status": "success",
            "message": "Lead assigned successfully.",
            "data": result
        }

    except ValueError as error:
        message = str(error)

        if "was not found" in message:
            raise HTTPException(status_code=404, detail=message)

        raise HTTPException(status_code=409, detail=message)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Lead assignment failed. Please try again."
        )

@app.post("/leads/auto-assigned")
def create_and_auto_assign_lead(request: LeadCreate):

    # STEP 1: Create the lead.
    try:
        lead_result = create_lead(request)

    except ValueError as error:
        message = str(error)

        if "Duplicate inquiry" in message:
            raise HTTPException(status_code=409, detail=message)

        raise HTTPException(status_code=422, detail=message)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Lead creation failed."
        )

    # STEP 2: Automatically assign the lead.
    try:
        assignment_result = auto_assign_lead(
            lead_id=lead_result["lead_id"],
            organization_id=lead_result["organization_id"]
        )

        return {
            "status": "success",
            "message": "Lead created and automatically assigned.",
            "lead": lead_result,
            "assignment": assignment_result
        }

    except Exception:
        # The lead has already been saved.
        # Do not pretend the entire operation failed.
        return {
            "status": "partial_success",
            "message": (
                "Lead created successfully, "
                "but automatic assignment is pending."
            ),
            "lead": lead_result,
            "assignment": {
                "status": "pending",
                "message": "Assignment could not be completed."
            }
        }

@app.post("/leads/{lead_id}/followups", status_code=201)
def create_followup(
    lead_id: int,
    request: FollowupCreateRequest
):

    if lead_id <= 0:
        raise HTTPException(
            status_code=422,
            detail="Lead ID must be positive."
        )

    workflow = start_workflow(
        workflow_name="Personalized Follow-up Creation",
        input_reference=f"Lead ID {lead_id}"
    )

    try:
        result = create_personalized_followup_task(
            lead_id=lead_id,
            channel=request.channel,
            delay_days=request.delay_days
        )

        complete_workflow(workflow["run_id"])

        return result

    except ValueError as error:
        try:
            fail_workflow(workflow["run_id"], str(error))
        except Exception:
            pass

        message = str(error)

        if "not found" in message.lower():
            raise HTTPException(status_code=404, detail=message)

        raise HTTPException(status_code=422, detail=message)

    except Exception:
        try:
            fail_workflow(
                workflow["run_id"],
                "Unexpected follow-up creation error."
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="Follow-up creation failed."
        )

@app.get("/followups")
def list_followups(
    status: str | None = Query(default=None),
    lead_id: int | None = Query(default=None, gt=0)
):
    try:
        tasks = get_followup_tasks(
            status=status,
            lead_id=lead_id
        )

        return {
            "total": len(tasks),
            "tasks": tasks
        }

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )



@app.post("/followups/{task_id}/review")
def review_followup(
    task_id: int,
    request: FollowupApprovalRequest
):

    if task_id <= 0:
        raise HTTPException(
            status_code=422,
            detail="Task ID must be positive."
        )

    workflow = start_workflow(
        workflow_name="Follow-up Human Review",
        input_reference=f"Task ID {task_id}"
    )

    try:
        result = review_followup_task(
            task_id=task_id,
            decision=request.decision,
            reviewed_by=request.reviewed_by
        )

        complete_workflow(workflow["run_id"])

        return result

    except ValueError as error:
        try:
            fail_workflow(workflow["run_id"], str(error))
        except Exception:
            pass

        raise HTTPException(status_code=409, detail=str(error))

    except Exception:
        try:
            fail_workflow(
                workflow["run_id"],
                "Unexpected follow-up review error."
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="Follow-up review failed."
        )

@app.post("/leads/{lead_id}/responses")
def capture_lead_response(
    lead_id: int,
    request: LeadResponseRequest
):
    if lead_id <= 0:
        raise HTTPException(
            status_code=422,
            detail="Lead ID must be positive."
        )

    try:
        return record_lead_response(
            lead_id=lead_id,
            channel=request.channel,
            response_message=request.response_message,
            recorded_by=request.recorded_by
        )

    except ValueError as error:
        message = str(error)

        if "not found" in message.lower():
            raise HTTPException(
                status_code=404,
                detail=message
            )

        raise HTTPException(
            status_code=422,
            detail=message
        )

@app.post("/appointments")
def create_appointment_endpoint(request: AppointmentCreate):

    workflow = start_workflow(
        workflow_name="Appointment Creation",
        input_reference=f"Lead ID {request.lead_id}"
    )

    try:
        result = create_appointment(
            lead_id=request.lead_id,
            appointment_start=request.appointment_start,
            appointment_end=request.appointment_end,
            meeting_notes=request.meeting_notes
        )

        complete_workflow(workflow["run_id"])

        return result

    except ValueError as error:
        try:
            fail_workflow(workflow["run_id"], str(error))
        except Exception:
            pass

        message = str(error)

        if "not found" in message.lower():
            raise HTTPException(status_code=404, detail=message)

        raise HTTPException(status_code=409, detail=message)

    except Exception:
        try:
            fail_workflow(
                workflow["run_id"],
                "Unexpected appointment creation error."
            )
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="Appointment creation failed."
        )


@app.get("/appointments")
def list_appointments(
    status: str | None = Query(default=None),
    lead_id: int | None = Query(default=None, gt=0)
):
    try:
        appointments = get_appointments(
            status=status,
            lead_id=lead_id
        )

        return {
            "total": len(appointments),
            "appointments": appointments
        }

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))



@app.patch("/appointments/{appointment_id}/status")
def change_appointment_status(
    appointment_id: int,
    request: AppointmentStatusUpdate
):
    if appointment_id <= 0:
        raise HTTPException(
            status_code=422,
            detail="Appointment ID must be positive."
        )

    try:
        # STEP 1: Update appointment status.
        result = update_appointment_status(
            appointment_id=appointment_id,
            new_status=request.status,
            changed_by=request.changed_by
        )

        # STEP 2: Only confirmed appointments trigger this integration.
        if request.status.strip().lower() == "confirmed":

            lead_id = result["lead_id"]

            # STEP 3: Find the lead's current pipeline stage.
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        """
                        SELECT ps.stage_key
                        FROM leads l
                        JOIN pipeline_stages ps
                            ON l.stage_id = ps.stage_id
                        WHERE l.lead_id = %s;
                        """,
                        (lead_id,)
                    )

                    stage = cursor.fetchone()

            # STEP 4: Move Contacted leads to Appointment Booked.
            if stage and stage[0] == "contacted":
                try:
                    pipeline_result = update_lead_stage(
                        lead_id=lead_id,
                        new_stage_key="appointment_booked",
                        changed_by="SmartLead AI Appointment Integration"
                    )

                    result["pipeline_update"] = {
                        "status": "success",
                        "result": pipeline_result
                    }

                except Exception as error:
                    result["pipeline_update"] = {
                        "status": "pending",
                        "message": str(error)
                    }

            else:
                result["pipeline_update"] = {
                    "status": "not_required",
                    "message": (
                        "Lead was not in the Contacted stage. "
                        "No automatic pipeline change was made."
                    )
                }

        return result

    except ValueError as error:
        message = str(error)

        if "not found" in message.lower():
            raise HTTPException(
                status_code=404,
                detail=message
            )

        raise HTTPException(
            status_code=409,
            detail=message
        )


@app.patch("/appointments/{appointment_id}/reschedule")
def reschedule_appointment_endpoint(
    appointment_id: int,
    request: AppointmentReschedule
):
    if appointment_id <= 0:
        raise HTTPException(
            status_code=422,
            detail="Appointment ID must be positive."
        )

    try:
        return reschedule_appointment(
            appointment_id=appointment_id,
            new_start=request.new_start,
            new_end=request.new_end,
            changed_by=request.changed_by
        )

    except ValueError as error:
        message = str(error)

        if "not found" in message.lower():
            raise HTTPException(status_code=404, detail=message)

        raise HTTPException(status_code=409, detail=message)
@app.get("/workflows")
def workflow_history(
    limit: int = Query(default=50, ge=1, le=500),
    status: str = Query(default=None)
):
    try:
        return {
            "status": "success",
            "data": get_workflow_history(
                limit=limit,
                status=status
            )
        }

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )
@app.get("/workflows/statistics")
def workflow_statistics():

    try:
        return {
            "status": "success",
            "data": get_workflow_statistics()
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve workflow statistics."
        )
@app.post("/workflows/recover")
def recover_workflows(timeout_minutes: int = 30):

    try:
        recovered = recover_stale_workflows(
            timeout_minutes=timeout_minutes
        )

        return {
            "message": "Workflow recovery completed.",
            "recovered_count": len(recovered),
            "recovered_workflows": recovered
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# ==========================================
# ANALYTICS AND DASHBOARD ENDPOINTS
# ==========================================

@app.get("/analytics/overview")
def analytics_overview():
    """Get overall CRM dashboard statistics."""
    return get_overview()


@app.get("/analytics/pipeline")
def analytics_pipeline():
    """Get lead distribution across pipeline stages."""
    return get_pipeline_report()


@app.get("/analytics/qualification")
def analytics_qualification():
    """Get AI lead qualification statistics."""
    return get_qualification_report()


@app.get("/analytics/assignments")
def analytics_assignments():
    """Get lead assignment statistics."""
    return get_assignment_report()


@app.get("/analytics/followups")
def analytics_followups():
    """Get follow-up task statistics."""
    return get_followup_report()


@app.get("/analytics/appointments")
def analytics_appointments():
    """Get appointment statistics."""
    return get_appointment_report()


@app.get("/analytics/workflows")
def analytics_workflows():
    """Get workflow execution statistics."""
    return get_workflow_report()
