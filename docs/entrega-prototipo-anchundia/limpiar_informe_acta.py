"""Quita resaltado amarillo y actualiza reunión: Google Meet 13/10/2026 16:00."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml.ns import qn

INF = Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_completado_celulares.docx")
ACTA_CANDIDATES = [
    Path(r"C:\Users\carlo\Downloads\Acta_ILIA_GPS_compleada_celulares.docx"),
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Acta_ILIA_GPS_compleada.docx"),
    Path(r"C:\Users\carlo\Downloads\Acta_ILIA_GPS_compleada.docx"),
]

FECHA = "13/10/2026"
HORA = "16:00"
MEDIO = "Google Meet"


def set_para_text(para, text: str) -> None:
    if para.runs:
        para.runs[0].text = text
        for run in para.runs[1:]:
            run.text = ""
    else:
        para.add_run(text)


def clear_highlights(doc: Document) -> int:
    n = 0
    def clear_run(run) -> None:
        nonlocal n
        if run.font.highlight_color is not None:
            run.font.highlight_color = None
            n += 1
        # underline sometimes left as emphasis with yellow - user said subrayado amarillo
        # only clear if yellow highlight was the issue; keep normal underline unless yellow
        rpr = run._r.get_or_add_rPr()
        # remove highlight element if present
        for child in list(rpr):
            if child.tag == qn("w:highlight"):
                rpr.remove(child)
                n += 1

    for para in doc.paragraphs:
        for run in para.runs:
            clear_run(run)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    for run in para.runs:
                        clear_run(run)
                # clear cell shading if yellow-ish
                tc_pr = cell._tc.get_or_add_tcPr()
                shd = tc_pr.find(qn("w:shd"))
                if shd is not None:
                    fill = (shd.get(qn("w:fill")) or "").upper()
                    if fill in {"FFFF00", "FFEB9C", "FFFF99", "FCE4D6", "FFF2CC", "YELLOW"} or fill.startswith("FF"):
                        # only clear obvious yellow/cream highlights, not brand blues
                        if fill in {"FFFF00", "FFEB9C", "FFFF99", "FFF2CC", "FAE405", "FFD966", "FFE699"}:
                            tc_pr.remove(shd)
                            n += 1
    return n


def safe_save(doc: Document, path: Path) -> Path:
    try:
        doc.save(str(path))
        return path
    except PermissionError:
        alt = path.with_name(path.stem + "_editado.docx")
        doc.save(str(alt))
        return alt


def update_informe(path: Path) -> Path:
    doc = Document(str(path))
    cleared = clear_highlights(doc)

    # Fecha elaboración / actualización si siguen genéricas
    tg = doc.tables[0]
    for ri, row in enumerate(tg.rows):
        label = row.cells[0].text.strip().lower()
        val = row.cells[1].text.strip()
        if "fecha de elaboración" in label or "fecha de actualizaci" in label:
            if val in {"DD/MM/AAAA", "03/12/2026", ""} or "DD/MM" in val:
                set_para_text(row.cells[1].paragraphs[0], FECHA)
        if "código del proyecto" in label and not val.strip():
            set_para_text(row.cells[1].paragraphs[0], "IT-PDS-GPS-G1")

    # Añadir mención de la reunión con cliente si hay párrafo de contexto
    for para in doc.paragraphs:
        if para.text.startswith("Contexto:"):
            set_para_text(
                para,
                "Contexto: capacitaciones docentes en horario extendido; necesidad de continuidad digital "
                f"tras charlas presenciales de IA. Reunión de acuerdos con el cliente: {MEDIO}, "
                f"{FECHA}, inicio {HORA}.",
            )
            break

    # Control de versiones fechas
    if len(doc.tables) > 8:
        tv = doc.tables[8]
        for ri in range(1, min(4, len(tv.rows))):
            if tv.rows[ri].cells[1].text.strip() in {"DD/MM/AAAA", "03/12/2026"}:
                set_para_text(tv.rows[ri].cells[1].paragraphs[0], FECHA)

    out = safe_save(doc, path)
    print(f"INF cleared={cleared} -> {out}")
    return out


def update_acta(path: Path) -> Path:
    doc = Document(str(path))
    cleared = clear_highlights(doc)

    # Encabezado proyecto / fecha / hora / medio
    for para in doc.paragraphs:
        if "Proyecto:" in para.text and "Código:" in para.text:
            # rebuild header block
            lines = para.text.splitlines()
            proyecto = next((l for l in lines if l.startswith("Proyecto:")), "Proyecto: ILIA — Plataforma de formación y certificación en Inteligencia Artificial")
            codigo = next((l for l in lines if l.startswith("Código:")), "Código: [ACD-GPS-G1-001]  G1 = número del grupo")
            set_para_text(
                para,
                f"{proyecto}\n{codigo}\nFecha: [{FECHA}]\nHora: [{HORA}]\nLugar / Medio: [{MEDIO}]",
            )
            break

    out = safe_save(doc, path)
    print(f"ACTA cleared={cleared} -> {out}")
    return out


def main() -> None:
    if INF.exists():
        update_informe(INF)
    else:
        print(f"MISSING {INF}")

    for p in ACTA_CANDIDATES:
        if p.exists():
            update_acta(p)
            break
    else:
        print("MISSING ACTA")


if __name__ == "__main__":
    main()
