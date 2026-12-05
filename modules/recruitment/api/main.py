from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List

from modules.recruitment.api.database import get_db
from modules.recruitment.api import schemas, job_service
from modules.recruitment.api.state_machine import ApplicationStatus, can_transition

app = FastAPI(
    title="Recruitment Module API",
    version="1.0.0",
    description="Solo Edition Core Recruitment API"
)

@app.get("/health")
def health_check():
    return {"status": "ok", "module": "recruitment", "fake_mode": False}

@app.get("/api/v1/recruitment/jobs", response_model=List[schemas.JobResponse])
def list_jobs(db: Session = Depends(get_db)):
    """Fetch all jobs from the SQLite database"""
    return job_service.get_jobs(db)

@app.post("/api/v1/recruitment/jobs", response_model=schemas.JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(job: schemas.JobCreate, db: Session = Depends(get_db)):
    """Create a new job in the SQLite database"""
    return job_service.create_job(db, job)

@app.patch("/api/v1/recruitment/applications/{application_id}/status")
def update_application_status(application_id: str, payload: schemas.StatusUpdateRequest):
    """Transitions application status using the can_transition state machine rule"""
    current_status = ApplicationStatus.NEW
    
    try:
        target_status = ApplicationStatus(payload.new_status)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status: {payload.new_status}"
        )

    if not can_transition(current_status, target_status, payload.actor):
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
