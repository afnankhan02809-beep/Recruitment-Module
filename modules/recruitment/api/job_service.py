from sqlalchemy.orm import Session
from modules.recruitment.api import models, schemas

def create_job(db: Session, job: schemas.JobCreate, tenant_id: str = "tenant-solo") -> models.Job:
    db_job = models.Job(
        tenant_id=tenant_id,
        title=job.title,
        department=job.department,
        location=job.location,
        employment_type=job.employment_type,
        description=job.description,
        required_skills=job.required_skills,
        experience_range=job.experience_range,
        requires_code_test=job.requires_code_test,
        rubric=job.rubric or {},
        status="open"
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job

def get_jobs(db: Session, tenant_id: str = "tenant-solo"):
    return db.query(models.Job).filter(models.Job.tenant_id == tenant_id).all()

def get_job_by_id(db: Session, job_id: str, tenant_id: str = "tenant-solo"):
    return db.query(models.Job).filter(models.Job.id == job_id, models.Job.tenant_id == tenant_id).first()
