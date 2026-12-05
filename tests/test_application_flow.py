from fastapi.testclient import TestClient
from modules.recruitment.api.main import app

client = TestClient(app)

def test_full_job_and_application_flow():
    # 1. Job create karein
    job_payload = {
        "title": "Backend Python Developer",
        "department": "Engineering",
        "location": "Remote",
        "employment_type": "Full-Time",
        "description": "Looking for FastAPI and SQL developer",
        "required_skills": ["python", "fastapi", "sql"]
    }
    job_res = client.post("/api/v1/recruitment/jobs", json=job_payload)
    assert job_res.status_code == 201
    job_id = job_res.json()["id"]

    # 2. Pehla Candidate apply kare (2/3 skills match = 66.67%)
    app_payload = {
        "full_name": "Afnan Khan",
        "email": "afnan@example.com",
        "cv_text": "Experienced Python and FastAPI backend developer",
        "skills": ["python", "fastapi"]
    }
    res1 = client.post(f"/api/v1/recruitment/jobs/{job_id}/apply", json=app_payload)
    assert res1.status_code == 201
    data1 = res1.json()
    assert data1["status"] == "PARSED"
    assert data1["quick_match_score"] == 66.67

    # 3. Duplicate application check (Same email apply kare to DUPLICATE status miley)
    res2 = client.post(f"/api/v1/recruitment/jobs/{job_id}/apply", json=app_payload)
    assert res2.status_code == 201
    data2 = res2.json()
    assert data2["status"] == "DUPLICATE"
