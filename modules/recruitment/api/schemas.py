from pydantic import BaseModel, EmailStr
from typing import List, Optional, Dict, Any
from datetime import datetime

# Job Schemas
class JobCreate(BaseModel):
    title: str
    department: str
    location: str
    employment_type: str
    description: str
    required_skills: List[str] = []
    experience_range: Optional[str] = None
    requires_code_test: bool = False
    rubric: Optional[Dict[str, int]] = None

class JobResponse(JobCreate):
    id: str
    tenant_id: str
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

# Candidate Application Submission Schema
class ApplicationCreate(BaseModel):
    full_name: str
    email: str
    cv_text: str
    skills: List[str] = []

class ApplicationResponse(BaseModel):
    id: str
    job_id: str
    candidate_id: str
    status: str
    quick_match_score: float
    created_at: datetime
    class Config:
        from_attributes = True

# Application Status Change
class StatusUpdateRequest(BaseModel):
    new_status: str
    actor: str  # system, candidate, hr, owner
