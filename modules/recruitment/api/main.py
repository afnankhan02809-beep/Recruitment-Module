from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.orm import Session
from typing import List

from modules.recruitment.api.database import get_db
from modules.recruitment.api import schemas, job_service, application_service, screener_service, code_test_service, decision_service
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
    return job_service.get_jobs(db)

@app.post("/api/v1/recruitment/jobs", response_model=schemas.JobResponse, status_code=status.HTTP_201_CREATED)
def create_job(job: schemas.JobCreate, db: Session = Depends(get_db)):
    return job_service.create_job(db, job)

@app.post("/api/v1/recruitment/jobs/{job_id}/apply", response_model=schemas.ApplicationResponse, status_code=status.HTTP_201_CREATED)
def apply_to_job(job_id: str, payload: schemas.ApplicationCreate, db: Session = Depends(get_db)):
    application, error = application_service.submit_application(db, job_id, payload)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return application

@app.post("/api/v1/recruitment/applications/{application_id}/schedule-screening", response_model=schemas.InterviewResponse)
def schedule_screening_endpoint(application_id: str, db: Session = Depends(get_db)):
    interview, error = screener_service.schedule_screening(db, application_id)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return interview

@app.post("/api/v1/recruitment/interviews/{interview_id}/scorecard", response_model=schemas.ScorecardResponse)
def evaluate_scorecard_endpoint(interview_id: str, payload: schemas.ScorecardCreate, db: Session = Depends(get_db)):
    scorecard, error = screener_service.evaluate_and_create_scorecard(db, interview_id, payload)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return scorecard

@app.post("/api/v1/recruitment/applications/{application_id}/assign-code-test", response_model=schemas.CodeTestResponse)
def assign_code_test_endpoint(application_id: str, db: Session = Depends(get_db)):
    code_test, error = code_test_service.assign_code_test(db, application_id)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return code_test

@app.post("/api/v1/recruitment/code-tests/{test_id}/submit", response_model=schemas.CodeTestResponse)
def submit_code_test_endpoint(test_id: str, payload: schemas.CodeTestSubmit, db: Session = Depends(get_db)):
    code_test, error = code_test_service.evaluate_submission(db, test_id, payload.submission_code)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return code_test

@app.post("/api/v1/recruitment/applications/{application_id}/shortlist")
def shortlist_endpoint(application_id: str, db: Session = Depends(get_db)):
    res, error = decision_service.shortlist_candidate(db, application_id)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return {"status": res.status, "application_id": res.id}

@app.post("/api/v1/recruitment/applications/{application_id}/offer")
def offer_endpoint(application_id: str, db: Session = Depends(get_db)):
    res, error = decision_service.send_offer(db, application_id)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return {"status": res.status, "application_id": res.id}

@app.post("/api/v1/recruitment/applications/{application_id}/hire")
def hire_endpoint(application_id: str, db: Session = Depends(get_db)):
    res, error = decision_service.hire_candidate(db, application_id)
    if error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=error)
    return res

@app.patch("/api/v1/recruitment/applications/{application_id}/status")
def update_application_status(application_id: str, payload: schemas.StatusUpdateRequest):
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
