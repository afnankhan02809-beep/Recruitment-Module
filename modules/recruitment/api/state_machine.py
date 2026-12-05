from enum import Enum
from typing import Optional

class ApplicationStatus(str, Enum):
    NEW = "NEW"
    PARSED = "PARSED"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    DUPLICATE = "DUPLICATE"
    SCREENING_INVITED = "SCREENING_INVITED"
    SCREENED = "SCREENED"
    CODE_TEST_INVITED = "CODE_TEST_INVITED"
    TESTED = "TESTED"
    SHORTLISTED = "SHORTLISTED"
    INTERVIEW_SCHEDULED = "INTERVIEW_SCHEDULED"
    OFFER_PENDING_APPROVAL = "OFFER_PENDING_APPROVAL"
    OFFER_SENT = "OFFER_SENT"
    HIRED = "HIRED"
    REJECTED = "REJECTED"
    WITHDRAWN = "WITHDRAWN"

TERMINAL_STATUSES = {
    ApplicationStatus.HIRED,
    ApplicationStatus.REJECTED,
    ApplicationStatus.WITHDRAWN,
    ApplicationStatus.DUPLICATE
}

def can_transition(from_status: ApplicationStatus, to_status: ApplicationStatus, actor: str) -> bool:
    """
    Decides if an application can move from from_status to to_status by actor.
    Actors: 'system', 'candidate', 'hr', 'owner'
    """
    if from_status == to_status:
        return False

    # Terminal states se agay koi transition allow nahi
    if from_status in TERMINAL_STATUSES:
        return False

    # Kisi bhi open status se candidate withdraw kar sakta hai ya HR reject kar sakta hai
    if to_status == ApplicationStatus.WITHDRAWN and actor in ("candidate", "hr"):
        return True

    if to_status == ApplicationStatus.REJECTED and actor in ("hr", "owner"):
        return True

    # Valid step-by-step workflow rules
    transitions = {
        ApplicationStatus.NEW: {
            ApplicationStatus.PARSED: ["system"],
            ApplicationStatus.NEEDS_REVIEW: ["system"],
            ApplicationStatus.DUPLICATE: ["hr", "system"],
        },
        ApplicationStatus.NEEDS_REVIEW: {
            ApplicationStatus.PARSED: ["hr"],
        },
        ApplicationStatus.PARSED: {
            ApplicationStatus.SCREENING_INVITED: ["hr", "system"],
        },
        ApplicationStatus.SCREENING_INVITED: {
            ApplicationStatus.SCREENED: ["system", "candidate"],
        },
        ApplicationStatus.SCREENED: {
            ApplicationStatus.CODE_TEST_INVITED: ["system", "hr"],
            ApplicationStatus.SHORTLISTED: ["hr"],
        },
        ApplicationStatus.CODE_TEST_INVITED: {
            ApplicationStatus.TESTED: ["system", "candidate"],
        },
        ApplicationStatus.TESTED: {
            ApplicationStatus.SHORTLISTED: ["hr"],
        },
        ApplicationStatus.SHORTLISTED: {
            ApplicationStatus.INTERVIEW_SCHEDULED: ["system", "candidate"],
        },
        ApplicationStatus.INTERVIEW_SCHEDULED: {
            ApplicationStatus.OFFER_PENDING_APPROVAL: ["hr"],
        },
        ApplicationStatus.OFFER_PENDING_APPROVAL: {
            ApplicationStatus.OFFER_SENT: ["owner", "system"],
        },
        ApplicationStatus.OFFER_SENT: {
            ApplicationStatus.HIRED: ["hr"],
        },
    }

    allowed_actors = transitions.get(from_status, {}).get(to_status, [])
    return actor in allowed_actors
