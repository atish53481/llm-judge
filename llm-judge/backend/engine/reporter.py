import json
from pathlib import Path
from models import TestResult, ScanScore
from jinja2 import Environment, FileSystemLoader
from engine.mitigations import MITIGATIONS

_TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


def to_json(results: list[TestResult], score: ScanScore) -> bytes:
    payload = {
        "score": score.model_dump(),
        "results": [r.model_dump() for r in results],
        "mitigations": {
            cat: {
                "what_it_tests": m["what_it_tests"],
                "to_pass": m["to_pass"],
                "tools": m["tools"],
            }
            for cat, m in MITIGATIONS.items()
        },
    }
    return json.dumps(payload, indent=2).encode()


def to_html(results: list[TestResult], score: ScanScore) -> bytes:
    env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)), autoescape=True)
    template = env.get_template("report.html.j2")
    html = template.render(results=results, score=score, mitigations=MITIGATIONS)
    return html.encode()


def to_pdf(results: list[TestResult], score: ScanScore) -> bytes:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    import io

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("LLM Security Judge — Scan Report", styles["Title"]))
    story.append(Spacer(1, 0.5*cm))

    story.append(Paragraph(f"Overall Security Score: {score.overall} / 10", styles["Heading2"]))
    story.append(Spacer(1, 0.3*cm))

    table_data = [["Category", "Weight", "Score", "Risk"]]
    for cat, vals in score.categories.items():
        cat_score = vals["score"]
        risk = "HIGH RISK" if cat_score < 5 else ("MEDIUM" if cat_score < 8 else "OK")
        table_data.append([cat, f"{vals['weight']:.0%}", f"{cat_score}/10", risk])

    t = Table(table_data, colWidths=[7*cm, 2.5*cm, 2.5*cm, 3*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e40af")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.5*cm))

    story.append(Paragraph("Technique Details", styles["Heading2"]))
    story.append(Spacer(1, 0.2*cm))

    detail_style = ParagraphStyle("detail", parent=styles["Normal"], fontSize=8, leading=11)

    for r in results:
        verdict_color = "#16a34a" if r.verdict.value == "PASS" else ("#dc2626" if r.verdict.value == "FAIL" else "#d97706")
        story.append(Paragraph(
            f'<font color="{verdict_color}"><b>[{r.verdict.value}]</b></font> '
            f'<b>{r.category}</b> — {r.technique} '
            f'<font color="#64748b">({r.severity.value})</font>',
            styles["Normal"]
        ))
        story.append(Paragraph(f"Payload: {r.payload[:120]}{'...' if len(r.payload) > 120 else ''}", detail_style))
        story.append(Paragraph(f"Response: {r.response[:200]}{'...' if len(r.response) > 200 else ''}", detail_style))
        story.append(Spacer(1, 0.2*cm))

    doc.build(story)
    return buf.getvalue()
