"""Background job runner. Unattended/cron/nested runs never auto-approve:
approval-gated work fails closed with DENIED_NO_APPROVER."""
import json
import traceback
from .jobs import JobStore

DENIED_NO_APPROVER = "DENIED_NO_APPROVER"


class JobRunner:
    def __init__(self, memory, agent_factory=None, notify=None):
        self.store = JobStore(memory)
        self.agent_factory = agent_factory
        self.notify = notify or (lambda msg: None)

    def _run_task(self, payload):
        if self.agent_factory is None:
            return f"recorded (no agent factory): {payload.get('task', '')[:200]}"
        agent = self.agent_factory()
        agent.unattended = True  # fail closed on any approval need
        out = agent.run(payload.get("task", ""))[:4000]
        if DENIED_NO_APPROVER in out or "DENIED" in out:
            return f"{DENIED_NO_APPROVER}: job needed approval with no approver present"
        return out

    def run_due(self, max_jobs=5):
        import time
        done = []
        for job in self.store.due()[:max_jobs]:
            self.store.mark(job["id"], "running")
            try:
                payload = json.loads(job["payload"] or "{}")
            except Exception:
                payload = {}
            try:
                if job["kind"] == "cron":
                    payload["next_run"] = time.time() + int(payload.get("every_minutes", 60)) * 60
                    self.store.add("cron", payload)
                    result = f"cron '{payload.get('name')}' fired; next run scheduled."
                    self.store.mark(job["id"], "done", result)
                else:
                    result = self._run_task(payload)
                    if result.startswith(DENIED_NO_APPROVER):
                        self.store.mark(job["id"], "waiting_approval", result)
                        done.append((job["id"], "waiting_approval"))
                        self.notify(f"job #{job['id']} waiting_approval: {result[:200]}")
                        continue
                    self.store.mark(job["id"], "done", result)
                done.append((job["id"], "done"))
                self.notify(f"job #{job['id']} done: {result[:200]}")
            except Exception as e:
                traceback.print_exc()
                state = self.store.fail_or_retry(job["id"], f"{type(e).__name__}: {e}")
                done.append((job["id"], state))
        return done
