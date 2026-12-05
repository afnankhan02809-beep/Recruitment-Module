from fastapi.testclient import TestClient
from modules.recruitment.api.main import app

client = TestClient(app)

def test_code_test_execution_flow():
    # 1. Job create karein jisme code test required ho
    job_res = client.post("/api/v1/recruitment/jobs", json={
        "title": "Python Algorithm Engineer",
        "department": "Engineering",
        "location": "Remote",
        "employment_type": "Full-Time",
        "description": "Python data structures and algorithms",
        "required_skills": ["python", "algorithms"],
        "requires_code_test": True
    })
    job_id = job_res.json()["id"]

    # 2. Candidate apply kare
    app_res = client.post(f"/api/v1/recruitment/jobs/{job_id}/apply", json={
        "full_name": "Bilal Ahmed",
        "email": "bilal.ahmed@example.com",
        "cv_text": "Strong Python algorithms knowledge",
        "skills": ["python", "algorithms"]
    })
    app_id = app_res.json()["id"]

    # 3. Code Test assign karein
    assign_res = client.post(f"/api/v1/recruitment/applications/{app_id}/assign-code-test")
    assert assign_res.status_code == 200
    test_id = assign_res.json()["id"]
    assert assign_res.json()["status"] == "ASSIGNED"

    # 4. Valid Python solution submit karein
    solution_code = """
def two_sum(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        diff = target - num
        if diff in seen:
            return [seen[diff], i]
        seen[num] = i
    return []
"""
    submit_res = client.post(f"/api/v1/recruitment/code-tests/{test_id}/submit", json={"submission_code": solution_code})
    assert submit_res.status_code == 200
    result = submit_res.json()
    assert result["score"] == 100.0
    assert result["status"] == "PASSED"
