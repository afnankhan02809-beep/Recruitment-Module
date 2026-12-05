from fastapi import FastAPI, HTTPException, status
from typing import List
from modules.recruitment.api.schemas import JobCreate, JobResponse, StatusUpdateRequest
from modules.recruitment.api.state_machine import ApplicationStatus, can_transition

app = FastAPI(
    title="Recruitment Module API",
    version="1.0.0",
    description="Solo Edition Core Feature 1 API"
)

# In-memory fake storage for early testing
fake_jobs_db = []

@app.get("/health")
def health_check():
    return {"status": "ok", "module": "recruitment", "fake_mode": True}

@app.get("/api/v1/recruitment/jobs", response_model=List[dict])
def list_jobs():
    """List all jobs (Stub)"""
    return fake_jobs_db

@app.post("/api/v1/recruitment/jobs", status_code=status.HTTP_201_CREATED)
def create_job(job: JobCreate):
    """Create a new job draft"""
    job_data = job.dict()
    job_data["id"] = "job-" + str(len(fake_jobs_db) + 1)
    job_data["tenant_id"] = "tenant-solo"
    job_data["status"] = "draft"
    fake_jobs_db.append(job_data)
    return job_data

@app.patch("/api/v1/recruitment/applications/{application_id}/status")
def update_application_status(application_id: str, payload: StatusUpdateRequest):
    """
    Transitions application status using the can_transition state machine rule.
    """
    # Example starting state for testing stub
    current_status = ApplicationStatus.NEW
    
    try:
        target_status = ApplicationStatus(payload.new_status)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status: {payload.new_status}"
        )

    # State machine check
    is_allowed = can_transition(current_status, target_status, payload.actor)
    if not is_allowed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Transition from {current_status} to {target_status} by {payload.actor} is forbidden."
        )

    return {
        "application_id": application_id,
        "previous_status": current_status,
        "current_status": target_status,
        "updated_by": payload.actor
    }
