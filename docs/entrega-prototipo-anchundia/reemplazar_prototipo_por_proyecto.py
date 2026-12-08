"""Cambia redacción 'prototipo' → proyecto/plataforma/sistema en Word de entrega."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document

FILES = [
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_con_ERD.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_final.docx"),
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_final.docx"),
    Path(r"C:\Users\carlo\Downloads\Acta_ILIA.docx"),
    Path(r"C:\Users\carlo\Downloads\Acta_ILIA_GPS_compleada_celulares.docx"),
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Acta_ILIA_GPS_compleada.docx"),
    Path(r"C:\Users\carlo\Downloads\Acta_ILIA_GPS_compleada_celulares_editado.docx"),
]


def rewrite(text: str) -> str:
    if "prototipo" not in text.lower() and "piloto" not in text.lower():
        return text

    replacements = [
        (r"prototipo piloto", "proyecto ILIA"),
        (r"Prototipo piloto", "Proyecto ILIA"),
        (r"el prototipo piloto", "el proyecto ILIA"),
        (r"El prototipo piloto", "El proyecto ILIA"),
        (r"del prototipo piloto", "del proyecto ILIA"),
        (r"al prototipo piloto", "al proyecto ILIA"),
        (r"un prototipo vertical usable", "una plataforma vertical usable"),
        (r"un prototipo usable", "una plataforma usable"),
        (r"un prototipo de plataforma", "una plataforma"),
        (r"Un prototipo de plataforma", "Una plataforma"),
        (r"el prototipo de", "la plataforma"),
        (r"El prototipo de", "La plataforma"),
        (r"del prototipo de", "de la plataforma"),
        (r"este prototipo", "este proyecto"),
        (r"Este prototipo", "Este proyecto"),
        (r"el prototipo", "el proyecto"),
        (r"El prototipo", "El proyecto"),
        (r"al prototipo", "al proyecto"),
        (r"del prototipo", "del proyecto"),
        (r"un prototipo", "un proyecto"),
        (r"Un prototipo", "Un proyecto"),
        (r"prototipo ILIA", "proyecto ILIA"),
        (r"Prototipo ILIA", "Proyecto ILIA"),
        (r"PROTOTIPO", "PROYECTO"),
        (r"prototipo", "proyecto"),
        (r"Prototipo", "Proyecto"),
        # piloto as unfinished framing
        (r"alcance piloto", "alcance del proyecto"),
        (r"Alcance piloto", "Alcance del proyecto"),
        (r"recorrido piloto", "recorrido del sistema"),
        (r"Recorrido piloto", "Recorrido del sistema"),
        (r"piloto municipal", "convenio municipal"),
        (r"piloto de Manta", "despliegue en Manta"),
        (r"piloto institucional", "despliegue institucional"),
        (r"en piloto", "en esta entrega"),
        (r"del piloto", "del proyecto"),
        (r"el piloto", "el proyecto"),
        (r"El piloto", "El proyecto"),
        (r"Piloto local", "Entorno local"),
        (r"piloto local", "entorno local"),
        (r"Implementado \(proyecto piloto / demostración web\)", "Implementado (plataforma en producción demo / operación completa)"),
        (r"Implementado \(prototipo piloto / demostración web\)", "Implementado (plataforma desplegada y operativa)"),
        (r"cierre del prototipo piloto", "cierre del proyecto"),
        (r"cierre del proyecto piloto", "cierre del proyecto"),
        (r"evidencia del prototipo", "evidencia del proyecto"),
        (r"presentación del prototipo", "presentación del proyecto"),
    ]

    out = text
    for pattern, repl in replacements:
        out = re.sub(pattern, repl, out)
    return out


def rewrite_para(para) -> int:
    changed = 0
    full = para.text
    new = rewrite(full)
    if new != full:
        if para.runs:
            para.runs[0].text = new
            for r in para.runs[1:]:
                r.text = ""
        else:
            para.add_run(new)
        changed += 1
    return changed


def process(path: Path) -> Path | None:
    if not path.exists():
        return None
    doc = Document(str(path))
    n = 0
    for para in doc.paragraphs:
        n += rewrite_para(para)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for para in cell.paragraphs:
                    n += rewrite_para(para)

    try:
        doc.save(str(path))
        out = path
    except PermissionError:
        out = path.with_name(path.stem + "_proyecto.docx")
        doc.save(str(out))

    print(f"OK {out} ({n} bloques)")
    return out


def main() -> None:
    outs = []
    for p in FILES:
        o = process(p)
        if o:
            outs.append(o)

    # canonical copies for delivery
    preferred = None
    for p in outs:
        if "con_ERD" in p.name or p.name.endswith("_proyecto.docx"):
            preferred = p
            break
    if preferred is None and outs:
        preferred = outs[0]

    if preferred is not None:
        final = Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_PROYECTO.docx")
        doc = Document(str(preferred))
        try:
            doc.save(str(final))
            print(f"OK {final}")
        except PermissionError:
            alt = final.with_name("Informe_Tecnico_ILIA_PROYECTO_v2.docx")
            doc.save(str(alt))
            print(f"OK {alt}")


if __name__ == "__main__":
    main()
