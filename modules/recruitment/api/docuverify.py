import hashlib
from typing import List, Set
from sqlalchemy.orm import Session
from modules.recruitment.api import models

def compute_file_hash(file_bytes: bytes) -> str:
    """Computes SHA-256 hash to uniquely identify CV files."""
    return hashlib.sha256(file_bytes).hexdigest()

def is_duplicate_application(db: Session, job_id: str, file_hash: str, email: str, tenant_id: str = "tenant-solo") -> bool:
    """
    Checks if a candidate has already applied to this specific job using 
    either the exact same file hash or matching email address.
    """
    # 1. Check duplicate file hash under the same job
    hash_match = db.query(models.Application).join(models.Candidate).filter(
        models.Application.job_id == job_id,
        models.Candidate.file_hash == file_hash,
        models.Candidate.tenant_id == tenant_id
    ).first()
    if hash_match:
        return True

    # 2. Check duplicate email under the same job
    if email:
        email_match = db.query(models.Application).join(models.Candidate).filter(
            models.Application.job_id == job_id,
            models.Candidate.email == email,
            models.Candidate.tenant_id == tenant_id
        ).first()
        if email_match:
            return True

    return False

def calculate_quick_match(candidate_skills: List[str], required_skills: List[str]) -> float:
    """
    Calculates quick match percentage between candidate skills and job requirements.
    Formula: (matched_skills / total_required_skills) * 100
    """
    if not required_skills:
        return 100.0

    normalized_candidate: Set[str] = {s.strip().lower() for s in candidate_skills if s}
    normalized_required: Set[str] = {s.strip().lower() for s in required_skills if s}

    if not normalized_required:
        return 100.0

    matched = normalized_candidate.intersection(normalized_required)
    match_percentage = (len(matched) / len(normalized_required)) * 100.0
    return round(match_percentage, 2)
