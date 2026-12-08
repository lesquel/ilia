"""Actualiza cédulas y correos institucionales en Acta e Informe."""

from pathlib import Path

from docx import Document

PATHS_ACTA = [
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Acta_ILIA_GPS_compleada.docx"),
    Path(r"C:\Users\carlo\Downloads\Acta_ILIA_GPS_compleada.docx"),
]
PATHS_INF = [
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_completado.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_completado.docx"),
]

MEMBERS = {
    "carlos": {
        "full": "Carlos Chile",
        "email": "e1315125870@live.uleam.edu.ec",
        "ci": "1315125870",
    },
    "luis": {
        "full": "Luis Figueroa",
        "email": "e2300372667@live.uleam.edu.ec",
        "ci": "2300372667",
    },
    "bryan": {
        "full": "Bryan Steven Menoscal Santana",
        "email": "e13168187@live.uleam.edu.ec",
        "ci": "13168187",
    },
    "miquel": {
        "full": "Miquel Leopoldo Muñiz",
        "email": "e1313618686@live.uleam.edu.ec",
        "ci": "1313618686",
    },
}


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


def update_acta(path: Path) -> None:
    doc = Document(str(path))
    t0 = doc.tables[0]
    rows = [
        ("1", MEMBERS["carlos"], "Director del proyecto (líder) · experiencia de estudio, certificados PDF, foro"),
        ("2", MEMBERS["luis"], "Desarrollador frontend/cliente · recorrido UI, laboratorio, paneles instructor/admin"),
        ("3", MEMBERS["bryan"], "Desarrollador backend/ops · same-host, LLM multi-proveedor, EVALs, recovery"),
        ("4", MEMBERS["miquel"], "Desarrollador contenido/media · cursos docentes, videos, mesa curricular"),
    ]
    for i, (num, m, role) in enumerate(rows, start=1):
        set_cell(t0.rows[i].cells[0], num)
        set_cell(t0.rows[i].cells[1], f"{m['full']}\nC.I.: {m['ci']}\n{m['email']}")
        set_cell(t0.rows[i].cells[2], role)

    t1 = doc.tables[1]
    set_cell(
        t1.rows[5].cells[2],
        "Cliente: Eduardo Calvache (Dirección de Educación Complementaria). "
        f"Equipo: {MEMBERS['carlos']['full']} (líder); "
        f"{MEMBERS['luis']['full']}; "
        f"{MEMBERS['bryan']['full']}; "
        f"{MEMBERS['miquel']['full']}.",
    )

    t2 = doc.tables[2]
    set_cell(
        t2.rows[1].cells[0],
        f"Líder del proyecto\n{MEMBERS['carlos']['full']}\n"
        f"C.I.: {MEMBERS['carlos']['ci']}\n"
        f"E–mail: {MEMBERS['carlos']['email']}\n"
        f"Celular: [Completar]",
    )
    set_cell(
        t2.rows[3].cells[0],
        f"Desarrollador 2\n{MEMBERS['luis']['full']}\n"
        f"C.I.: {MEMBERS['luis']['ci']}\n"
        f"E–mail: {MEMBERS['luis']['email']}\n"
        f"Celular: [Completar]",
    )
    set_cell(
        t2.rows[3].cells[3],
        f"Desarrollador 3\n{MEMBERS['bryan']['full']}\n"
        f"C.I.: {MEMBERS['bryan']['ci']}\n"
        f"E–mail: {MEMBERS['bryan']['email']}\n"
        f"Celular: [Completar]",
    )
    set_cell(
        t2.rows[5].cells[0],
        f"Desarrollador 4\n{MEMBERS['miquel']['full']}\n"
        f"C.I.: {MEMBERS['miquel']['ci']}\n"
        f"E–mail: {MEMBERS['miquel']['email']}\n"
        f"Celular: [Completar]",
    )
    # Observaciones: refresh member list if present
    for para in doc.paragraphs:
        if "Integrantes del grupo:" in para.text:
            set_para_text(
                para,
                para.text.split("Integrantes del grupo:")[0]
                + "Integrantes del grupo: "
                + ", ".join(m["full"] for m in MEMBERS.values())
                + ". Prototipo: https://ilia-nu.vercel.app.",
            )
            break

    doc.save(str(path))
    print(f"OK ACTA {path}")


def update_informe(path: Path) -> None:
    doc = Document(str(path))
    set_para_text(
        doc.paragraphs[17],
        f"LÍDER DEL GRUPO: {MEMBERS['carlos']['full']} — {MEMBERS['carlos']['email']} — C.I. {MEMBERS['carlos']['ci']}",
    )
    set_para_text(
        doc.paragraphs[18],
        f"{MEMBERS['luis']['full']} — {MEMBERS['luis']['email']} — C.I. {MEMBERS['luis']['ci']}",
    )
    set_para_text(
        doc.paragraphs[19],
        f"{MEMBERS['bryan']['full']} — {MEMBERS['bryan']['email']} — C.I. {MEMBERS['bryan']['ci']}",
    )
    set_para_text(
        doc.paragraphs[20],
        f"{MEMBERS['miquel']['full']} — {MEMBERS['miquel']['email']} — C.I. {MEMBERS['miquel']['ci']}",
    )

    tg = doc.tables[0]
    set_cell(
        tg.rows[4].cells[1],
        (
            f"1) {MEMBERS['carlos']['full']} (líder) — C.I. {MEMBERS['carlos']['ci']} — {MEMBERS['carlos']['email']}. "
            f"2) {MEMBERS['luis']['full']} — C.I. {MEMBERS['luis']['ci']} — {MEMBERS['luis']['email']}. "
            f"3) {MEMBERS['bryan']['full']} — C.I. {MEMBERS['bryan']['ci']} — {MEMBERS['bryan']['email']}. "
            f"4) {MEMBERS['miquel']['full']} — C.I. {MEMBERS['miquel']['ci']} — {MEMBERS['miquel']['email']}."
        ),
    )
    doc.save(str(path))
    print(f"OK INF {path}")


def main() -> None:
    for p in PATHS_ACTA:
        if p.exists():
            update_acta(p)
        else:
            print(f"MISSING {p}")
    for p in PATHS_INF:
        if p.exists():
            update_informe(p)
        else:
            print(f"MISSING {p}")


if __name__ == "__main__":
    main()
