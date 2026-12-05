from fastapi.testclient import TestClient
from modules.recruitment.api.main import app

client = TestClient(app)

def test_screening_and_scorecard_evaluation():
    # 1. Job create karein
    job_res = client.post("/api/v1/recruitment/jobs", json={
        "title": "Fullstack AI Engineer",
        "department": "AI",
        "location": "Lahore / Remote",
        "employment_type": "Full-Time",
        "description": "Python, React, LangGraph engineer",
        "required_skills": ["python", "react"]
    })
    job_id = job_res.json()["id"]

    # 2. Candidate apply kare
    app_res = client.post(f"/api/v1/recruitment/jobs/{job_id}/apply", json={
        "full_name": "Hamza Ali",
        "email": "hamza.ali@example.com",
        "cv_text": "Experienced Python and React developer",
        "skills": ["python", "react"]
    })
    application_id = app_res.json()["id"]

    # 3. Screening Schedule karein
    screen_res = client.post(f"/api/v1/recruitment/applications/{application_id}/schedule-screening")
    assert screen_res.status_code == 200
    interview_id = screen_res.json()["id"]
    assert screen_res.json()["status"] == "SCHEDULED"

    # 4. Scorecard generate karein (Average = (80 + 90) / 2 = 85.0 -> ADVANCE)
    scorecard_payload = {
        "criteria_scores": {
            "technical_depth": 80.0,
            "system_design": 90.0
        },
        "strengths": ["Strong FastAPI architecture", "Good problem-solving"],
        "concerns": [],
        "flags": []
    }
    score_res = client.post(f"/api/v1/recruitment/interviews/{interview_id}/scorecard", json=scorecard_payload)
    assert score_res.status_code == 200
    sc_data = score_res.json()
    assert sc_data["overall_score"] == 85.0
    assert sc_data["recommendation"] == "ADVANCE"
