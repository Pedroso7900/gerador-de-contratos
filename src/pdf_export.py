"""Prefer native Office layout. Provide an offline text layout for simple DOCX files."""

import os
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer
from reportlab.platypus import Table as Grid


def simple_pdf(source, target):
    doc = Document(source)
    if (
        any(
            next(doc.element.iter(qn(tag)), None) is not None
            for tag in (
                "w:drawing",
                "w:pict",
                "w:txbxContent",
                "w:hyperlink",
                "w:sdt",
                "w:altChunk",
            )
        )
        or len(doc.sections) > 1
    ):
        raise ValueError(
            "Este modelo tem elementos avançados. Instale o LibreOffice para converter ou use um modelo simples."
        )
    story = []

    def line(text, kind="Normal"):
        size, leading, color, before, after = {
            "Title": (24, 30, "#122D47", 4, 12),
            "Heading 1": (14, 18, "#106A70", 13, 6),
            "Subtitle": (10, 14, "#126D75", 0, 9),
            "Footer": (9, 12, "#526578", 15, 0),
            "Cell": (10, 14, "#16334B", 0, 0),
        }.get(kind, (11, 16, "#213A50", 0, 7))
        style = ParagraphStyle(
            kind,
            fontName="Helvetica-Bold"
            if kind in ("Title", "Heading 1", "Subtitle")
            else "Helvetica",
            fontSize=size,
            leading=leading,
            textColor=colors.HexColor(color),
            spaceBefore=before,
            spaceAfter=after,
        )
        return (
            Paragraph(escape(text).replace("\n", "<br/>"), style)
            if text
            else Spacer(1, 10)
        )

    def blocks(container):
        for block in container.iter_inner_content():
            if isinstance(block, Table):
                rows = [[line(c.text, "Cell") for c in row.cells] for row in block.rows]
                story.append(
                    Grid(
                        rows,
                        colWidths=[487 / len(block.columns)] * len(block.columns),
                        style=[
                            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#E4F2F2")),
                            (
                                "LINEBELOW",
                                (0, 0),
                                (-1, -1),
                                0.5,
                                colors.HexColor("#CEDDE3"),
                            ),
                            ("VALIGN", (0, 0), (-1, -1), "TOP"),
                            ("TOPPADDING", (0, 0), (-1, -1), 7),
                            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                            ("LEFTPADDING", (0, 0), (-1, -1), 10),
                        ],
                    )
                )
                story.append(Spacer(1, 7))
            else:
                if block.paragraph_format.page_break_before:
                    story.append(PageBreak())
                if block.text:
                    story.append(line(block.text, block.style.name))
                if block._p.xpath('.//w:br[@w:type="page"]'):
                    story.append(PageBreak())

    section = doc.sections[0]
    if not section.header.is_linked_to_previous:
        blocks(section.header)
    blocks(doc)
    if not section.footer.is_linked_to_previous:
        blocks(section.footer)
    SimpleDocTemplate(
        str(target),
        pagesize=A4,
        leftMargin=48,
        rightMargin=48,
        topMargin=44,
        bottomMargin=44,
        title=source.stem,
    ).build(story)


def convert(source, target):
    office = shutil.which("soffice") or shutil.which("libreoffice")
    for key in ("ProgramFiles", "ProgramFiles(x86)"):
        if not office and key in os.environ:
            candidate = Path(os.environ[key]) / "LibreOffice/program/soffice.exe"
            if candidate.exists():
                office = str(candidate)
    if office:
        profile = (source.parent / "profile").resolve().as_uri()
        subprocess.run(
            [
                office,
                "-env:UserInstallation=" + profile,
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                str(target.parent),
                str(source),
            ],
            check=True,
            timeout=90,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        engine = "LibreOffice"
    else:
        simple_pdf(source, target)
        engine = "PDF simplificado"
    if not target.is_file() or not target.stat().st_size:
        raise ValueError("Falha ao converter o modelo em PDF.")
    return engine
