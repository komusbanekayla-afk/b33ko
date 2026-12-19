"""P3 two-way Google Calendar/Gmail OAuth helpers. Flag-gated mock transport."""
import os


def enabled():
    return os.getenv("HARK_ENABLE_GOOGLE_OAUTH") == "1"


def _guard():
    if not enabled():
        return "DISABLED: set HARK_ENABLE_GOOGLE_OAUTH=1."
    if not os.getenv("GOOGLE_OAUTH_CLIENT_ID"):
        return "ERROR: GOOGLE_OAUTH_CLIENT_ID not configured."
    return None


def gmail_draft(to, subject, body):
    g = _guard()
    if g:
        return g
    return f"MOCK-QUEUED gmail draft to {to}: {subject} (live OAuth not connected)."


def calendar_add(title, when):
    g = _guard()
    if g:
        return g
    return f"MOCK-QUEUED calendar event '{title}' at {when} (live OAuth not connected)."
