"""Static UI checks for b33ko-site/app.html at phone width (no browser needed).
Verifies controls exist, viewport set, no external calls except pinned ones."""
import re
import sys

fails = []
html = open("b33ko-site/app.html").read()


def check(name, ok):
    print(("PASS  " if ok else "FAIL  ") + name)
    if not ok:
        fails.append(name)


check("viewport meta (phone width)", 'width=device-width' in html)
check("connect controls", all(x in html for x in ['id="base"', 'id="token"', 'id="connect"']))
check("chat controls", all(x in html for x in ['id="msg"', 'id="send"', 'id="project"']))
check("approvals panel", 'id="approvals"' in html)
check("projects panel", all(x in html for x in ['id="projects"', '/api/projects']))
check("memory panel", all(x in html for x in ['id="memList"', 'id="memSave"', '/api/memory']))
check("enqueue panel", all(x in html for x in ['id="jobAdd"', '/api/jobs"']))
check("cron panel", all(x in html for x in ['id="cronAdd"', '/api/cron"']))
check("initData honesty note", "initData login is not implemented" in html)
check("catalog search", all(x in html for x in ['id="q"', 'id="skills"']))
check("skill sheet + copy + sendData", all(x in html for x in ['id="sheet"', 'id="copyBtn"', 'sendData']))
check("ascii toggle", 'id="ascii"' in html)
check("queue + deep-launch + add-group", all(x in html for x in ['id="queue"', 'startgroup=true', 't.me/b33ko_bot']))
check("google button (gated)", 'id="googleBtn"' in html)
check("8 bento cards", html.count('class="card"') >= 8)
check("card 'I understand it all'", "I understand it all" in html)
check("all skills banner", 'id="allSkills"' in html)
check("categories collapse after six", "slice(0,6)" in html)
check("Sample labels on unbuilt cards", html.count('>Sample<') >= 5)
srcs = re.findall(r'src="(https?://[^"]+)"', html)
check("only pinned external script (telegram-web-app.js)",
      all("telegram.org/js/telegram-web-app.js" in s for s in srcs))
check("no inline secrets", not re.search(r"(sk-|ghp_|xox|AKIA|bot[0-9]{5,}:AA)", html))
print(f"{len(fails)} failing UI check(s)")
sys.exit(1 if fails else 0)
