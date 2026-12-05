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

# Candidate & CV Extraction Schema
class CandidateExtract(BaseModel):
    full_name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    links: List[str] = []
    summary: Optional[str] = None
    skills: List[Dict[str, Any]] = []
    education: List[Dict[str, Any]] = []
    experience: List[Dict[str, Any]] = []
    languages: List[str] = []
    field_confidence: Dict[str, float] = {}
    source_notes: List[str] = []

# Application Status Change
class StatusUpdateRequest(BaseModel):
    new_status: str
    actor: str  # 'system', 'candidate', 'hr', 'owner'
