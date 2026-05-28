"""Exporta postmortem em PDF via reportlab. Suficientemente bonito para circular."""

from io import BytesIO

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.domain.entities import Incident, Postmortem


def postmortem_pdf(incident: Incident, postmortem: Postmortem) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=postmortem.title,
    )

    styles = getSampleStyleSheet()
    h1 = ParagraphStyle(
        "h1",
        parent=styles["Heading1"],
        textColor=HexColor("#0f172a"),
        spaceAfter=12,
    )
    h2 = ParagraphStyle(
        "h2",
        parent=styles["Heading2"],
        textColor=HexColor("#1e293b"),
        spaceBefore=14,
        spaceAfter=6,
    )
    body = ParagraphStyle(
        "body", parent=styles["BodyText"], leading=15, spaceAfter=6
    )
    small = ParagraphStyle(
        "small",
        parent=styles["BodyText"],
        textColor=HexColor("#64748b"),
        fontSize=8,
    )

    story = []
    story.append(Paragraph(postmortem.title, h1))
    story.append(
        Paragraph(
            f"Severity: <b>{incident.severity.value}</b> &nbsp;|&nbsp; "
            f"Category: <b>{incident.category.value}</b> &nbsp;|&nbsp; "
            f"Created: {incident.created_at.strftime('%Y-%m-%d %H:%M UTC')}",
            small,
        )
    )
    story.append(Spacer(1, 12))

    for label, value in [
        ("Impact", postmortem.impact),
        ("Detection", postmortem.detection),
        ("Response", postmortem.response),
        ("Root cause", postmortem.root_cause),
    ]:
        if value:
            story.append(Paragraph(label, h2))
            story.append(Paragraph(value.replace("\n", "<br/>"), body))

    if postmortem.lessons_learned:
        story.append(Paragraph("Lessons learned", h2))
        for l in postmortem.lessons_learned:
            story.append(Paragraph(f"• {l}", body))

    if postmortem.action_items:
        story.append(Paragraph("Action items", h2))
        data = [["Description", "Owner", "Due"]]
        for ai in postmortem.action_items:
            data.append([
                ai.get("description", ""),
                ai.get("owner", ""),
                ai.get("due", ""),
            ])
        t = Table(data, hAlign="LEFT", colWidths=[10 * cm, 3 * cm, 3 * cm])
        t.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#f8fafc")),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("GRID", (0, 0), (-1, -1), 0.25, HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#f1f5f9"), HexColor("#ffffff")]),
            ])
        )
        story.append(t)

    doc.build(story)
    return buf.getvalue()
