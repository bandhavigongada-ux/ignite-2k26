from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape

def make_report(comparison, findings):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("PolicyPulse AI – Policy Change Report", styles["Title"]),
        Spacer(1, 10),
        Paragraph(escape(comparison.title), styles["Heading2"]),
        Paragraph(f"Old: {escape(comparison.old_filename)} | New: {escape(comparison.new_filename)}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("Executive summary", styles["Heading2"]),
        Paragraph(
            f"Total clauses: {comparison.total_clauses}; Added: {comparison.added_count}; "
            f"Deleted: {comparison.deleted_count}; Modified: {comparison.modified_count}; "
            f"Moved: {comparison.moved_count}; Unchanged: {comparison.unchanged_count}",
            styles["Normal"]
        ),
        Spacer(1, 12),
        Paragraph("Change register", styles["Heading2"])
    ]
    data = [["Type", "Old clause / page", "New clause / page", "Risk"]]
    for f in findings:
        data.append([
            f.change_type.title(),
            f"{f.clause_id_old or '—'} / {f.old_page if f.old_text else '—'}",
            f"{f.clause_id_new or '—'} / {f.new_page if f.new_text else '—'}",
            f"{f.risk_level} ({f.risk_score}/100)"
        ])
    table = Table(data, repeatRows=1, colWidths=[65, 130, 130, 105])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#10243d")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#cbd5e1")),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f1f5f9")])
    ]))
    story.append(table)
    for f in findings:
        story += [
            Spacer(1, 8),
            Paragraph(f"{f.change_type.title()} – {escape(f.clause_id_old or f.clause_id_new)}", styles["Heading3"]),
            Paragraph("<b>Old:</b> " + escape(f.old_text or "Not present"), styles["BodyText"]),
            Paragraph("<b>New:</b> " + escape(f.new_text or "Not present"), styles["BodyText"]),
            Paragraph("<b>Impact:</b> " + escape(f.impact), styles["BodyText"]),
            Paragraph("<b>Reasons:</b> " + escape(f.reasons), styles["BodyText"]),
            Paragraph("<b>Recommendation:</b> " + escape(f.recommendation), styles["BodyText"]),
        ]
    story.append(Spacer(1, 12))
    story.append(Paragraph("Decision-support output only. Not legal advice. Human review is required.", styles["Italic"]))
    doc.build(story)
    buffer.seek(0)
    return buffer
