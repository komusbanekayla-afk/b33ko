"""Edge probes: malformed JSON, oversized body, bad routes, method handling."""
import json, os, subprocess, sys, tempfile, time, urllib.request, urllib.error
fails = []
tmp = tempfile.mkdtemp()
env = dict(os.environ, HARK_API_TOKEN="edge", MEMORY_DB=tmp + "/m.sqlite",
           HARK_HOST="127.0.0.1", HARK_PORT="8788", PLUGIN_MANIFESTS="/nonexistent.json")
p = subprocess.Popen([sys.executable, "main.py", "--serve"], cwd="hark-open",
                     env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
try:
    time.sleep(2.5)
    def raw(path, data, method="POST"):
        r = urllib.request.Request("http://127.0.0.1:8788" + path, data=data,
            headers={"Authorization": "Bearer edge", "Content-Type": "application/json"}, method=method)
        try:
            with urllib.request.urlopen(r, timeout=10) as resp:
                return resp.status, resp.read().decode()[:200]
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()[:200]
    def check(name, ok, detail=""):
        print(("PASS  " if ok else "FAIL  ") + name, detail)
        if not ok: fails.append(name)
    s, b = raw("/api/approve", b"{not json")
    check("malformed JSON -> 400 (no crash)", s == 400, f"got {s} {b[:80]}")
    s, b = raw("/api/chat", b"x" * 2000000)
    check("oversized body rejected (400, no crash)", s == 400, f"got {s}")
    s, b = raw("/api/nope", b"{}")
    check("unknown route 404", s == 404, f"got {s}")
    s, b = raw("/api/status", None, "DELETE")
    check("unsupported method handled (501/405, no crash)", s in (501, 405), f"got {s}")
finally:
    p.terminate(); p.wait(timeout=10)
print(f"{len(fails)} failing edge probe(s)")
sys.exit(1 if fails else 0)
