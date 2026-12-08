"""Carátula en una sola página + tamaños de letra académicos."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Twips
from docx.text.paragraph import Paragraph

SRC = Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_estructurado.docx")
OUT = Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_final.docx")
OUT_DL = Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_final.docx")

URL = "https://ilia-nu.vercel.app"

MIEMBROS = [
    ("Líder", "Carlos Chile", "1315125870", "e1315125870@live.uleam.edu.ec", "0997426572"),
    ("Integrante", "Luis Figueroa", "2300372667", "e2300372667@live.uleam.edu.ec", "0993646247"),
    ("Integrante", "Bryan Steven Menoscal Santana", "13168187", "e13168187@live.uleam.edu.ec", "0997399441"),
    ("Integrante", "Miquel Leopoldo Muñiz", "1313618686", "e1313618686@live.uleam.edu.ec", "0992568789"),
]


def set_run_font(run, *, size=11, bold=False, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold


def clear_para(para: Paragraph) -> None:
    for run in para.runs:
        run.text = ""
    if not para.runs:
        para.add_run("")


def write_para(
    para: Paragraph,
    text: str,
    *,
    size=11,
    bold=False,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    space_before=0,
    space_after=4,
    line=1.15,
) -> None:
    clear_para(para)
    run = para.runs[0] if para.runs else para.add_run("")
    run.text = text
    set_run_font(run, size=size, bold=bold)
    para.alignment = align
    pf = para.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line


def add_page_break_after(para: Paragraph) -> None:
    """Insert page break after paragraph using w:br type=page in a new run."""
    run = para.add_run()
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "page")
    run._r.append(br)


def set_style_font(doc: Document, style_name: str, size: int, bold: bool = True) -> None:
    try:
        style = doc.styles[style_name]
    except KeyError:
        return
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    style.font.bold = bold
    if style.element.rPr is not None:
        rfonts = style.element.rPr.rFonts
        if rfonts is not None:
            rfonts.set(qn("w:eastAsia"), "Times New Roman")


def compact_body(doc: Document) -> None:
    for para in doc.paragraphs:
        style = para.style.name if para.style is not None else "Normal"
        if style.startswith("Heading 1"):
            para.paragraph_format.space_before = Pt(12)
            para.paragraph_format.space_after = Pt(6)
            for run in para.runs:
                set_run_font(run, size=14, bold=True)
        elif style.startswith("Heading 2"):
            para.paragraph_format.space_before = Pt(8)
            para.paragraph_format.space_after = Pt(4)
            for run in para.runs:
                set_run_font(run, size=12, bold=True)
        elif style.startswith("List"):
            para.paragraph_format.space_before = Pt(0)
            para.paragraph_format.space_after = Pt(2)
            para.paragraph_format.line_spacing = 1.1
            for run in para.runs:
                set_run_font(run, size=11, bold=False)
        else:
            # skip cover paragraphs (handled separately by index)
            for run in para.runs:
                if run.font.size is None or run.font.size > Pt(16):
                    continue
                set_run_font(run, size=11, bold=bool(run.bold))


def format_tables(doc: Document) -> None:
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    para.paragraph_format.space_before = Pt(0)
                    para.paragraph_format.space_after = Pt(2)
                    para.paragraph_format.line_spacing = 1.0
                    for run in para.runs:
                        set_run_font(run, size=10, bold=bool(run.bold))


def rebuild_cover(doc: Document) -> None:
    """Reescribe párrafos 0..22 como carátula compacta de una página."""
    # University header
    write_para(doc.paragraphs[0], "UNIVERSIDAD LAICA “ELOY ALFARO” DE MANABÍ", size=13, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2, line=1.0)
    write_para(doc.paragraphs[1], "FACULTAD DE CIENCIAS DE LA VIDA Y TECNOLOGÍAS", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2, line=1.0)
    write_para(doc.paragraphs[2], "CARRERA DE INGENIERÍA DE SOFTWARE", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2, line=1.0)
    write_para(doc.paragraphs[3], "GESTIÓN DE PROYECTOS DE SOFTWARE", size=11, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=2, line=1.0)
    write_para(doc.paragraphs[4], "OCTAVO SEMESTRE 2026(2)  ·  PARALELO A", size=10, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=8, line=1.0)

    # empty spacer para 5 if exists
    if len(doc.paragraphs) > 5:
        write_para(doc.paragraphs[5], "", size=8, space_before=0, space_after=0, line=1.0)

    write_para(
        doc.paragraphs[7],
        "INFORME TÉCNICO DEL PROYECTO DE DESARROLLO DE SOFTWARE",
        size=12,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=4,
        space_after=6,
        line=1.1,
    )
    write_para(
        doc.paragraphs[8],
        "Proyecto: ILIA — Plataforma de formación y certificación en Inteligencia Artificial",
        size=11,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=0,
        space_after=4,
        line=1.1,
    )

    # reuse 10/11 for client + url compact
    write_para(
        doc.paragraphs[10],
        "Cliente: Dirección de Educación Complementaria — Alcaldía de Manta (Eduardo Calvache)",
        size=10,
        bold=False,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=0,
        space_after=2,
        line=1.05,
    )
    write_para(
        doc.paragraphs[11],
        f"Demo: {URL}",
        size=10,
        bold=False,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=0,
        space_after=8,
        line=1.05,
    )

    write_para(doc.paragraphs[13], "DOCENTE", size=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=1, line=1.0)
    write_para(
        doc.paragraphs[14],
        "Ing. Carlos Eduardo Anchundia Betancourt Mg. Sc.",
        size=10,
        bold=False,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=0,
        space_after=8,
        line=1.0,
    )

    write_para(doc.paragraphs[16], "GRUPO 1", size=10, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=4, line=1.0)

    # Members compact — one line each
    member_paras = [17, 18, 19, 20]
    for idx, (rol, nombre, ci, email, cel) in zip(member_paras, MIEMBROS):
        label = "Líder" if rol == "Líder" else "Integrante"
        write_para(
            doc.paragraphs[idx],
            f"{label}: {nombre}  |  C.I. {ci}  |  {email}  |  Cel. {cel}",
            size=9,
            bold=False,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            space_before=0,
            space_after=2,
            line=1.0,
        )

    write_para(
        doc.paragraphs[21],
        "Reunión de acuerdos con el cliente: Google Meet · 13/10/2026 · 16:00",
        size=9,
        bold=False,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=6,
        space_after=2,
        line=1.0,
    )
    write_para(
        doc.paragraphs[22],
        "Manta — Ecuador, 2026",
        size=10,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=8,
        space_after=0,
        line=1.0,
    )
    add_page_break_after(doc.paragraphs[22])

    # Clear leftover empty-looking cover slots if any between
    for i in (5, 6, 9, 12, 15):
        if i < len(doc.paragraphs):
            # don't wipe section titles; only empty-ish cover leftovers
            if doc.paragraphs[i].style.name == "Normal" and (
                not doc.paragraphs[i].text.strip()
                or doc.paragraphs[i].text.strip().startswith("PARALELO")
                or "ENLACE" in doc.paragraphs[i].text.upper()
                or "DIRECCIÓN WEB" in doc.paragraphs[i].text.upper()
            ):
                if i in (5, 6, 9, 12, 15):
                    write_para(doc.paragraphs[i], "", size=6, space_before=0, space_after=0, line=1.0)


def set_margins(doc: Document) -> None:
    for section in doc.sections:
        section.top_margin = Twips(850)  # ~1.5 cm
        section.bottom_margin = Twips(850)
        section.left_margin = Twips(1134)  # ~2 cm
        section.right_margin = Twips(1134)


def main() -> None:
    doc = Document(str(SRC))
    set_margins(doc)
    set_style_font(doc, "Normal", 11, bold=False)
    set_style_font(doc, "Heading 1", 14, bold=True)
    set_style_font(doc, "Heading 2", 12, bold=True)
    set_style_font(doc, "List Bullet", 11, bold=False)

    rebuild_cover(doc)
    compact_body(doc)
    format_tables(doc)

    # Ensure section 1 starts clean after page break
    if len(doc.paragraphs) > 23 and doc.paragraphs[23].text.strip().startswith("1."):
        doc.paragraphs[23].paragraph_format.space_before = Pt(0)

    for path in (OUT, OUT_DL):
        try:
            doc.save(str(path))
            print(f"OK {path}")
        except PermissionError:
            alt = path.with_name(path.stem + "_v2.docx")
            doc.save(str(alt))
            print(f"OK {alt}")


if __name__ == "__main__":
    main()
