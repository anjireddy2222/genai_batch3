"""Generate editable DOCX and searchable, paginated PDF from the same content."""
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape
import os

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from models import Resume


def blocks(resume: Resume):
    yield "name", resume.name
    if resume.title:
        yield "title", resume.title
    contact = [resume.email, resume.phone, resume.location, *resume.links]
    if any(contact):
        yield "contact", " | ".join(filter(None, contact))
    if resume.summary:
        yield "heading", "Profile"
        yield "body", resume.summary
    if resume.experience:
        yield "heading", "Experience"
        for item in resume.experience:
            yield "subheading", " | ".join(filter(None, [item.role, item.company]))
            yield "contact", " | ".join(filter(None, [item.location, item.dates]))
            for bullet in item.bullets:
                yield "bullet", bullet
    if resume.education:
        yield "heading", "Education"
        for item in resume.education:
            yield "subheading", item.degree
            yield "contact", " | ".join(filter(None, [item.institution, item.dates]))
            if item.details:
                yield "body", item.details
    if resume.skills:
        yield "heading", "Skills"
        yield "body", " · ".join(resume.skills)
    if resume.projects:
        yield "heading", "Projects"
        for item in resume.projects:
            yield "subheading", item.name
            if item.link:
                yield "contact", item.link
            for bullet in item.bullets:
                yield "bullet", bullet
    if resume.certifications:
        yield "heading", "Certifications"
        for item in resume.certifications:
            yield "bullet", item


def create_docx(resume: Resume) -> bytes:
    document = Document()
    section = document.sections[0]
    section.page_width, section.page_height = Inches(8.27), Inches(11.69)
    section.top_margin = section.bottom_margin = Inches(0.65)
    section.left_margin = section.right_margin = Inches(0.7)
    normal = document.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(10)
    normal.paragraph_format.space_after = Pt(6)
    for kind, text in blocks(resume):
        if not text:
            continue
        p = document.add_paragraph(style="List Bullet" if kind == "bullet" else "Normal")
        run = p.add_run(text)
        if kind in ("name", "title", "heading", "subheading"):
            run.bold = kind != "title"
            p.paragraph_format.keep_with_next = True
        if kind == "name":
            run.font.size = Pt(26)
        if kind == "title":
            run.font.size = Pt(13)
        if kind == "heading":
            run.font.color.rgb = RGBColor.from_string("17695C")
            run.font.size = Pt(11)
            p.paragraph_format.space_before = Pt(12)
        if kind == "contact":
            run.font.size = Pt(9)
    output = BytesIO()
    document.save(output)
    return output.getvalue()


def pdf_fonts():
    pairs = [
        (os.getenv("PDF_FONT_PATH", ""), os.getenv("PDF_BOLD_FONT_PATH", "")),
        ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for regular, bold in pairs:
        if regular and Path(regular).is_file():
            if "Resume" not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont("Resume", regular))
                pdfmetrics.registerFont(TTFont("ResumeBold", bold if Path(bold).is_file() else regular))
            return "Resume", "ResumeBold"
    return "Helvetica", "Helvetica-Bold"


def create_pdf(resume: Resume) -> bytes:
    regular, bold = pdf_fonts()
    styles = getSampleStyleSheet()
    base = dict(fontName=regular, fontSize=10, leading=15, textColor=colors.HexColor("#243342"), spaceAfter=6, splitLongWords=True)
    definitions = {
        "body": {}, "bullet": {"leftIndent": 11, "firstLineIndent": -8},
        "name": {"fontName": bold, "fontSize": 26, "leading": 32, "keepWithNext": True},
        "title": {"fontSize": 13, "leading": 18, "keepWithNext": True},
        "contact": {"fontSize": 9, "leading": 13},
        "heading": {"fontName": bold, "spaceBefore": 13, "textColor": colors.HexColor("#17695c"), "keepWithNext": True},
        "subheading": {"fontName": bold, "keepWithNext": True},
    }
    for name, overrides in definitions.items():
        styles.add(ParagraphStyle("resume_" + name, **(base | overrides)))
    story = []
    for kind, text in blocks(resume):
        if text:
            safe = escape(text).replace("\n", "<br/>")
            story.append(Paragraph(("• " if kind == "bullet" else "") + safe, styles["resume_" + kind]))
    output = BytesIO()
    SimpleDocTemplate(output, pagesize=A4, rightMargin=50, leftMargin=50, topMargin=46, bottomMargin=46).build(story)
    return output.getvalue()
