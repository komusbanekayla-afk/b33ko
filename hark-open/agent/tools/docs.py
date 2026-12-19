"""Docs tools: doc/sheet/deck with graceful degradation to markdown/CSV/text."""
from .registry import tool


def tools(ctx):
    def create_doc(title, body):
        try:
            import docx
            d = docx.Document()
            d.add_heading(title, 0)
            d.add_paragraph(body)
            p = ctx.confine(f"{title[:40]}.docx")
            d.save(p)
            return f"Saved {p.name}."
        except ImportError:
            p = ctx.confine(f"{title[:40]}.md")
            p.write_text(f"# {title}\n\n{body}")
            return f"Saved {p.name} (markdown fallback; python-docx missing)."

    def create_sheet(title, rows):
        import csv
        import json
        data = json.loads(rows) if isinstance(rows, str) else rows
        try:
            import openpyxl
            wb = openpyxl.Workbook()
            ws = wb.active
            for r in data:
                ws.append(r if isinstance(r, list) else [r])
            p = ctx.confine(f"{title[:40]}.xlsx")
            wb.save(p)
            return f"Saved {p.name}."
        except ImportError:
            p = ctx.confine(f"{title[:40]}.csv")
            with open(p, "w", newline="") as f:
                csv.writer(f).writerows(r if isinstance(r, list) else [r] for r in data)
            return f"Saved {p.name} (CSV fallback; openpyxl missing)."

    def create_deck(title, slides):
        import json
        data = json.loads(slides) if isinstance(slides, str) else slides
        try:
            from pptx import Presentation
            prs = Presentation()
            for s in data:
                sl = prs.slides.add_slide(prs.slide_layouts[1])
                sl.shapes.title.text = str(s.get("title", ""))[:100]
                sl.placeholders[1].text = str(s.get("body", ""))[:1000]
            p = ctx.confine(f"{title[:40]}.pptx")
            prs.save(p)
            return f"Saved {p.name}."
        except ImportError:
            p = ctx.confine(f"{title[:40]}.slides.md")
            p.write_text("# " + title + "\n\n" + "\n\n".join(
                f"## {s.get('title', '')}\n{s.get('body', '')}" for s in data))
            return f"Saved {p.name} (markdown fallback; python-pptx missing)."

    s = {"type": "string"}
    return [
        tool("create_doc", "Create a document.", {"title": s, "body": s}, create_doc),
        tool("create_sheet", "Create a spreadsheet (rows as JSON).", {"title": s, "rows": s}, create_sheet),
        tool("create_deck", "Create a deck (slides as JSON).", {"title": s, "slides": s}, create_deck),
    ]
