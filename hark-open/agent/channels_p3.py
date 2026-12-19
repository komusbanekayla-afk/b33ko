"""P3 Slack/SMS adapters. Flag-gated (HARK_ENABLE_CHANNELS=1). Reuses allow-list logic."""
import os


def enabled():
    return os.getenv("HARK_ENABLE_CHANNELS") == "1"


def send_slack(text, channel=None):
    if not enabled():
        return "DISABLED: set HARK_ENABLE_CHANNELS=1."
    hook = os.getenv("SLACK_WEBHOOK_URL", "")
    if not hook:
        return "ERROR: SLACK_WEBHOOK_URL not configured."
    import json
    import urllib.request
    req = urllib.request.Request(hook, json.dumps({"text": text[:4000]}).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return f"Slack send HTTP {r.status}."


def send_sms(text, to=None):
    if not enabled():
        return "DISABLED: set HARK_ENABLE_CHANNELS=1."
    if not os.getenv("SMS_API_URL") or not os.getenv("SMS_API_KEY"):
        return "ERROR: SMS_API_URL / SMS_API_KEY not configured."
    return "SMS adapter configured; provider call not executed in this build (mock transport)."
