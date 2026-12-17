"""Markdown report to PDF."""
import io, re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

def references(sources: list[dict]) -> str:
    return "\n".join(f"- [{i}] {s['title']} {s['url']}" for i, s in enumerate(sources, 1))

def _inline(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 \2", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(text))
    return re.sub(r"(https?://[^\s<]+)", r'<link href="\1" color="blue">\1</link>', text)

def make_pdf(report: str, sources: list[dict]) -> bytes:
    styles, story, rows = getSampleStyleSheet(), [], []
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf)
    # The built-in PDF font lacks these characters.
    report = report.translate(str.maketrans({"\u20b9": "Rs. ", "\u2010": "-", "\u2011": "-", "\u202f": " "}))
    for line in f"{report}\n\n## References\n{references(sources)}\n".splitlines() + [""]:
        line = line.strip()
        if line.startswith("|"):
            if not re.fullmatch(r"[|:\- ]+", line):
                rows.append([c.strip() for c in line.strip("|").split("|")])
            continue
        if rows:
            width = max(map(len, rows))
            cells = [[Paragraph(_inline(c), styles["BodyText"]) for c in r + [""] * (width - len(r))]
                     for r in rows]
            story.append(Table(cells, colWidths=[doc.width / width] * width, repeatRows=1,
                               style=TableStyle([("GRID", (0, 0), (-1, -1), .5, colors.grey),
                                                 ("VALIGN", (0, 0), (-1, -1), "TOP")])))
            rows = []
        head = re.match(r"(#{1,6}) (.*)", line)
        if head:
            story.append(Paragraph(_inline(head[2]), styles[f"Heading{min(len(head[1]), 3)}"]))
        elif line:
            bullet = re.match(r"[-*] (.*)", line)
            story.append(Paragraph(_inline(bullet[1] if bullet else line), styles["BodyText"],
                                   bulletText="•" if bullet else None))
    doc.build(story)
    return buf.getvalue()
