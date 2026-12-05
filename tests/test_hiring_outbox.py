from fastapi.testclient import TestClient
from modules.recruitment.api.main import app
from modules.recruitment.api.database import SessionLocal
from modules.recruitment.api.models import RecOutbox

client = TestClient(app)

def test_hiring_and_transactional_outbox_event():
    # 1. Job create karein
    job_res = client.post("/api/v1/recruitment/jobs", json={
        "title": "Lead Software Engineer",
        "department": "Core Tech",
        "location": "Remote",
        "employment_type": "Full-Time",
        "description": "Python, FastAPI, Architecture",
        "required_skills": ["python", "fastapi"]
    })
    job_id = job_res.json()["id"]

    # 2. Candidate apply kare
    app_res = client.post(f"/api/v1/recruitment/jobs/{job_id}/apply", json={
        "full_name": "Usman Tariq",
        "email": "usman.tariq@example.com",
        "cv_text": "Lead Python Engineer experienced in distributed systems",
        "skills": ["python", "fastapi"]
    })
    app_id = app_res.json()["id"]

    # 3. Shortlist candidate
    short_res = client.post(f"/api/v1/recruitment/applications/{app_id}/shortlist")
    assert short_res.status_code == 200
    assert short_res.json()["status"] == "SHORTLISTED"

    # 4. Send Offer
    offer_res = client.post(f"/api/v1/recruitment/applications/{app_id}/offer")
    assert offer_res.status_code == 200
    assert offer_res.json()["status"] == "OFFER_SENT"

    # 5. Hire Candidate
    hire_res = client.post(f"/api/v1/recruitment/applications/{app_id}/hire")
    assert hire_res.status_code == 200
    hire_data = hire_res.json()
    assert hire_data["status"] == "HIRED"
    assert hire_data["employee_id"].startswith("EMP-")

    # 6. Verify RecOutbox table event
    db = SessionLocal()
    try:
        outbox_event = db.query(RecOutbox).filter(RecOutbox.id == hire_data["outbox_event_id"]).first()
        assert outbox_event is not None
        assert outbox_event.event_type == "recruitment.candidate.hired"
        assert outbox_event.payload["employee_id"] == hire_data["employee_id"]
        assert outbox_event.status == "PENDING"
    finally:
        db.close()
