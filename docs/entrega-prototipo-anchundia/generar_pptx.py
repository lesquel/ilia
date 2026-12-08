"""Genera diapositivas ILIA en PowerPoint (.pptx)."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

OUT = Path(__file__).with_name("ILIA_Presentacion_Prototipo.pptx")
# Si el archivo está abierto en PowerPoint, se escribe una copia _actualizada.
OUT_FALLBACK = Path(__file__).with_name("ILIA_Presentacion_Prototipo_actualizada.pptx")

INK = RGBColor(0x11, 0x13, 0x18)
MUTED = RGBColor(0x4A, 0x55, 0x68)
BLUE = RGBColor(0x1B, 0x70, 0xFE)
BLUE_DEEP = RGBColor(0x0E, 0x58, 0xD6)
PAPER = RGBColor(0xF6, 0xF8, 0xFB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xE8, 0xF1, 0xFF)
LINE = RGBColor(0xD7, 0xDE, 0xE8)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)


def set_run(run, *, size=18, bold=False, color=INK, font="Calibri"):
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


def add_textbox(slide, left, top, width, height, text, *, size=18, bold=False, color=INK, align=PP_ALIGN.LEFT, font="Calibri"):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color, font=font)
    return box


def add_para(tf, text, *, size=16, bold=False, color=INK, space_before=6, space_after=0, font="Calibri"):
    p = tf.add_paragraph()
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color, font=font)
    return p


def paint_bg(slide, color=PAPER):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def accent_bar(slide):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), SLIDE_W, Inches(0.08))
    shape.fill.solid()
    shape.fill.fore_color.rgb = BLUE
    shape.line.fill.background()


def card(slide, left, top, width, height):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = LINE
    shape.line.width = Pt(1)
    # Soften corners a bit
    try:
        shape.adjustments[0] = 0.08
    except Exception:
        pass
    return shape


def kicker(slide, text, top=Inches(0.45)):
    add_textbox(slide, Inches(0.7), top, Inches(12), Inches(0.35), text.upper(), size=12, bold=True, color=BLUE_DEEP)


def title(slide, text, top=Inches(0.85), size=36):
    add_textbox(slide, Inches(0.7), top, Inches(12), Inches(1.2), text, size=size, bold=True, color=INK, font="Georgia")


def brand(slide):
    mark = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(0.4), Inches(0.38), Inches(0.38))
    mark.fill.solid()
    mark.fill.fore_color.rgb = BLUE
    mark.line.fill.background()
    try:
        mark.adjustments[0] = 0.2
    except Exception:
        pass
    add_textbox(slide, Inches(1.2), Inches(0.38), Inches(2), Inches(0.4), "ILIA", size=18, bold=True, color=BLUE)


def build():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]

    # 1 Portada
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    brand(s)
    add_textbox(s, Inches(0.7), Inches(1.3), Inches(11), Inches(0.4), "PRESENTACIÓN DEL PROTOTIPO", size=13, bold=True, color=BLUE_DEEP)
    add_textbox(
        s,
        Inches(0.7),
        Inches(1.8),
        Inches(11.5),
        Inches(2.2),
        "Formación en IA que se certifica\ncon prompts reales",
        size=40,
        bold=True,
        color=INK,
        font="Georgia",
    )
    add_textbox(
        s,
        Inches(0.7),
        Inches(4.2),
        Inches(10),
        Inches(0.8),
        "Plataforma multiplataforma para docentes: cursos, laboratorio de evaluación por prompts y certificado verificable.",
        size=18,
        color=MUTED,
    )
    meta = [
        "Universidad: ULEAM",
        "Asignatura: Gestión de Proyectos de Software",
        "Docente: Ing. Carlos Anchundia",
        "Cliente: Dirección de Educación Complementaria — Alcaldía de Manta",
        "Fecha: diciembre 2026",
    ]
    box = add_textbox(s, Inches(0.7), Inches(5.3), Inches(11), Inches(1.8), meta[0], size=14, color=MUTED)
    tf = box.text_frame
    for line in meta[1:]:
        add_para(tf, line, size=14, color=MUTED, space_before=4)

    # 2 Equipo
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    kicker(s, "Integrantes del grupo · 4 estudiantes")
    title(s, "Quiénes construyeron el prototipo", size=34)
    people = [
        (
            "Líder de grupo",
            "Carlos Chile",
            "Lecciones, prompts copiables, certificados PDF, quiz/Lía, foro por cohorte y perfiles.",
        ),
        (
            "Cliente · UI/UX",
            "Luis Figueroa",
            "Rediseño móvil/web, home, catálogo, lab, paneles instructor/admin y rendimiento de API.",
        ),
        (
            "Backend · operaciones",
            "Bryan Menoscal",
            "Piloto same-host, LLM multi-proveedor, evaluación EVALs, recuperación de contraseña y PRD/TRD.",
        ),
        (
            "Contenido · media",
            "Miquel Muñiz",
            "Curso IA para docentes, videos con narración, mesa curricular y despliegue del contenido.",
        ),
    ]
    positions = [(0.7, 2.15), (7.0, 2.15), (0.7, 4.55), (7.0, 4.55)]
    for (role, name, task), (x, y) in zip(people, positions):
        card(s, Inches(x), Inches(y), Inches(5.6), Inches(2.1))
        add_textbox(s, Inches(x + 0.25), Inches(y + 0.2), Inches(5.1), Inches(0.3), role.upper(), size=11, bold=True, color=BLUE_DEEP)
        add_textbox(s, Inches(x + 0.25), Inches(y + 0.55), Inches(5.1), Inches(0.4), name, size=18, bold=True, color=INK)
        add_textbox(s, Inches(x + 0.25), Inches(y + 1.1), Inches(5.1), Inches(0.8), task, size=13, color=MUTED)

    # 2b División de trabajo (commits)
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    kicker(s, "División del proyecto")
    title(s, "Qué demostrará cada integrante", size=32)
    division = [
        ("Carlos Chile", ["Lección con pedido listo para Gemini", "Progreso del curso y práctica", "Emisión y PDF del certificado", "Foro / comunidad por cohorte"]),
        ("Luis Figueroa", ["Home y catálogo rediseñados", "Laboratorio y comparación de intentos", "Panel instructor y KPIs admin", "Sesión/API más liviana"]),
        ("Bryan Menoscal", ["Docker edge · mismo host", "Health LLM multi-proveedor", "Entrega al laboratorio (EVALs)", "Recuperación de contraseña"]),
        ("Miquel Muñiz", ["Curso «IA para docentes»", "Video de lección + narración", "Pedagogía del pedido en aula", "Publicación del material"]),
    ]
    for i, (name, items) in enumerate(division):
        x = 0.55 + (i % 4) * 3.15
        card(s, Inches(x), Inches(2.15), Inches(3.0), Inches(4.7))
        add_textbox(s, Inches(x + 0.15), Inches(2.35), Inches(2.7), Inches(0.7), name, size=14, bold=True, color=INK)
        box = add_textbox(s, Inches(x + 0.15), Inches(3.15), Inches(2.7), Inches(3.4), f"• {items[0]}", size=12, color=MUTED)
        tf = box.text_frame
        for item in items[1:]:
            add_para(tf, f"• {item}", size=12, color=MUTED, space_before=10)

    # 3 Problema
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    kicker(s, "Cliente y problema")
    title(s, "La capacitación tradicional no deja rastro útil", size=32)
    add_textbox(
        s,
        Inches(0.7),
        Inches(2.15),
        Inches(5.8),
        Inches(1.2),
        "Las charlas presenciales enganchan, pero la continuidad, la medición y la certificación quedan a medias.",
        size=16,
        color=MUTED,
    )
    for i, pill in enumerate(["Docentes de Manta", "Horario extendido", "Ahorro de tiempo real"]):
        y = 3.55 + i * 0.55
        shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(y), Inches(3.4), Inches(0.42))
        shape.fill.solid()
        shape.fill.fore_color.rgb = SOFT
        shape.line.fill.background()
        try:
            shape.adjustments[0] = 0.5
        except Exception:
            pass
        add_textbox(s, Inches(0.7), Inches(y + 0.02), Inches(3.4), Inches(0.38), pill, size=12, bold=True, color=BLUE_DEEP, align=PP_ALIGN.CENTER)
    problems = [
        ("Docente", "Sabe que la IA existe, pero la capacitación no le deja algo aplicable al día siguiente."),
        ("Dirección de Educación", "Puede dictar charlas; le falta continuidad, medición y certificación."),
        ("Mercado", "Se certifica por asistencia o tests teóricos. Nadie verifica si la persona sabe promptear."),
    ]
    for i, (h, body) in enumerate(problems):
        y = 2.15 + i * 1.45
        card(s, Inches(7.0), Inches(y), Inches(5.5), Inches(1.25))
        add_textbox(s, Inches(7.25), Inches(y + 0.15), Inches(5.0), Inches(0.3), h, size=14, bold=True, color=INK)
        add_textbox(s, Inches(7.25), Inches(y + 0.5), Inches(5.0), Inches(0.6), body, size=12, color=MUTED)

    # 4 Propuesta
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    kicker(s, "Propuesta de valor")
    add_textbox(
        s,
        Inches(0.7),
        Inches(1.2),
        Inches(12),
        Inches(1.6),
        "Aprendes IA haciendo prompts reales. El certificado se gana con la calidad de esos prompts y de sus resultados.",
        size=28,
        bold=True,
        color=INK,
        font="Georgia",
    )
    pillars = [
        ("1. Práctico", "Cada módulo termina en una actividad ejecutable, no en un cuestionario vacío."),
        ("2. Verificable", "El motor EVALs puntúa prompt y resultado. Eso sostiene la certificación."),
        ("3. Continuidad", "Después de la charla presencial, la plataforma es el paso de formación continua."),
    ]
    for i, (h, body) in enumerate(pillars):
        x = 0.7 + i * 4.1
        card(s, Inches(x), Inches(3.4), Inches(3.85), Inches(2.4))
        add_textbox(s, Inches(x + 0.25), Inches(3.65), Inches(3.35), Inches(0.45), h, size=18, bold=True, color=INK)
        add_textbox(s, Inches(x + 0.25), Inches(4.25), Inches(3.35), Inches(1.3), body, size=14, color=MUTED)

    # 5 Recorrido
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    kicker(s, "Qué hace el prototipo hoy")
    title(s, "Recorrido del docente en minutos")
    steps = [
        ("1", "Registro e inscripción", "Cuenta, cohorte y acceso al curso piloto para docentes."),
        ("2", "Lección y pedidos listos", "Lee la lección, copia el pedido y lo pega en Gemini u otra herramienta."),
        ("3", "Laboratorio IA", "Escribe el prompt, recibe puntuación y feedback del motor de evaluación."),
        ("4", "Certificado verificable", "PDF imprimible con código y QR de verificación pública."),
    ]
    for i, (num, h, body) in enumerate(steps):
        y = 2.2 + i * 1.15
        circle = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.75), Inches(y + 0.15), Inches(0.45), Inches(0.45))
        circle.fill.solid()
        circle.fill.fore_color.rgb = BLUE
        circle.line.fill.background()
        add_textbox(s, Inches(0.75), Inches(y + 0.2), Inches(0.45), Inches(0.4), num, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        card(s, Inches(1.45), Inches(y), Inches(10.9), Inches(1.0))
        add_textbox(s, Inches(1.7), Inches(y + 0.12), Inches(10.4), Inches(0.35), h, size=16, bold=True, color=INK)
        add_textbox(s, Inches(1.7), Inches(y + 0.5), Inches(10.4), Inches(0.4), body, size=13, color=MUTED)

    # 6 Tecnología
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    kicker(s, "Arquitectura del prototipo")
    title(s, "Una base, tres superficies")
    cols = [
        ("Cliente", ["Expo · React Native + Web", "TypeScript", "TanStack Query"]),
        ("API", ["Python · FastAPI", "PostgreSQL 17", "RunEvaluation (EVALs)"]),
        ("Operación", ["Docker Compose + edge", "RustFS (S3)", "LLM multi-proveedor"]),
    ]
    for i, (h, items) in enumerate(cols):
        x = 0.7 + i * 4.1
        card(s, Inches(x), Inches(2.3), Inches(3.85), Inches(3.2))
        add_textbox(s, Inches(x + 0.25), Inches(2.55), Inches(3.35), Inches(0.4), h, size=18, bold=True, color=INK)
        box = add_textbox(s, Inches(x + 0.25), Inches(3.15), Inches(3.35), Inches(2.0), f"• {items[0]}", size=14, color=MUTED)
        tf = box.text_frame
        for item in items[1:]:
            add_para(tf, f"• {item}", size=14, color=MUTED, space_before=8)
    for i, pill in enumerate(["Estudiante (docente)", "Instructor", "Administrador", "Laboratorio EVALs"]):
        x = 0.7 + i * 3.1
        shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(5.8), Inches(2.9), Inches(0.4))
        shape.fill.solid()
        shape.fill.fore_color.rgb = SOFT
        shape.line.fill.background()
        try:
            shape.adjustments[0] = 0.5
        except Exception:
            pass
        add_textbox(s, Inches(x), Inches(5.82), Inches(2.9), Inches(0.35), pill, size=12, bold=True, color=BLUE_DEEP, align=PP_ALIGN.CENTER)

    # 7 Alcance
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    kicker(s, "Alcance honesto del piloto")
    title(s, "Qué entregamos ahora / qué no prometemos aún", size=30)
    card(s, Inches(0.7), Inches(2.3), Inches(5.7), Inches(4.2))
    add_textbox(s, Inches(0.95), Inches(2.55), Inches(5.2), Inches(0.4), "Qué entregamos ahora", size=18, bold=True, color=INK)
    now = [
        "Uso local del prototipo en un solo origin",
        "Curso piloto orientado a preparar la próxima clase",
        "Laboratorio con calificación por prompts",
        "Certificado PDF con verificación por código",
        "Panel instructor y administración básica",
    ]
    box = add_textbox(s, Inches(0.95), Inches(3.15), Inches(5.2), Inches(3.0), f"• {now[0]}", size=14, color=MUTED)
    tf = box.text_frame
    for item in now[1:]:
        add_para(tf, f"• {item}", size=14, color=MUTED, space_before=10)

    card(s, Inches(6.8), Inches(2.3), Inches(5.7), Inches(4.2))
    add_textbox(s, Inches(7.05), Inches(2.55), Inches(5.2), Inches(0.4), "Qué no prometemos aún", size=18, bold=True, color=INK)
    later = [
        "Hosting público con dominio y TLS",
        "Pagos o planes de cobro",
        "Certificación ministerial «oficial»",
        "Publicación en tiendas de apps",
    ]
    box = add_textbox(s, Inches(7.05), Inches(3.15), Inches(5.2), Inches(3.0), f"• {later[0]}", size=14, color=MUTED)
    tf = box.text_frame
    for item in later[1:]:
        add_para(tf, f"• {item}", size=14, color=MUTED, space_before=10)

    # 8 Agenda demo
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    kicker(s, "Agenda para el cliente")
    title(s, "Demostración en vivo")
    agenda = [
        ("1", "Login y catálogo", "Entrar como docente e inscribirse al curso."),
        ("2", "Lección con pedido copiable", "Mostrar cómo se lleva un pedido listo a Gemini."),
        ("3", "Laboratorio y puntuación", "Enviar un prompt y ver la evaluación."),
        ("4", "Certificado y verificación", "Descargar PDF y validar el código sin cuenta."),
    ]
    for i, (num, h, body) in enumerate(agenda):
        y = 2.2 + i * 1.15
        circle = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.75), Inches(y + 0.15), Inches(0.45), Inches(0.45))
        circle.fill.solid()
        circle.fill.fore_color.rgb = BLUE
        circle.line.fill.background()
        add_textbox(s, Inches(0.75), Inches(y + 0.2), Inches(0.45), Inches(0.4), num, size=14, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
        card(s, Inches(1.45), Inches(y), Inches(10.9), Inches(1.0))
        add_textbox(s, Inches(1.7), Inches(y + 0.12), Inches(10.4), Inches(0.35), h, size=16, bold=True, color=INK)
        add_textbox(s, Inches(1.7), Inches(y + 0.5), Inches(10.4), Inches(0.4), body, size=13, color=MUTED)

    # 9 Cierre
    s = prs.slides.add_slide(blank)
    paint_bg(s)
    accent_bar(s)
    brand(s)
    add_textbox(
        s,
        Inches(0.7),
        Inches(2.0),
        Inches(12),
        Inches(1.8),
        "Listos para la continuidad\ndespués de la charla",
        size=40,
        bold=True,
        color=INK,
        font="Georgia",
    )
    add_textbox(
        s,
        Inches(0.7),
        Inches(4.1),
        Inches(11),
        Inches(0.8),
        "El prototipo ya recorre el camino completo: aprender, practicar con prompts y certificar con evidencia.",
        size=18,
        color=MUTED,
    )
    cierre = [
        "Contacto del grupo: [correo del líder]",
        "Docente: carlos.anchundia@uleam.edu.ec",
        "Cliente: Dirección de Educación Complementaria — Alcaldía de Manta",
    ]
    box = add_textbox(s, Inches(0.7), Inches(5.3), Inches(11), Inches(1.5), cierre[0], size=14, color=MUTED)
    tf = box.text_frame
    for line in cierre[1:]:
        add_para(tf, line, size=14, color=MUTED, space_before=4)

    for path in (
        OUT,
        OUT_FALLBACK,
        Path(__file__).with_name("ILIA_Presentacion_Prototipo_v3.pptx"),
        Path(__file__).with_name("ILIA_Presentacion_Prototipo_v4.pptx"),
    ):
        try:
            prs.save(path)
            print(f"OK {path}")
            break
        except PermissionError:
            continue
    else:
        raise PermissionError("Cerrá los .pptx abiertos e intentá de nuevo.")


if __name__ == "__main__":
    build()
