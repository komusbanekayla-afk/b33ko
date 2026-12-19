"""Web tools: browser (playwright w/ fallback), fetch, research."""
from .registry import tool


def tools(ctx):
    def browser(url, action="read"):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            from ..urlreader import fetch_url
            return "NOTE: playwright missing, used plain fetch.\n" + str(fetch_url(url))[:4000]
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page()
            pg.goto(url, timeout=20000)
            out = pg.content()[:6000] if action == "html" else pg.inner_text("body")[:6000]
            b.close()
            return "UNTRUSTED WEB DATA:\n" + out

    def web_fetch(url, max_chars=24000):
        from ..urlreader import fetch_url
        r = fetch_url(url, max_chars=int(max_chars))
        return "UNTRUSTED WEB DATA:\n" + str(r)[:int(max_chars)]

    def web_research(query):
        from ..urlreader import fetch_url
        base = "https://html.duckduckgo.com/html/?q="
        try:
            r = fetch_url(base + query.replace(" ", "+"), max_chars=4000)
            return "UNTRUSTED WEB DATA:\n" + str(r)[:4000]
        except Exception as e:
            return f"ERROR: research failed: {e}"

    s = {"type": "string"}
    return [
        tool("browser", "Open a page (playwright or fallback).", {"url": s}, browser),
        tool("web_fetch", "Fetch a public page.", {"url": s}, web_fetch),
        tool("web_research", "Quick web search.", {"query": s}, web_research),
    ]
