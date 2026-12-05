from sqlalchemy.orm import Session
from datetime import datetime
from modules.recruitment.api import models, schemas
from modules.recruitment.api.state_machine import ApplicationStatus

# Pre-defined assessment tasks and test assertions
CODING_TASKS = {
    "two_sum": {
        "description": "Write a function two_sum(nums, target) returning indices of the two numbers.",
        "test_code": """
assert two_sum([2, 7, 11, 15], 9) in ([0, 1], [1, 0])
assert two_sum([3, 2, 4], 6) in ([1, 2], [2, 1])
assert two_sum([3, 3], 6) in ([0, 1], [1, 0])
"""
    }
}

def assign_code_test(db: Session, application_id: str, task_id: str = "two_sum", tenant_id: str = "tenant-solo"):
    application = db.query(models.Application).filter(
        models.Application.id == application_id,
        models.Application.tenant_id == tenant_id
    ).first()
    if not application:
        return None, "Application not found"

    code_test = models.CodeTest(
        tenant_id=tenant_id,
        application_id=application.id,
        task_id=task_id,
        language="python",
        status="ASSIGNED"
    )
    application.status = ApplicationStatus.CODE_TEST_INVITED.value
    db.add(code_test)
    db.commit()
    db.refresh(code_test)
    return code_test, None

def evaluate_submission(db: Session, code_test_id: str, submission_code: str, tenant_id: str = "tenant-solo"):
    code_test = db.query(models.CodeTest).filter(
        models.CodeTest.id == code_test_id,
        models.CodeTest.tenant_id == tenant_id
    ).first()
    if not code_test:
        return None, "Code test record not found"

    application = db.query(models.Application).filter(
        models.Application.id == code_test.application_id,
        models.Application.tenant_id == tenant_id
    ).first()
    if not application:
        return None, "Application not found"

    task = CODING_TASKS.get(code_test.task_id)
    if not task:
        return None, "Unknown task ID"

    # Evaluation sandbox
    exec_scope = {}
    score = 0.0
    status_label = "FAILED"

    try:
        # Run candidate code
        exec(submission_code, exec_scope)
        # Run automated test assertions
        exec(task["test_code"], exec_scope)
        score = 100.0
        status_label = "PASSED"
    except Exception:
        score = 0.0
        status_label = "FAILED"

    code_test.submission_code = submission_code
    code_test.score = score
    code_test.status = status_label
    application.status = ApplicationStatus.TESTED.value

    db.commit()
    db.refresh(code_test)
    return code_test, None
