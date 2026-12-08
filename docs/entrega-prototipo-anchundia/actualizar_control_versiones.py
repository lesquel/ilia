"""Sección 17 Control de versiones = historial Git del software ILIA."""

from pathlib import Path

from docx import Document

CANDIDATES = [
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_final.docx"),
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_final.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_estructurado.docx"),
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_estructurado.docx"),
]

OUT_DIR = Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia")
OUT_DL = Path(r"C:\Users\carlo\Downloads")

# Hitos reales del repositorio (git log)
# Columnas plantilla: Versión | Fecha | Autor | Descripción del cambio | Aprobado por
COMMITS = [
    (
        "006e724",
        "08/09/2026",
        "Luis Figueroa",
        "Inicio del repositorio ILIA (scaffold inicial).",
        "Carlos Chile",
    ),
    (
        "bf4db8f / 42c5a24",
        "08/09/2026",
        "Luis Figueroa",
        "Esqueleto API FastAPI y cliente Expo con design system del mockup.",
        "Carlos Chile",
    ),
    (
        "5d7b56a",
        "08/09/2026",
        "Luis Figueroa",
        "Autenticación: cookies httpOnly (web) y bearer (nativo).",
        "Carlos Chile",
    ),
    (
        "e15b273 / fe76daf",
        "14-15/09/2026",
        "Miquel Leopoldo Muñiz",
        "Landing e identidad visual del instituto; base pedagógica del producto.",
        "Carlos Chile",
    ),
    (
        "25c9680",
        "21/09/2026",
        "Bryan Steven Menoscal Santana",
        "PRD/TRD ILIA v0.2 y stack verificado.",
        "Carlos Chile",
    ),
    (
        "cad0275",
        "21/09/2026",
        "Bryan Steven Menoscal Santana",
        "Piloto same-host, almacenamiento y LLM multi-proveedor listo.",
        "Carlos Chile",
    ),
    (
        "69847b1 / 6b0bd64",
        "21/09/2026",
        "Bryan Steven Menoscal Santana",
        "Reglas EVALs: stub no certifica; idempotencia al enviar al laboratorio.",
        "Carlos Chile",
    ),
    (
        "2556f34 / ce24e67",
        "13/10–30/11/2026",
        "Carlos Chile / Luis Figueroa",
        "Certificados: verificación pública, PDF imprimible y logros.",
        "Carlos Chile",
    ),
    (
        "3ee4990 / d065609",
        "23/10/2026",
        "Carlos Chile",
        "Foro por cohorte/módulo y perfiles de comunidad.",
        "Carlos Chile",
    ),
    (
        "d30a314 / afca615",
        "09-10/11/2026",
        "Miquel Leopoldo Muñiz",
        "Curso «IA para docentes» con videos y narración.",
        "Carlos Chile",
    ),
    (
        "8c5bf2c / 28d0b3e / 9e5facc",
        "21/11/2026",
        "Luis Figueroa",
        "Rediseño cliente: home, catálogo, lab e instructor/admin.",
        "Carlos Chile",
    ),
    (
        "b44813a / 3b0e375",
        "19/11/2026",
        "Bryan Steven Menoscal Santana",
        "Fallback de evaluación LLM cuando el proveedor principal falla.",
        "Carlos Chile",
    ),
    (
        "37299de",
        "22/11/2026",
        "Miquel Leopoldo Muñiz",
        "Deploy a Vercel en producción tras CI en main.",
        "Carlos Chile",
    ),
    (
        "680a24d",
        "30/11/2026",
        "Carlos Chile",
        "Cierre de alcance del piloto y entrega de certificados (HEAD reciente).",
        "Carlos Chile",
    ),
]


def set_text(para, text: str) -> None:
    if para.runs:
        para.runs[0].text = text
        for run in para.runs[1:]:
            run.text = ""
    else:
        para.add_run(text)


def set_cell(cell, text: str) -> None:
    if cell.paragraphs:
        set_text(cell.paragraphs[0], text)
        for p in cell.paragraphs[1:]:
            set_text(p, "")
    else:
        cell.text = text


def ensure_rows(table, n_data: int) -> None:
    from copy import deepcopy

    while len(table.rows) < n_data + 1:
        table._tbl.append(deepcopy(table.rows[-1]._tr))


def update(path: Path) -> Path:
    doc = Document(str(path))

    # Intro textual de la sección 17 si existe el heading
    for para in doc.paragraphs:
        if para.text.strip().startswith("17. Control de versiones"):
            # ensure next normal/list paragraphs explain software VCS
            break

    # Insert/replace explanatory paragraph after heading 17
    for i, para in enumerate(doc.paragraphs):
        if para.text.strip().startswith("17. Control de versiones"):
            # If the following paragraph is empty or document-oriented, rewrite nearby
            # We'll add note by rewriting any leftover doc-version wording in tables only
            # and inject a short intro into paragraph after if it's not a table caption
            if i + 1 < len(doc.paragraphs):
                nxt = doc.paragraphs[i + 1]
                if not nxt.text.strip().startswith("16.") and "Anexo" not in nxt.text:
                    # only rewrite if it's not another heading
                    if not nxt.style.name.startswith("Heading"):
                        set_text(
                            nxt,
                            "Esta sección registra el control de versiones del software ILIA "
                            "(repositorio Git), no del documento. Se listan commits e hitos "
                            "desde el inicio del proyecto hasta el cierre del prototipo piloto. "
                            "Historial completo: aproximadamente 280 commits en main.",
                        )
            break

    # Table 8 is control de versiones in the template
    tv = doc.tables[8]
    # Header
    headers = ("Commit / versión", "Fecha", "Autor", "Descripción del cambio (software)", "Aprobado por")
    for j, h in enumerate(headers):
        set_cell(tv.rows[0].cells[j], h)

    ensure_rows(tv, len(COMMITS))
    for i, row in enumerate(COMMITS, start=1):
        for j, val in enumerate(row):
            set_cell(tv.rows[i].cells[j], val)

    # Clear leftover empty rows beyond commits
    for i in range(len(COMMITS) + 1, len(tv.rows)):
        for cell in tv.rows[i].cells:
            set_cell(cell, "")

    # Also fix anexos line that said "control de versiones de este informe"
    for para in doc.paragraphs:
        if "Registro de cambios" in para.text and "informe" in para.text.lower():
            set_text(
                para,
                "Registro de cambios: historial Git del repositorio ILIA (commits y pull requests).",
            )

    try:
        doc.save(str(path))
        out = path
    except PermissionError:
        out = path.with_name(path.stem + "_git_versions.docx")
        doc.save(str(out))

    # copy to downloads/final names
    final = OUT_DL / "Informe_Tecnico_ILIA_GPS_final.docx"
    repo = OUT_DIR / "Informe_Tecnico_ILIA_GPS_final.docx"
    for dest in (final, repo):
        try:
            doc.save(str(dest))
        except PermissionError:
            alt = dest.with_name(dest.stem + "_git_versions.docx")
            doc.save(str(alt))
            print(f"OK {alt}")
        else:
            print(f"OK {dest}")
    print(f"OK source {out}")
    return out


def main() -> None:
    for p in CANDIDATES:
        if p.exists():
            update(p)
            return
    raise SystemExit("No se encontró el informe para actualizar.")


if __name__ == "__main__":
    main()
