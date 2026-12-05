import pytest
from modules.recruitment.api.docuverify import compute_file_hash, calculate_quick_match

def test_file_hash_consistency():
    cv_content = b"Candidate Resume Details: Python, FastAPI, SQL"
    hash1 = compute_file_hash(cv_content)
    hash2 = compute_file_hash(cv_content)
    assert hash1 == hash2
    assert len(hash1) == 64

def test_quick_match_full():
    candidate_skills = ["Python", "FastAPI", "SQL", "Docker"]
    required_skills = ["python", "fastapi"]
    score = calculate_quick_match(candidate_skills, required_skills)
    assert score == 100.0

def test_quick_match_partial():
    candidate_skills = ["Python", "HTML"]
    required_skills = ["Python", "FastAPI", "Docker", "SQL"]
    score = calculate_quick_match(candidate_skills, required_skills)
    assert score == 25.0

def test_quick_match_empty_requirements():
    candidate_skills = ["Python"]
    required_skills = []
    score = calculate_quick_match(candidate_skills, required_skills)
    assert score == 100.0
