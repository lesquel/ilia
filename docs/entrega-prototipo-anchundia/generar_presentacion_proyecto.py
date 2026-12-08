"""Presentación completa del proyecto ILIA (PowerPoint)."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
CAP = ROOT / "capturas"
OUTS = [
    ROOT / "ILIA_Presentacion_Proyecto.pptx",
    Path(r"C:\Users\carlo\Downloads\ILIA_Presentacion_Proyecto.pptx"),
    ROOT / "ILIA_Diapositivas_Completas.pptx",
]

INK = RGBColor(0x11, 0x13, 0x18)
MUTED = RGBColor(0x4A, 0x55, 0x68)
BLUE = RGBColor(0x1B, 0x70, 0xFE)
BLUE_DEEP = RGBColor(0x0E, 0x58, 0xD6)
PAPER = RGBColor(0xF6, 0xF8, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xE8, 0xF1, 0xFF)
LINE = RGBColor(0xD7, 0xDE, 0xE8)

W = Inches(13.333)
H = Inches(7.5)


def set_run(run, *, size=16, bold=False, color=INK, font="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font
    rpr = run._r.get_or_add_rPr()
    ea = rpr.find(qn("a:ea"))
    if ea is None:
        ea = rpr.makeelement(qn("a:ea"), {})
        rpr.append(ea)
    ea.set("typeface", font)


def tb(slide, left, top, width, height, text, *, size=16, bold=False, color=INK, align=PP_ALIGN.LEFT, font="Calibri"):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color, font=font)
    return box


def add_p(tf, text, *, size=14, bold=False, color=INK, before=6):
    p = tf.add_paragraph()
    p.space_before = Pt(before)
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color)
    return p


def bg(slide, color=PAPER):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def bar(slide):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), W, Inches(0.08))
    s.fill.solid()
    s.fill.fore_color.rgb = BLUE
    s.line.fill.background()


def card(slide, left, top, width, height):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    s.fill.solid()
    s.fill.fore_color.rgb = WHITE
    s.line.color.rgb = LINE
    s.line.width = Pt(1)
    try:
        s.adjustments[0] = 0.08
    except Exception:
        pass
    return s


def pic(slide, path: Path, left, top, width=None, height=None):
    if not path.exists():
        return None
    kwargs = {"left": left, "top": top}
    if width is not None:
        kwargs["width"] = width
    if height is not None:
        kwargs["height"] = height
    return slide.shapes.add_picture(str(path), **kwargs)


def pill(slide, left, top, width, text):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, Inches(0.4))
    s.fill.solid()
    s.fill.fore_color.rgb = SOFT
    s.line.fill.background()
    try:
        s.adjustments[0] = 0.5
    except Exception:
        pass
    tb(slide, left, top + Inches(0.02), width, Inches(0.36), text, size=12, bold=True, color=BLUE_DEEP, align=PP_ALIGN.CENTER)


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # ---------- 1 PORTADA ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    wordmark = CAP / "ilia-wordmark.png"
    if wordmark.exists():
        pic(s, wordmark, Inches(0.7), Inches(0.35), height=Inches(0.45))
    else:
        tb(s, Inches(0.7), Inches(0.35), Inches(2), Inches(0.4), "ILIA", size=20, bold=True, color=BLUE)

    tb(s, Inches(0.7), Inches(1.05), Inches(7.2), Inches(0.35), "PRESENTACIÓN DEL PROYECTO COMPLETO", size=13, bold=True, color=BLUE_DEEP)
    tb(
        s,
        Inches(0.7),
        Inches(1.45),
        Inches(7.2),
        Inches(1.5),
        "ILIA\nFormación en IA certificada\ncon prompts reales",
        size=30,
        bold=True,
        color=INK,
        font="Georgia",
    )

    meta = [
        ("Asignatura", "Gestión de Proyectos de Software — ULEAM"),
        ("Docente", "Ing. Carlos Eduardo Anchundia Betancourt Mg. Sc."),
        ("Cliente", "Dirección de Educación Complementaria — Alcaldía de Manta"),
        ("Líder", "Carlos Chile"),
        ("Integrantes", "Carlos Chile · Luis Figueroa · Bryan Menoscal · Miquel Muñiz"),
        ("Demo", "https://ilia-nu.vercel.app"),
    ]
    card(s, Inches(0.7), Inches(3.3), Inches(7.2), Inches(3.55))
    for i, (k, v) in enumerate(meta):
        y = 3.5 + i * 0.5
        tb(s, Inches(0.95), Inches(y), Inches(1.7), Inches(0.35), k, size=12, bold=True, color=BLUE_DEEP)
        tb(s, Inches(2.7), Inches(y), Inches(4.9), Inches(0.35), v, size=13, color=INK)

    pic(s, CAP / "01-landing.png", Inches(8.15), Inches(1.15), width=Inches(4.7))
    tb(s, Inches(8.15), Inches(6.85), Inches(4.7), Inches(0.35), "Captura real · landing del proyecto", size=11, color=MUTED, align=PP_ALIGN.CENTER)

    # ---------- 2 EQUIPO ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.3), "EQUIPO · GRUPO 1", size=12, bold=True, color=BLUE_DEEP)
    tb(s, Inches(0.7), Inches(0.7), Inches(12), Inches(0.6), "Quiénes construyeron ILIA", size=30, bold=True, color=INK, font="Georgia")

    people = [
        ("Líder de grupo", "Carlos Chile", "Lecciones, prompts copiables, certificados PDF, foro y perfiles."),
        ("Cliente · UI/UX", "Luis Figueroa", "Home, catálogo, laboratorio, paneles instructor/admin y API más liviana."),
        ("Backend · operaciones", "Bryan Menoscal", "LLM multi-proveedor, EVALs, recovery, PRD/TRD y despliegue same-host."),
        ("Contenido · media", "Miquel Muñiz", "Cursos para docentes, videos con narración, mesa curricular y publicación."),
    ]
    positions = [(0.7, 1.7), (7.0, 1.7), (0.7, 4.45), (7.0, 4.45)]
    for (role, name, task), (x, y) in zip(people, positions):
        card(s, Inches(x), Inches(y), Inches(5.6), Inches(2.4))
        tb(s, Inches(x + 0.25), Inches(y + 0.25), Inches(5.1), Inches(0.3), role.upper(), size=11, bold=True, color=BLUE_DEEP)
        tb(s, Inches(x + 0.25), Inches(y + 0.65), Inches(5.1), Inches(0.4), name, size=20, bold=True, color=INK)
        tb(s, Inches(x + 0.25), Inches(y + 1.25), Inches(5.1), Inches(0.9), task, size=14, color=MUTED)

    # ---------- 3 PROBLEMA ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.3), "CLIENTE Y PROBLEMA", size=12, bold=True, color=BLUE_DEEP)
    tb(s, Inches(0.7), Inches(0.7), Inches(12), Inches(0.7), "Las charlas enganchan, pero no dejan evidencia", size=28, bold=True, color=INK, font="Georgia")
    tb(
        s,
        Inches(0.7),
        Inches(1.55),
        Inches(12),
        Inches(0.6),
        "La Alcaldía de Manta ya capacita en IA. Faltaba continuidad digital, medición real y un certificado verificable.",
        size=16,
        color=MUTED,
    )
    problems = [
        ("Docente", "Sale motivado de la charla, pero no tiene un espacio para seguir practicando prompts útiles en el aula."),
        ("Dirección de Educación", "Puede dictar charlas; le falta un recurso digital de continuidad, medición y certificación."),
        ("Mercado habitual", "Se certifica por asistencia o tests teóricos. Nadie verifica si la persona sabe promptear."),
    ]
    for i, (h, body) in enumerate(problems):
        x = 0.7 + i * 4.15
        card(s, Inches(x), Inches(2.5), Inches(3.95), Inches(3.8))
        tb(s, Inches(x + 0.25), Inches(2.75), Inches(3.45), Inches(0.5), h, size=16, bold=True, color=INK)
        tb(s, Inches(x + 0.25), Inches(3.4), Inches(3.45), Inches(2.5), body, size=14, color=MUTED)

    # ---------- 4 SOLUCIÓN ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.3), "SOLUCIÓN · PROYECTO ILIA", size=12, bold=True, color=BLUE_DEEP)
    tb(
        s,
        Inches(0.7),
        Inches(0.75),
        Inches(12),
        Inches(1.3),
        "Aprendes IA haciendo prompts reales.\nEl certificado se gana con la calidad de esos prompts.",
        size=28,
        bold=True,
        color=INK,
        font="Georgia",
    )
    pillars = [
        ("1. Práctico", "Cada módulo termina en una actividad usable, no en un cuestionario vacío."),
        ("2. Verificable", "El laboratorio (EVALs) puntúa el pedido y el resultado. Eso sostiene el certificado."),
        ("3. Continuidad", "Después de la charla presencial, ILIA es el paso de formación continua."),
    ]
    for i, (h, body) in enumerate(pillars):
        x = 0.7 + i * 4.15
        card(s, Inches(x), Inches(2.5), Inches(3.95), Inches(3.5))
        tb(s, Inches(x + 0.25), Inches(2.8), Inches(3.45), Inches(0.5), h, size=18, bold=True, color=INK)
        tb(s, Inches(x + 0.25), Inches(3.5), Inches(3.45), Inches(2.0), body, size=15, color=MUTED)

    # ---------- 5 RECORRIDO + CAPTURAS ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.55), Inches(0.28), Inches(12), Inches(0.28), "RECORRIDO DEL DOCENTE EN LA PLATAFORMA", size=12, bold=True, color=BLUE_DEEP)
    tb(
        s,
        Inches(0.55),
        Inches(0.6),
        Inches(12.2),
        Inches(0.55),
        "Inscripción → lección → laboratorio → certificado verificable",
        size=24,
        bold=True,
        color=INK,
        font="Georgia",
    )
    shots = [
        (CAP / "03-login.png", "1. Inicio de sesión"),
        (CAP / "02-catalogo.png", "2. Catálogo de cursos"),
        (CAP / "04-curso.png", "3. Ficha de curso / temario"),
    ]
    for i, (path, label) in enumerate(shots):
        x = 0.55 + i * 4.2
        pic(s, path, Inches(x), Inches(1.4), width=Inches(4.0))
        tb(s, Inches(x), Inches(6.9), Inches(4.0), Inches(0.35), label, size=13, bold=True, color=MUTED, align=PP_ALIGN.CENTER)

    # ---------- 6 QUÉ ENTREGAMOS ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.3), "ALCANCE DEL PROYECTO", size=12, bold=True, color=BLUE_DEEP)
    tb(s, Inches(0.7), Inches(0.7), Inches(12), Inches(0.6), "Qué entregamos / qué no prometemos aún", size=28, bold=True, color=INK, font="Georgia")

    card(s, Inches(0.7), Inches(1.7), Inches(5.8), Inches(5.1))
    tb(s, Inches(0.95), Inches(1.95), Inches(5.3), Inches(0.4), "Qué entregamos ahora", size=18, bold=True, color=INK)
    now = [
        "Plataforma usable de punta a punta (web demo publicada)",
        "Cursos prácticos para docentes",
        "Laboratorio que evalúa prompts (EVALs)",
        "Certificado PDF con código/QR verificable",
        "Roles: estudiante, instructor y administrador",
        "Regla clara: el modo de prueba (stub) no certifica",
    ]
    box = tb(s, Inches(0.95), Inches(2.55), Inches(5.3), Inches(3.9), f"• {now[0]}", size=14, color=MUTED)
    for item in now[1:]:
        add_p(box.text_frame, f"• {item}", size=14, color=MUTED, before=10)

    card(s, Inches(6.85), Inches(1.7), Inches(5.8), Inches(5.1))
    tb(s, Inches(7.1), Inches(1.95), Inches(5.3), Inches(0.4), "Qué no prometemos aún", size=18, bold=True, color=INK)
    later = [
        "Hosting definitivo de la Alcaldía con TLS propio",
        "Pagos o planes de cobro",
        "Certificación ministerial «oficial»",
        "Publicación en tiendas de apps",
        "Integración con sistemas del Ministerio",
    ]
    box = tb(s, Inches(7.1), Inches(2.55), Inches(5.3), Inches(3.9), f"• {later[0]}", size=14, color=MUTED)
    for item in later[1:]:
        add_p(box.text_frame, f"• {item}", size=14, color=MUTED, before=10)

    # ---------- 7 TECNOLOGÍA ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.7), Inches(0.35), Inches(12), Inches(0.3), "ARQUITECTURA", size=12, bold=True, color=BLUE_DEEP)
    tb(s, Inches(0.7), Inches(0.7), Inches(12), Inches(0.6), "Una base, tres piezas", size=30, bold=True, color=INK, font="Georgia")
    cols = [
        ("Cliente", ["Expo (web y móvil)", "TypeScript", "TanStack Query"]),
        ("API", ["Python · FastAPI", "PostgreSQL 17", "Motor EVALs"]),
        ("Operación", ["Docker Compose", "Almacenamiento S3", "LLM multi-proveedor"]),
    ]
    for i, (h, items) in enumerate(cols):
        x = 0.7 + i * 4.15
        card(s, Inches(x), Inches(1.7), Inches(3.95), Inches(3.4))
        tb(s, Inches(x + 0.25), Inches(1.95), Inches(3.45), Inches(0.4), h, size=18, bold=True, color=INK)
        box = tb(s, Inches(x + 0.25), Inches(2.55), Inches(3.45), Inches(2.2), f"• {items[0]}", size=15, color=MUTED)
        for item in items[1:]:
            add_p(box.text_frame, f"• {item}", size=15, color=MUTED, before=10)

    for i, text in enumerate(["Estudiante (docente)", "Instructor", "Administrador", "Laboratorio EVALs"]):
        pill(s, Inches(0.7 + i * 3.15), Inches(5.5), Inches(2.95), text)

    tb(
        s,
        Inches(0.7),
        Inches(6.3),
        Inches(12),
        Inches(0.6),
        "Demo publicada: https://ilia-nu.vercel.app  ·  Código en GitHub (≈280 commits)",
        size=14,
        color=MUTED,
    )

    # ---------- 8 MAPA DE VIDEOS ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.55), Inches(0.3), Inches(12), Inches(0.28), "ENTREGA · MAPA DE LOS 6 VIDEOS", size=12, bold=True, color=BLUE_DEEP)
    tb(
        s,
        Inches(0.55),
        Inches(0.65),
        Inches(12.2),
        Inches(0.5),
        "Orden al juntar: entra → contenido → certifica → evaluación",
        size=24,
        bold=True,
        color=INK,
        font="Georgia",
    )
    aportes = [
        ("Video 1 · Carlos Chile", "Portada del proyecto", "Estas diapositivas de presentación general"),
        ("Video 2 · Grupo", "Evidencia ante el cliente", "Reunión / validación con Educación Complementaria"),
        ("Video 3 · Luis Figueroa", "Entra a la app", "Home → catálogo → lab → paneles"),
        ("Video 4 · Miquel Muñiz", "Ve el curso", "Curso → video → pedido de aula"),
        ("Video 5 · Carlos Chile", "Estudia y certifica", "Lección → pedido → certificado PDF"),
        ("Video 6 · Bryan Menoscal", "Cómo se evalúa", "LLM → laboratorio → stub no certifica"),
    ]
    for i, (title, role, demo) in enumerate(aportes):
        y = 1.35 + i * 0.9
        card(s, Inches(0.55), Inches(y), Inches(12.2), Inches(0.8))
        tb(s, Inches(0.75), Inches(y + 0.1), Inches(4.8), Inches(0.3), title, size=14, bold=True, color=INK)
        tb(s, Inches(5.7), Inches(y + 0.1), Inches(3.2), Inches(0.3), role, size=13, bold=True, color=BLUE_DEEP)
        tb(s, Inches(0.75), Inches(y + 0.42), Inches(11.7), Inches(0.3), demo, size=13, color=MUTED)

    # ---------- 9 CIERRE ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    if wordmark.exists():
        pic(s, wordmark, Inches(0.7), Inches(0.4), height=Inches(0.45))
    tb(
        s,
        Inches(0.7),
        Inches(1.8),
        Inches(12),
        Inches(1.8),
        "Proyecto completo:\naprender, practicar prompts\ny certificar con evidencia",
        size=34,
        bold=True,
        color=INK,
        font="Georgia",
    )
    tb(
        s,
        Inches(0.7),
        Inches(4.0),
        Inches(11.5),
        Inches(0.7),
        "ILIA ya recorre el camino de punta a punta. Listo para demostración y continuidad formativa después de las charlas.",
        size=16,
        color=MUTED,
    )
    cierre = [
        "Demo: https://ilia-nu.vercel.app",
        "Líder: Carlos Chile · e1315125870@live.uleam.edu.ec · 0997426572",
        "Docente: carlos.anchundia@uleam.edu.ec",
        "Cliente: Dirección de Educación Complementaria — Alcaldía de Manta",
    ]
    box = tb(s, Inches(0.7), Inches(5.0), Inches(12), Inches(2.0), cierre[0], size=14, color=MUTED)
    for line in cierre[1:]:
        add_p(box.text_frame, line, size=14, color=MUTED, before=6)

    saved = []
    for path in OUTS:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            prs.save(path)
            print(f"OK {path}")
            saved.append(path)
        except PermissionError:
            alt = path.with_name(path.stem + "_v2.pptx")
            prs.save(alt)
            print(f"OK {alt}")
            saved.append(alt)
    return saved


if __name__ == "__main__":
    build()
