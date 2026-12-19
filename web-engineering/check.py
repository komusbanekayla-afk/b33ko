"""Web-engineering workflow checks: labels, secrets, structure. Exit codes: 0 pass, 1 fail."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
fails = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name} {detail}")
    if not ok:
        fails.append(name)


site = ROOT / "b33ko-site" / "app.html"
text = site.read_text() if site.exists() else ""
check("app.html exists", site.exists())
check("Sample labels present", "Sample" in text)
check("Live gated on backend", "Nothing executes them" in text or "Sample state" in text)
check("sendData handler", "sendData" in text)
check("ascii toggle", 'id="ascii"' in text)
check("no secrets in site", not re.search(r"(sk-|ghp_|xox|AKIA|bot[0-9]{5,}:AA)", text))
req = ["hark-open/agent/core.py", "hark-open/agent/web.py", "hark-open/main.py",
       "hark-open/Dockerfile", "hark-open/docker-compose.yml", "hark-open/.env.example",
       "hark-open/catalog/catalog.json", "b33ko-site/index.html"]
for r in req:
    check(f"required {r}", (ROOT / r).exists())
print(f"{len(fails)} failing check(s)")
sys.exit(1 if fails else 0)
