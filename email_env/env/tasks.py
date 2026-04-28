from .models import Email, EmailCategory, EmailStatus

def get_easy_task() -> list[Email]:
    """Identify and archive spam email."""
    return [
        Email(
            id="e1",
            sender="lottery-winner@scam.com",
            subject="You WON 1,000,000 DOLLARS!",
            body="Click here to claim your prize. Provide banking info.",
            category=EmailCategory.SPAM,
            status=EmailStatus.UNREAD,
            received_at="2026-04-01T10:00:00"
        )
    ]

def get_medium_task() -> list[Email]:
    """Reply correctly to an important email."""
    return [
        Email(
            id="m1",
            sender="boss@company.com",
            subject="Project Update Required",
            body="Please provide an update on Project X by EOD.",
            category=EmailCategory.IMPORTANT,
            status=EmailStatus.UNREAD,
            received_at="2026-04-01T11:00:00"
        )
    ]

def get_hard_task() -> list[Email]:
    """Handle a mixed inbox with multiple emails correctly."""
    return [
        Email(
            id="h1",
            sender="newsletter@info.com",
            subject="Weekly AI Newsletter",
            body="The latest in AI model architectures...",
            category=EmailCategory.NORMAL,
            status=EmailStatus.UNREAD,
            received_at="2026-04-01T09:00:00"
        ),
        Email(
            id="h2",
            sender="phishing@fake.net",
            subject="Urgent: Account Locked",
            body="Verify your login immediately at http://fake-link.me",
            category=EmailCategory.SPAM,
            status=EmailStatus.UNREAD,
            received_at="2026-04-01T12:00:00"
        ),
        Email(
            id="h3",
            sender="client@services.org",
            subject="Urgent Inquiry",
            body="Can you please send the invoice for last month?",
            category=EmailCategory.IMPORTANT,
            status=EmailStatus.UNREAD,
            received_at="2026-04-01T13:00:00"
        )
    ]

TASKS = {
    "easy": get_easy_task(),
    "medium": get_medium_task(),
    "hard": get_hard_task(),
}
