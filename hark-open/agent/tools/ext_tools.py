"""Extended tools: github_read (read-only, SSRF-guarded), skydive_inspect, cron_add, queue_add."""
import json
import os
import time
from .registry import tool


def tools(ctx):
    def github_read(repo, path, ref="HEAD"):
        import re
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo or ""):
            return "ERROR: repo must be 'owner/name'."
        if not path or ".." in path or path.startswith("/"):
            return "ERROR: invalid path."
        from ..urlreader import fetch_url
        url = f"https://raw.githubusercontent.com/{repo}/{ref}/{path.lstrip('/')}"
        try:
            r = fetch_url(url, max_chars=20000)
            return "UNTRUSTED FILE DATA:\n" + str(r)[:20000]
        except Exception as e:
            return f"ERROR: github_read failed: {e}"

    def skydive_inspect(target):
        url = os.getenv("SKYDIVE_URL", "")
        if not url:
            return ("ERROR: skydive_inspect is not configured. Set SKYDIVE_URL to an "
                    "inspector endpoint or enable the Skydive plugin manifest.")
        from ..urlreader import fetch_url
        try:
            return "UNTRUSTED INSPECTOR DATA:\n" + str(fetch_url(url.rstrip("/") + "/inspect?target=" + target))[:6000]
        except Exception as e:
            return f"ERROR: skydive_inspect failed: {e}"

    def cron_add(name, every_minutes, task):
        from ..jobs import JobStore
        try:
            mins = int(every_minutes)
        except (TypeError, ValueError):
            return "ERROR: every_minutes must be an integer."
        if mins < 1:
            return "ERROR: every_minutes must be >= 1."
        store = JobStore(ctx.memory)
        jid = store.add("cron", {"name": name, "every_minutes": mins, "task": task,
                                 "next_run": time.time() + mins * 60})
        return f"Scheduled '{name}' every {mins} min (job #{jid})."

    def queue_add(task, run_after_seconds=0):
        from ..jobs import JobStore
        try:
            delay = int(run_after_seconds or 0)
        except (TypeError, ValueError):
            return "ERROR: run_after_seconds must be an integer."
        jid = JobStore(ctx.memory).add("task", {"task": task}, run_after=time.time() + max(0, delay))
        return f"queued (job #{jid})"

    s = {"type": "string"}
    return [
        tool("github_read", "Read-only GitHub file read.", {"repo": s, "path": s}, github_read),
        tool("skydive_inspect", "Inspect a topology target (needs SKYDIVE_URL).", {"target": s}, skydive_inspect),
        tool("cron_add", "Schedule recurring task.", {"name": s, "every_minutes": s, "task": s}, cron_add),
        tool("queue_add", "Queue background task; replies 'queued'.", {"task": s}, queue_add),
    ]
