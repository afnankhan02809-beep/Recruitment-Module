import pytest
from modules.recruitment.api.state_machine import ApplicationStatus, can_transition

def test_valid_transitions():
    assert can_transition(ApplicationStatus.NEW, ApplicationStatus.PARSED, "system") is True
    assert can_transition(ApplicationStatus.PARSED, ApplicationStatus.SCREENING_INVITED, "hr") is True
    assert can_transition(ApplicationStatus.SCREENING_INVITED, ApplicationStatus.SCREENED, "system") is True
    assert can_transition(ApplicationStatus.SCREENED, ApplicationStatus.SHORTLISTED, "hr") is True
    assert can_transition(ApplicationStatus.OFFER_SENT, ApplicationStatus.HIRED, "hr") is True

def test_invalid_transitions():
    # Direct jump allow nahi hona chahiye
    assert can_transition(ApplicationStatus.NEW, ApplicationStatus.HIRED, "hr") is False
    assert can_transition(ApplicationStatus.PARSED, ApplicationStatus.OFFER_SENT, "hr") is False
    # Same state par transition nahi hoti
    assert can_transition(ApplicationStatus.PARSED, ApplicationStatus.PARSED, "system") is False

def test_terminal_states():
    # Once HIRED or REJECTED, cannot change
    assert can_transition(ApplicationStatus.HIRED, ApplicationStatus.PARSED, "hr") is False
    assert can_transition(ApplicationStatus.REJECTED, ApplicationStatus.SHORTLISTED, "hr") is False

def test_rejections_and_withdrawals():
    assert can_transition(ApplicationStatus.PARSED, ApplicationStatus.REJECTED, "hr") is True
    assert can_transition(ApplicationStatus.SCREENED, ApplicationStatus.WITHDRAWN, "candidate") is True
