from sqlalchemy.orm import Session
from modules.recruitment.api import models, schemas
from modules.recruitment.api.docuverify import compute_file_hash, is_duplicate_application, calculate_quick_match
from modules.recruitment.api.state_machine import ApplicationStatus

def submit_application(
    db: Session,
    job_id: str,
    payload: schemas.ApplicationCreate,
    tenant_id: str = "tenant-solo"
):
    # 1. Job exist hone ka check
    job = db.query(models.Job).filter(models.Job.id == job_id, models.Job.tenant_id == tenant_id).first()
    if not job:
        return None, "Job not found"

    # 2. CV ka hash nikalna
    file_bytes = payload.cv_text.encode("utf-8")
    file_hash = compute_file_hash(file_bytes)

    # 3. Duplicate check
    is_dup = is_duplicate_application(db, job_id, file_hash, payload.email, tenant_id)

    # 4. Candidate create ya fetch karna
    candidate = db.query(models.Candidate).filter(
        models.Candidate.email == payload.email, 
        models.Candidate.tenant_id == tenant_id
    ).first()

    if not candidate:
        candidate = models.Candidate(
            tenant_id=tenant_id,
            full_name=payload.full_name,
            email=payload.email,
            file_hash=file_hash,
            raw_cv_path="in-memory-cv"
        )
        db.add(candidate)
        db.commit()
        db.refresh(candidate)

    # 5. Quick Match Score nikalna
    required_skills = job.required_skills or []
    match_score = calculate_quick_match(payload.skills, required_skills)

    # Rule: Agar duplicate ho to DUPLICATE status, warna PARSED
    initial_status = ApplicationStatus.DUPLICATE.value if is_dup else ApplicationStatus.PARSED.value

    # 6. Application save karna
    application = models.Application(
        tenant_id=tenant_id,
        job_id=job.id,
        candidate_id=candidate.id,
        status=initial_status,
        quick_match_score=match_score
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    return application, None
