from pydantic import BaseModel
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

# Candidate Application Submission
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

# HR Screener Schemas
class InterviewResponse(BaseModel):
    id: str
    application_id: str
    status: str
    transcript: List[Dict[str, str]] = []
    created_at: datetime
    class Config:
        from_attributes = True

class ScorecardCreate(BaseModel):
    criteria_scores: Dict[str, float]
    strengths: List[str] = []
    concerns: List[str] = []
    flags: List[str] = []

class ScorecardResponse(BaseModel):
    id: str
    application_id: str
    overall_score: float
    recommendation: str
    strengths: List[str]
    concerns: List[str]
    flags: List[str]
    created_at: datetime
    class Config:
        from_attributes = True

# Code Test Schemas
class CodeTestSubmit(BaseModel):
    submission_code: str

class CodeTestResponse(BaseModel):
    id: str
    application_id: str
    task_id: str
    score: float
    status: str
    created_at: datetime
    class Config:
        from_attributes = True

# Application Status Change
class StatusUpdateRequest(BaseModel):
    new_status: str
    actor: str
