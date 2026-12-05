from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, Any
from modules.recruitment.api import models, schemas
from modules.recruitment.api.state_machine import ApplicationStatus

def schedule_screening(db: Session, application_id: str, tenant_id: str = "tenant-solo"):
    application = db.query(models.Application).filter(
        models.Application.id == application_id,
        models.Application.tenant_id == tenant_id
    ).first()
    if not application:
        return None, "Application not found"

    interview = models.Interview(
        tenant_id=tenant_id,
        application_id=application.id,
        scheduled_slot=datetime.utcnow(),
        status="SCHEDULED",
        transcript=[]
    )
    # Correct enum attribute: SCREENING_INVITED
    application.status = ApplicationStatus.SCREENING_INVITED.value
    db.add(interview)
    db.commit()
    db.refresh(interview)
    return interview, None

def evaluate_and_create_scorecard(
    db: Session,
    interview_id: str,
    payload: schemas.ScorecardCreate,
    tenant_id: str = "tenant-solo"
):
    interview = db.query(models.Interview).filter(
        models.Interview.id == interview_id,
        models.Interview.tenant_id == tenant_id
    ).first()
    if not interview:
        return None, "Interview not found"

    application = db.query(models.Application).filter(
        models.Application.id == interview.application_id,
        models.Application.tenant_id == tenant_id
    ).first()
    if not application:
        return None, "Associated application not found"

    scores = list(payload.criteria_scores.values())
    overall_score = round(sum(scores) / len(scores), 2) if scores else 0.0

    recommendation = "ADVANCE" if overall_score >= 70.0 and not payload.flags else "REJECT"

    scorecard = models.Scorecard(
        tenant_id=tenant_id,
        application_id=application.id,
        criteria=[{"name": k, "score": v} for k, v in payload.criteria_scores.items()],
        strengths=payload.strengths,
        concerns=payload.concerns,
        flags=payload.flags,
        recommendation=recommendation,
        overall_score=overall_score
    )

    interview.status = "COMPLETED"
    application.status = ApplicationStatus.SCREENED.value

    db.add(scorecard)
    db.commit()
    db.refresh(scorecard)
    return scorecard, None
