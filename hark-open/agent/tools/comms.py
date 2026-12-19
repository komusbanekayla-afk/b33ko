"""Comms tools: email (approval-gated send), inbox, calendar events (local ICS)."""
import os
from pathlib import Path
from .registry import tool


def _ics_path(ctx):
    p = Path(os.getenv("CALENDAR_FILE", str(ctx.workspace / "calendar.ics")))
    return p


def tools(ctx):
    def send_email(to, subject, body):
        import smtplib
        from email.message import EmailMessage
        host = os.getenv("SMTP_HOST", "")
        if not host:
            return "ERROR: SMTP not configured (SMTP_HOST)."
        msg = EmailMessage()
        msg["From"] = os.getenv("SMTP_FROM", os.getenv("SMTP_USER", ""))
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)
        with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=20) as s:
            s.starttls()
            if os.getenv("SMTP_USER"):
                s.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASS", ""))
            s.send_message(msg)
        return f"Sent email to {to}."

    def read_inbox(limit=10):
        import imaplib
        host = os.getenv("IMAP_HOST", "")
        if not host:
            return "ERROR: IMAP not configured (IMAP_HOST)."
        m = imaplib.IMAP4_SSL(host)
        m.login(os.getenv("IMAP_USER", ""), os.getenv("IMAP_PASS", ""))
        m.select("INBOX")
        _, ids = m.search(None, "ALL")
        out = []
        for i in ids[0].split()[-int(limit):]:
            _, d = m.fetch(i, "(BODY[HEADER.FIELDS (FROM SUBJECT DATE)])")
            out.append(d[0][1].decode(errors="replace"))
        m.logout()
        return "\n---\n".join(out) or "(empty)"

    def add_calendar_event(title, when, notes=""):
        p = _ics_path(ctx)
        if not p.exists():
            p.write_text("BEGIN:VCALENDAR\nVERSION:2.0\nEND:VCALENDAR\n")
        evt = f"BEGIN:VEVENT\nSUMMARY:{title}\nDTSTART:{when}\nDESCRIPTION:{notes}\nEND:VEVENT\n"
        txt = p.read_text().replace("END:VCALENDAR", evt + "END:VCALENDAR")
        p.write_text(txt)
        return f"Added event '{title}'."

    def list_calendar_events():
        p = _ics_path(ctx)
        if not p.exists():
            return "(no events)"
        return "\n".join(l for l in p.read_text().splitlines() if l.startswith("SUMMARY:")) or "(no events)"

    s = {"type": "string"}
    return [
        tool("send_email", "Send email. IRREVERSIBLE: needs approval.",
             {"to": s, "subject": s, "body": s}, send_email, needs_approval=True),
        tool("read_inbox", "Read inbox headers.", {}, lambda: read_inbox()),
        tool("add_calendar_event", "Add local calendar event.",
             {"title": s, "when": s}, add_calendar_event),
        tool("list_calendar_events", "List local events.", {}, lambda: list_calendar_events()),
    ]
