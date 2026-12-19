"""Design tools: SVG (script-free), landing pages, scaffolds, optional image gen."""
import os
import re
from xml.etree import ElementTree as ET
from .registry import tool

SVG_BAD = re.compile(r"<script|on\w+\s*=|href\s*=\s*['\"]?(http|//)", re.I)


def tools(ctx):
    def generate_svg(description):
        svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" rx="24" fill="#141414"/><circle cx="100" cy="100" r="60" fill="#FFC800"/><text x="100" y="108" text-anchor="middle" font-size="18" fill="#141414" font-family="sans-serif">{description[:24]}</text></svg>"""
        if SVG_BAD.search(svg):
            return "ERROR: generated SVG failed safety scan."
        ET.fromstring(svg)  # must parse
        p = ctx.confine("design.svg")
        p.write_text(svg)
        return f"Saved {p.name} (script-free SVG)."

    def build_landing_page(title, tagline):
        html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title></head><body style="font-family:sans-serif;background:#FAF6F0;color:#141414;text-align:center;padding:60px 20px"><h1>{title}</h1><p>{tagline}</p><a href="https://t.me/b33ko_bot">Open @b33ko_bot</a></body></html>"""
        p = ctx.confine("landing.html")
        p.write_text(html)
        return f"Saved {p.name}. NOTE: publishing is a separate flag-gated step."

    def scaffold_app(name):
        base = ctx.confine(name.replace(" ", "-")[:40] or "app")
        base.mkdir(exist_ok=True)
        (base / "index.html").write_text(f"<!doctype html><title>{name}</title><h1>{name}</h1>")
        (base / "app.js").write_text("console.log('b33ko scaffold');")
        return f"Scaffolded {base.name}/ (index.html, app.js)."

    def generate_image_asset(prompt):
        if os.getenv("HARK_ENABLE_IMAGE_GEN") != "1":
            return "DISABLED: set HARK_ENABLE_IMAGE_GEN=1 to enable image generation."
        try:
            from PIL import Image, ImageDraw
            img = Image.new("RGB", (512, 256), "#141414")
            d = ImageDraw.Draw(img)
            d.ellipse([156, 28, 356, 228], fill="#FFC800")
            d.text((20, 20), prompt[:40], fill="white")
            p = ctx.confine("image.png")
            img.save(p)
            return f"Saved {p.name} (local Pillow render; no external API)."
        except ImportError:
            return generate_svg(prompt[:24]) + " (SVG fallback; Pillow missing)."

    def publish_site(path):
        if os.getenv("HARK_ENABLE_PUBLISH") != "1":
            return "DISABLED: publishing is flag-gated (HARK_ENABLE_PUBLISH=1) and needs approval."
        return "ERROR: no publishing target configured. Set HARK_PUBLISH_TARGET to proceed with approval."

    s = {"type": "string"}
    return [
        tool("generate_svg", "Script-free SVG.", {"description": s}, generate_svg),
        tool("build_landing_page", "Build landing HTML.", {"title": s, "tagline": s}, build_landing_page),
        tool("scaffold_app", "Scaffold a tiny app.", {"name": s}, scaffold_app),
        tool("generate_image_asset", "Optional image gen (flag-gated).", {"prompt": s}, generate_image_asset),
        tool("publish_site", "Publish a site (flag-gated, approval).", {"path": s}, publish_site, needs_approval=True),
    ]
