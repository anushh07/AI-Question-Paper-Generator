from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table

def build_pdf(paper, questions, h):
    st, out = getSampleStyleSheet(), BytesIO()
    centre = ParagraphStyle("c", parent=st["Normal"], alignment=1, leading=16)
    gap = "&nbsp;" * 5
    level = [h.course, h.specialization, h.year and f"Year: {h.year}", h.semester and f"Semester: {h.semester}"]
    date = "-".join(reversed(h.date.split("-"))) or "________"
    story = [Paragraph(escape(h.college), st["Title"]), Paragraph(escape(h.exam), centre),
             Paragraph(escape(", ".join(x for x in level if x)), centre),
             Paragraph(escape(f"Subject: {h.subject_name} ({h.subject_code})"), centre),
             Paragraph(gap.join(escape(x) for x in [f"Date: {date}", f"Day: {h.day or '________'}", f"Duration: {h.duration}", f"Maximum marks: {paper.total_marks}"]), centre),
             Spacer(1, 8), Paragraph("Instructions: " + escape(h.instructions).replace("\n", "<br/>"), st["Normal"])]
    number = 1
    for name, marks in (("A", lambda m: m <= 2), ("B", lambda m: 2 < m <= 5), ("C", lambda m: m > 5)):
        rows = []
        for q in (q for q in questions if marks(q.marks)):
            rows.append([f"{number}.", Paragraph(f"{escape(q.text)} (Unit {q.unit})", st["Normal"]), f"[{q.marks}]"])
            number += 1
        if rows:
            story += [Spacer(1, 12), Paragraph(f"Section {name}", st["Heading3"]),
                      Table(rows, colWidths=[30, 390, 40], style=[("VALIGN", (0,0), (-1,-1), "TOP"), ("ALIGN", (2,0), (2,-1), "RIGHT")])]
    footer = lambda c, d: c.drawCentredString(297, 25, f"Page {d.page}")
    SimpleDocTemplate(out).build(story, onFirstPage=footer, onLaterPages=footer)
    return out.getvalue()
