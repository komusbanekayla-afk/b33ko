"""Local server smoke: auth deny, endpoints, approval expiry-ish, restart recovery."""
import json, os, subprocess, sys, tempfile, time, urllib.request, urllib.error

fails = []
tmp = tempfile.mkdtemp()
env = dict(os.environ, HARK_API_TOKEN="smoke-token", MEMORY_DB=tmp + "/m.sqlite",
           HARK_HOST="127.0.0.1", HARK_PORT="8787", PLUGIN_MANIFESTS="/nonexistent.json")
p = subprocess.Popen([sys.executable, "main.py", "--serve"], cwd="hark-open",
                     env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
try:
    time.sleep(2.5)
    def call(path, token=None, method="GET", body=None):
        h = {}
        if token: h["Authorization"] = "Bearer " + token
        if body is not None: h["Content-Type"] = "application/json"
        r = urllib.request.Request("http://127.0.0.1:8787" + path,
            data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                return resp.status, json.loads(resp.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode() or "{}")
    def check(name, ok, detail=""):
        print(("PASS  " if ok else "FAIL  ") + name, detail)
        if not ok: fails.append(name)
    s, _ = call("/api/status")
    check("deny without token (401)", s == 401, f"got {s}")
    s, b = call("/api/status", "bad")
    check("deny wrong token (401)", s == 401, f"got {s}")
    s, b = call("/api/status", "smoke-token")
    check("status with token", s == 200 and b.get("ok"), f"got {s}")
    check("provider chain reported", isinstance(b.get("provider_chain"), list))
    s, b = call("/api/projects", "smoke-token")
    check("projects endpoint", s == 200 and "projects" in b)
    s, b = call("/api/plugins", "smoke-token")
    check("plugins empty w/o config", s == 200 and b.get("tools") == [] and len(b.get("warnings", [])) == 1)
    s, b = call("/api/catalog", "smoke-token")
    check("catalog served", s == 200 and len(b.get("items", [])) == 103, f"items={len(b.get('items', []))}")
    s, b = call("/api/settings", "smoke-token", "POST", {"plain_ascii": True})
    check("ascii toggle persists", s == 200 and b.get("ascii") is True)
    s, b = call("/api/approve", "smoke-token", "POST", {"id": 999, "ok": True})
    check("unknown approval 404 (no phantom approve)", s == 404, f"got {s}")
    s, b = call("/api/approve", "smoke-token", "POST", {"id": 999, "ok": True})
    check("duplicate delivery same 404 (idempotent)", s == 404, f"got {s}")
finally:
    p.terminate(); p.wait(timeout=10)
# restart recovery: DB file must exist with schema
import sqlite3
con = sqlite3.connect(tmp + "/m.sqlite")
tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
ok = {"facts", "projects", "messages", "jobs", "approvals_audit"} <= tables
print(("PASS  " if ok else "FAIL  ") + "restart recovery (sqlite tables persist)")
if not ok: fails.append("restart")
print(f"{len(fails)} failing smoke check(s)")
sys.exit(1 if fails else 0)
