import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

def generate_uuid():
    return str(uuid.uuid4())

class Job(Base):
    __tablename__ = "jobs"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    tenant_id = Column(String(36), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    department = Column(String(100), nullable=False)
    location = Column(String(100), nullable=False)
    employment_type = Column(String(50), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, default=list)
    experience_range = Column(String(50), nullable=True)
    requires_code_test = Column(Boolean, default=False)
    rubric = Column(JSON, default=dict)
    status = Column(String(50), default="draft")
    created_at = Column(DateTime, default=datetime.utcnow)

class Candidate(Base):
    __tablename__ = "candidates"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    tenant_id = Column(String(36), nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), nullable=True, index=True)
    phone = Column(String(50), nullable=True, index=True)
    raw_cv_path = Column(String(500), nullable=True)
    file_hash = Column(String(64), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Application(Base):
    __tablename__ = "applications"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    tenant_id = Column(String(36), nullable=False, index=True)
    job_id = Column(String(36), ForeignKey("jobs.id"), nullable=False)
    candidate_id = Column(String(36), ForeignKey("candidates.id"), nullable=False)
    status = Column(String(50), default="NEW", index=True)
    quick_match_score = Column(Float, default=0.0)
    employee_id = Column(String(36), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Interview(Base):
    __tablename__ = "interviews"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    tenant_id = Column(String(36), nullable=False, index=True)
    application_id = Column(String(36), ForeignKey("applications.id"), nullable=False)
    scheduled_slot = Column(DateTime, nullable=True)
    status = Column(String(50), default="SCHEDULED")
    transcript = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

class Scorecard(Base):
    __tablename__ = "scorecards"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    tenant_id = Column(String(36), nullable=False, index=True)
    application_id = Column(String(36), ForeignKey("applications.id"), nullable=False)
    criteria = Column(JSON, default=list)
    strengths = Column(JSON, default=list)
    concerns = Column(JSON, default=list)
    flags = Column(JSON, default=list)
    recommendation = Column(String(50), nullable=True)
    overall_score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

class CodeTest(Base):
    __tablename__ = "code_tests"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    tenant_id = Column(String(36), nullable=False, index=True)
    application_id = Column(String(36), ForeignKey("applications.id"), nullable=False)
    task_id = Column(String(50), nullable=False)
    submission_code = Column(Text, nullable=True)
    language = Column(String(50), default="python")
    score = Column(Float, default=0.0)
    runtime_ms = Column(Integer, default=0)
    status = Column(String(50), default="ASSIGNED")
    created_at = Column(DateTime, default=datetime.utcnow)

class RecOutbox(Base):
    __tablename__ = "rec_outbox"
    id = Column(String(36), primary_key=True, default=generate_uuid)
    tenant_id = Column(String(36), nullable=False, index=True)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=False)
    status = Column(String(50), default="PENDING")
    created_at = Column(DateTime, default=datetime.utcnow)
