"""Pone celulares en formato local 09… (sin +593)."""

from pathlib import Path

from docx import Document

ACTAS = [
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Acta_ILIA_GPS_compleada.docx"),
    Path(r"C:\Users\carlo\Downloads\Acta_ILIA_GPS_compleada.docx"),
]
INFS = [
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_completado.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_completado.docx"),
]


def set_para_text(para, text: str) -> None:
    if para.runs:
        para.runs[0].text = text
        for run in para.runs[1:]:
            run.text = ""
    else:
        para.add_run(text)


def set_cell(cell, text: str) -> None:
    if cell.paragraphs:
        set_para_text(cell.paragraphs[0], text)
        for p in cell.paragraphs[1:]:
            set_para_text(p, "")
    else:
        cell.text = text


def safe_save(doc: Document, path: Path) -> Path:
    try:
        doc.save(str(path))
        return path
    except PermissionError:
        alt = path.with_name(path.stem + "_celulares.docx")
        doc.save(str(alt))
        return alt


def update_acta(path: Path) -> None:
    doc = Document(str(path))
    t0 = doc.tables[0]
    set_cell(
        t0.rows[1].cells[1],
        "Carlos Chile\nC.I.: 1315125870\ne1315125870@live.uleam.edu.ec\nCelular: 0997426572",
    )
    set_cell(
        t0.rows[2].cells[1],
        "Luis Figueroa\nC.I.: 2300372667\ne2300372667@live.uleam.edu.ec\nCelular: 0993646247",
    )
    set_cell(
        t0.rows[3].cells[1],
        "Bryan Steven Menoscal Santana\nC.I.: 13168187\ne13168187@live.uleam.edu.ec\nCelular: 0997399441",
    )
    set_cell(
        t0.rows[4].cells[1],
        "Miquel Leopoldo Muñiz\nC.I.: 1313618686\ne1313618686@live.uleam.edu.ec\nCelular: 0992568789",
    )

    t2 = doc.tables[2]
    set_cell(
        t2.rows[1].cells[0],
        "Líder del proyecto\nCarlos Chile\n"
        "C.I.: 1315125870\n"
        "E–mail: e1315125870@live.uleam.edu.ec\n"
        "Celular: 0997426572",
    )
    set_cell(
        t2.rows[3].cells[0],
        "Desarrollador 2\nLuis Figueroa\n"
        "C.I.: 2300372667\n"
        "E–mail: e2300372667@live.uleam.edu.ec\n"
        "Celular: 0993646247",
    )
    set_cell(
        t2.rows[3].cells[3],
        "Desarrollador 3\nBryan Steven Menoscal Santana\n"
        "C.I.: 13168187\n"
        "E–mail: e13168187@live.uleam.edu.ec\n"
        "Celular: 0997399441",
    )
    set_cell(
        t2.rows[5].cells[0],
        "Desarrollador 4\nMiquel Leopoldo Muñiz\n"
        "C.I.: 1313618686\n"
        "E–mail: e1313618686@live.uleam.edu.ec\n"
        "Celular: 0992568789",
    )
    out = safe_save(doc, path)
    print(f"OK ACTA {out}")


def update_inf(path: Path) -> None:
    doc = Document(str(path))
    set_para_text(
        doc.paragraphs[17],
        "LÍDER DEL GRUPO: Carlos Chile — e1315125870@live.uleam.edu.ec — C.I. 1315125870 — Cel. 0997426572",
    )
    set_para_text(
        doc.paragraphs[18],
        "Luis Figueroa — e2300372667@live.uleam.edu.ec — C.I. 2300372667 — Cel. 0993646247",
    )
    set_para_text(
        doc.paragraphs[19],
        "Bryan Steven Menoscal Santana — e13168187@live.uleam.edu.ec — C.I. 13168187 — Cel. 0997399441",
    )
    set_para_text(
        doc.paragraphs[20],
        "Miquel Leopoldo Muñiz — e1313618686@live.uleam.edu.ec — C.I. 1313618686 — Cel. 0992568789",
    )
    set_cell(
        doc.tables[0].rows[4].cells[1],
        "1) Carlos Chile (líder) — C.I. 1315125870 — e1315125870@live.uleam.edu.ec — Cel. 0997426572. "
        "2) Luis Figueroa — C.I. 2300372667 — e2300372667@live.uleam.edu.ec — Cel. 0993646247. "
        "3) Bryan Steven Menoscal Santana — C.I. 13168187 — e13168187@live.uleam.edu.ec — Cel. 0997399441. "
        "4) Miquel Leopoldo Muñiz — C.I. 1313618686 — e1313618686@live.uleam.edu.ec — Cel. 0992568789.",
    )
    out = safe_save(doc, path)
    print(f"OK INF {out}")


def main() -> None:
    for p in ACTAS:
        if p.exists():
            update_acta(p)
    for p in INFS:
        if p.exists():
            update_inf(p)


if __name__ == "__main__":
    main()
