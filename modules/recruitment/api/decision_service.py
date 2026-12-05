import uuid
from sqlalchemy.orm import Session
from modules.recruitment.api import models
from modules.recruitment.api.state_machine import ApplicationStatus

def shortlist_candidate(db: Session, application_id: str, tenant_id: str = "tenant-solo"):
    application = db.query(models.Application).filter(
        models.Application.id == application_id,
        models.Application.tenant_id == tenant_id
    ).first()
    if not application:
        return None, "Application not found"

    application.status = ApplicationStatus.SHORTLISTED.value
    db.commit()
    db.refresh(application)
    return application, None

def send_offer(db: Session, application_id: str, tenant_id: str = "tenant-solo"):
    application = db.query(models.Application).filter(
        models.Application.id == application_id,
        models.Application.tenant_id == tenant_id
    ).first()
    if not application:
        return None, "Application not found"

    application.status = ApplicationStatus.OFFER_SENT.value
    db.commit()
    db.refresh(application)
    return application, None

def hire_candidate(db: Session, application_id: str, tenant_id: str = "tenant-solo"):
    application = db.query(models.Application).filter(
        models.Application.id == application_id,
        models.Application.tenant_id == tenant_id
    ).first()
    if not application:
        return None, "Application not found"

    # 1. Generate Employee ID & Update Status
    emp_code = f"EMP-{uuid.uuid4().hex[:8].upper()}"
    application.status = ApplicationStatus.HIRED.value
    application.employee_id = emp_code

    # 2. Outbox Event emit karna (Transactional Outbox Pattern)
    outbox_event = models.RecOutbox(
        tenant_id=tenant_id,
        event_type="recruitment.candidate.hired",
        payload={
            "application_id": application.id,
            "candidate_id": application.candidate_id,
            "job_id": application.job_id,
            "employee_id": emp_code
        },
        status="PENDING"
    )
    db.add(outbox_event)
    db.commit()
    db.refresh(application)

    return {
        "application_id": application.id,
        "status": application.status,
        "employee_id": application.employee_id,
        "outbox_event_id": outbox_event.id
    }, None
