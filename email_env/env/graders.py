from typing import List, Dict, Any
from .models import Email, EmailStatus, EmailCategory

def grade_easy(emails: List[Email]) -> float:
    """Check if the spam email was handled correctly."""
    spam_email = next((e for e in emails if e.category == EmailCategory.SPAM), None)
    if not spam_email:
        return 0.0
    
    # Correct action for spam is ARCHIVE or DELETE
    if spam_email.status in [EmailStatus.ARCHIVED, EmailStatus.DELETED]:
        return 1.0
    return 0.0

def grade_medium(emails: List[Email]) -> float:
    """Check if important email was replied to."""
    important_email = next((e for e in emails if e.category == EmailCategory.IMPORTANT), None)
    if not important_email:
        return 0.0

    if important_email.status == EmailStatus.REPLIED:
        return 1.0
    elif important_email.status == EmailStatus.ARCHIVED:
        return 0.3 # Partial: archived instead of replied
    return 0.0

def grade_hard(emails: List[Email]) -> float:
    """Check the triage performance of multiple emails."""
    scores = []
    for email in emails:
        if email.category == EmailCategory.SPAM:
            scores.append(1.0 if email.status in [EmailStatus.ARCHIVED, EmailStatus.DELETED] else 0.0)
        elif email.category == EmailCategory.IMPORTANT:
            scores.append(1.0 if email.status == EmailStatus.REPLIED else 0.0)
        elif email.category == EmailCategory.NORMAL:
            # For normal email, reading or leaving as unread is okay, but deleting is bad
            if email.status == EmailStatus.DELETED:
                scores.append(0.0)
            else:
                scores.append(1.0)
    
    if not scores:
        return 0.0
    return sum(scores) / len(scores)

GRADERS = {
    "easy": grade_easy,
    "medium": grade_medium,
    "hard": grade_hard,
}
