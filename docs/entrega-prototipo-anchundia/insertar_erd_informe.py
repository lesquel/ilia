"""Genera diagrama ER legible de ILIA e lo inserta en §11.1 del informe."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

CAPTURA_DIR = Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\capturas")
ERD_PNG = CAPTURA_DIR / "erd-ilia.png"

DOC_CANDIDATES = [
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_PROYECTO_v2.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_PROYECTO.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_final.docx"),
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_final.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_con_ERD.docx"),
]

DOMAINS = {
    "identidad": "#1B4F8A",
    "catalogo": "#0F6B4C",
    "aprendizaje": "#7A3E0C",
    "evaluacion": "#6B2D5B",
    "comunidad": "#3D4A5C",
}


def draw_erd(path: Path) -> None:
    """ERD por columnas: pocas flechas locales, FKs legibles dentro de cada caja."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(15, 9.6), dpi=200)
    ax.set_xlim(0, 150)
    ax.set_ylim(0, 104)
    ax.axis("off")
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")

    # Columnas de dominio (fondos suaves)
    bands = [
        (2, 28, "#E8F1FF", "1. Identidad"),
        (32, 30, "#E6F5EE", "2. Catálogo"),
        (64, 32, "#F8EFE4", "3. Aprendizaje"),
        (98, 24, "#F5E8F1", "4. Evaluación"),
        (124, 24, "#ECEFF3", "5. Comunidad"),
    ]
    for x, w, fill, title in bands:
        ax.add_patch(Rectangle((x, 6), w, 86, facecolor=fill, edgecolor="none", alpha=0.55, zorder=0))
        ax.text(x + w / 2, 90.5, title, ha="center", va="bottom", fontsize=10,
                fontweight="bold", color="#1A1F2A", family="DejaVu Sans", zorder=1)

    # (x, y, w, h, dominio, titulo, tabla, attrs)
    entities = {
        "user": (4, 62, 24, 22, "identidad", "Usuario", "app_user",
                 ["id  PK", "email  UK", "full_name", "role", "is_active"]),
        "cohort": (4, 28, 24, 18, "identidad", "Cohorte", "cohort",
                   ["id  PK", "name", "code  UK", "starts_on"]),
        "course": (36, 62, 24, 22, "catalogo", "Curso", "course",
                   ["id  PK", "slug  UK", "title", "level", "instructor_id → Usuario"]),
        "module": (36, 36, 24, 18, "catalogo", "Módulo", "course_module",
                   ["id  PK", "course_id → Curso", "title", "position"]),
        "lesson": (36, 10, 24, 18, "catalogo", "Lección", "lesson",
                   ["id  PK", "module_id → Módulo", "course_id → Curso", "title", "kind"]),
        "enroll": (68, 62, 26, 22, "aprendizaje", "Inscripción", "enrollment",
                   ["id  PK", "user_id → Usuario", "course_id → Curso", "cohort_id → Cohorte", "enrolled_at"]),
        "progress": (68, 36, 26, 18, "aprendizaje", "Progreso", "lesson_progress",
                     ["id  PK", "enrollment_id → Inscripción", "lesson_id → Lección", "completed_at"]),
        "cert": (68, 10, 26, 18, "aprendizaje", "Certificado", "certificate",
                 ["id  PK", "user_id → Usuario", "course_id → Curso", "code  UK", "status"]),
        "rubric": (100, 66, 22, 16, "evaluacion", "Rúbrica", "rubric",
                   ["id  PK", "name", "version"]),
        "activity": (100, 38, 22, 18, "evaluacion", "Actividad", "activity",
                     ["id  PK", "module_id → Módulo", "rubric_id → Rúbrica", "title"]),
        "sub": (100, 12, 22, 18, "evaluacion", "Entrega", "submission / evaluation",
                ["id  PK", "user_id → Usuario", "activity_id → Actividad", "score", "status"]),
        "forum": (126, 38, 22, 22, "comunidad", "Foro", "forum_thread / post",
                  ["course_id → Curso", "author_id → Usuario", "cohort_id → Cohorte"]),
    }

    def paint(key: str) -> None:
        x, y, w, h, dom, title, table, attrs = entities[key]
        color = DOMAINS[dom]
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.12,rounding_size=0.7",
            linewidth=1.35, edgecolor=color, facecolor="white", zorder=2,
        ))
        hh = 6.6
        ax.add_patch(Rectangle((x, y + h - hh), w, hh, facecolor=color, edgecolor=color, linewidth=0, zorder=3))
        ax.text(x + w / 2, y + h - 2.0, title, ha="center", va="top",
                fontsize=9.2, fontweight="bold", color="white", family="DejaVu Sans", zorder=4)
        ax.text(x + w / 2, y + h - 4.6, table, ha="center", va="top",
                fontsize=6.6, color="#E8EEF8", family="DejaVu Sans", style="italic", zorder=4)
        ax.text(x + 1.1, y + h - hh - 1.0, "\n".join(attrs), ha="left", va="top",
                fontsize=7.0, color="#1A1F2A", family="DejaVu Sans", linespacing=1.32, zorder=4)

    for k in entities:
        paint(k)

    def port(key: str, side: str):
        x, y, w, h, *_ = entities[key]
        if side == "L":
            return x, y + h / 2
        if side == "R":
            return x + w, y + h / 2
        if side == "T":
            return x + w / 2, y + h
        return x + w / 2, y

    def link(a, b, sa, sb, label, via=None, lab=None):
        p0, p1 = port(a, sa), port(b, sb)
        pts = [p0]
        if via:
            pts.extend(via)
        elif sa in ("L", "R") and sb in ("L", "R"):
            mx = (p0[0] + p1[0]) / 2
            pts += [(mx, p0[1]), (mx, p1[1])]
        elif sa in ("T", "B") and sb in ("T", "B"):
            my = (p0[1] + p1[1]) / 2
            pts += [(p0[0], my), (p1[0], my)]
        elif sa in ("L", "R"):
            pts.append((p1[0], p0[1]))
        else:
            pts.append((p0[0], p1[1]))
        pts.append(p1)
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color="#334155", lw=1.35, zorder=1, solid_capstyle="round")
        ax.annotate("", xy=pts[-1], xytext=pts[-2],
                    arrowprops=dict(arrowstyle="-|>", color="#334155", lw=1.35, mutation_scale=11),
                    zorder=2)
        mid = lab or (pts[len(pts) // 2][0] + 0.4, pts[len(pts) // 2][1] + 1.0)
        ax.text(mid[0], mid[1], label, fontsize=7.2, color="#0F172A", ha="center",
                fontweight="bold", family="DejaVu Sans", zorder=5,
                bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="#CBD5E1", linewidth=0.6))

    # Solo relaciones locales y legibles (el resto está escrito como FK en cada caja)
    link("course", "module", "B", "T", "1 : N", lab=(48, 57.5))
    link("module", "lesson", "B", "T", "1 : N", lab=(48, 31.5))
    link("user", "enroll", "R", "L", "1 : N", lab=(58, 76))
    link("course", "enroll", "R", "L", "1 : N", via=[(64, 73)], lab=(65.2, 74.2))
    link("cohort", "enroll", "R", "L", "1 : N",
         via=[(30, 37), (30, 68), (64, 68)], lab=(47, 69.2))
    link("enroll", "progress", "B", "T", "1 : N", lab=(81, 57.5))
    link("lesson", "progress", "R", "L", "1 : N", via=[(64, 19), (64, 45)], lab=(65.5, 32))
    link("enroll", "cert", "B", "T", "genera",
         via=[(81, 58), (90, 58), (90, 28)], lab=(91.5, 44))
    link("rubric", "activity", "B", "T", "1 : N", lab=(111, 59.5))
    link("activity", "sub", "B", "T", "1 : N", lab=(111, 33.5))
    link("module", "activity", "R", "L", "1 : N", via=[(74, 45), (96, 45)], lab=(85, 46.2))

    # Título
    ax.text(75, 101.5, "Diagrama entidad–relación — ILIA (lectura por columnas)",
            ha="center", va="top", fontsize=13.5, fontweight="bold", color="#0F172A", family="DejaVu Sans")
    ax.text(75, 98.2,
            "Cada columna es un dominio. Las flechas muestran solo el recorrido principal; "
            "las claves foráneas también aparecen escritas dentro de cada tabla (→).",
            ha="center", va="top", fontsize=8.2, color="#475569", family="DejaVu Sans")

    ax.text(75, 3.2,
            "Cómo leerlo: Usuario + Curso + Cohorte → Inscripción → Progreso / Certificado.  "
            "Curso → Módulo → Lección.  Módulo + Rúbrica → Actividad → Entrega.  Foro cuelga de Curso/Usuario.",
            ha="center", va="center", fontsize=7.8, color="#1E293B", family="DejaVu Sans",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#CBD5E1", linewidth=0.7))

    fig.tight_layout(pad=0.3)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"OK PNG {path}")


def _remove_following_drawings(paragraph, max_skip=8) -> None:
    node = paragraph._p
    removed = 0
    while removed < max_skip:
        nxt = node.getnext()
        if nxt is None or nxt.tag != qn("w:p"):
            break
        xml = nxt.xml if hasattr(nxt, "xml") else str(nxt)
        text = "".join(nxt.itertext()) if hasattr(nxt, "itertext") else ""
        is_fig = "w:drawing" in xml or "w:pict" in xml
        is_caption = any(s in text for s in (
            "Diagrama entidad", "Figura.", "entidad-relación", "entidad–relación", "lectura por columnas",
        ))
        if is_fig or is_caption or not text.strip():
            parent = nxt.getparent()
            if parent is not None:
                parent.remove(nxt)
                removed += 1
                continue
        break


def insert_picture_after_paragraph(paragraph, image_path: Path, width_in=6.6) -> None:
    from docx.text.paragraph import Paragraph

    _remove_following_drawings(paragraph)

    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    para = Paragraph(new_p, paragraph._parent)
    run = para.add_run()
    run.add_picture(str(image_path), width=Inches(width_in))
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.space_before = Pt(6)
    para.paragraph_format.space_after = Pt(4)

    cap_p = OxmlElement("w:p")
    new_p.addnext(cap_p)
    cap = Paragraph(cap_p, paragraph._parent)
    r = cap.add_run(
        "Figura. Diagrama entidad–relación de ILIA leído por columnas de dominio. "
        "Las flechas muestran el recorrido principal; las FK también están escritas en cada tabla."
    )
    r.font.size = Pt(9)
    r.italic = True
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(8)


def update_doc(doc_path: Path, image_path: Path) -> Path:
    doc = Document(str(doc_path))
    target = None
    for para in doc.paragraphs:
        t = para.text.strip()
        if "El modelo se alinea a las migraciones Alembic" in t:
            target = para
            break
        if "modelo de datos" in t.lower() and "alembic" in t.lower():
            target = para
            break

    if target is None:
        for i, para in enumerate(doc.paragraphs):
            if "11.1" in para.text and "entidad" in para.text.lower():
                if i + 1 < len(doc.paragraphs):
                    target = doc.paragraphs[i + 1]
                break

    if target is None:
        raise SystemExit("No se encontró el párrafo de §11.1 para insertar el diagrama.")

    # Aclara el párrafo introductorio de 11.1
    if "El modelo se alinea" in target.text or "modelo de datos" in target.text.lower():
        target.clear()
        run = target.add_run(
            "El modelo de datos sigue las migraciones Alembic y los modelos SQLAlchemy de apps/api. "
            "La figura se lee por columnas (Identidad → Catálogo → Aprendizaje → Evaluación → Comunidad): "
            "Usuario, Curso y Cohorte forman la Inscripción; el Curso se descompone en Módulo y Lección; "
            "la Inscripción genera Progreso y Certificado; el Módulo con Rúbrica define Actividades y Entregas."
        )
        run.font.size = Pt(11)
        run.font.name = "Calibri"

    insert_picture_after_paragraph(target, image_path)

    outputs = [
        doc_path,
        Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_final.docx"),
        Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_final.docx"),
        Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_con_ERD.docx"),
        Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_ERD_claro.docx"),
    ]
    primary = None
    for dest in outputs:
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            doc.save(str(dest))
            print(f"OK {dest}")
            if primary is None:
                primary = dest
        except PermissionError:
            alt = dest.with_name(dest.stem + "_ERD_claro.docx")
            doc.save(str(alt))
            print(f"OK {alt}")
            if primary is None:
                primary = alt
    return primary or doc_path


def main() -> None:
    draw_erd(ERD_PNG)
    for p in DOC_CANDIDATES:
        if p.exists():
            update_doc(p, ERD_PNG)
            return
    raise SystemExit("No hay informe Word para actualizar.")


if __name__ == "__main__":
    main()
