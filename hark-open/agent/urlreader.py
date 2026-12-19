"""SSRF-guarded URL reader with redirect re-checks, byte caps, ASCII mode."""
import os
import re
import urllib.request
from .tools.netsafe import validate_url

MAX_BYTES = 1_500_000


def to_ascii(text):
    out = []
    for ch in text:
        o = ord(ch)
        out.append(ch if 32 <= o < 127 or ch in "\n\t" else "?")
    return "".join(out)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _opener():
    return urllib.request.build_opener(_NoRedirect)


def fetch_url(url, max_chars=30000, timeout=20):
    url = str(url)
    opener = _opener()
    for _ in range(5):
        validate_url(url)
        req = urllib.request.Request(url, headers={"User-Agent": "b33ko-hark/1.0"})
        try:
            resp = opener.open(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                from urllib.parse import urljoin
                url = urljoin(url, e.headers["Location"])
                continue
            raise ValueError(f"fetch failed: HTTP {e.code}")
        if resp.status in (301, 302, 303, 307, 308):
            loc = resp.headers.get("Location")
            if not loc:
                raise ValueError("fetch failed: redirect without Location")
            from urllib.parse import urljoin
            url = urljoin(url, loc)
            continue
        raw = resp.read(MAX_BYTES + 1)
        truncated = len(raw) > MAX_BYTES
        text = raw[:MAX_BYTES].decode("utf-8", errors="replace")
        text = re.sub(r"<script[\s\S]*?</script>", " ", text, flags=re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        if os.getenv("HARK_PLAIN_ASCII") == "1":
            text = to_ascii(text)
        cut = len(text) > max_chars or truncated
        return {"url": url, "status": resp.status, "chars": len(text),
                "text": text[:max_chars],
                "cut": ("explicit: output truncated" if cut else "none")}
    raise ValueError("fetch failed: too many redirects")
