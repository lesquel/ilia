"""3 diapositivas ILIA — cumplen portada del Video 1 del docente Anchundia."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt, Emu

ROOT = Path(__file__).resolve().parent
CAP = ROOT / "capturas"
OUT = ROOT / "ILIA_3_Diapositivas.pptx"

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


def add_p(tf, text, *, size=14, bold=False, color=INK, before=4):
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


def build():
    prs = Presentation()
    prs.slide_width = W
    prs.slide_height = H
    blank = prs.slide_layouts[6]

    # ---------- 1 PORTADA (requisito 1 del docente) ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)

    wordmark = CAP / "ilia-wordmark.png"
    lockup = CAP / "ilia-lockup.jpg"
    if wordmark.exists():
        pic(s, wordmark, Inches(0.7), Inches(0.35), height=Inches(0.45))
    elif lockup.exists():
        pic(s, lockup, Inches(0.7), Inches(0.3), height=Inches(0.55))
    else:
        tb(s, Inches(0.7), Inches(0.35), Inches(2), Inches(0.4), "ILIA", size=20, bold=True, color=BLUE)

    tb(s, Inches(0.7), Inches(1.0), Inches(7.2), Inches(0.35), "PRESENTACIÓN DEL PROYECTO COMPLETO · VIDEO 1", size=12, bold=True, color=BLUE_DEEP)
    tb(
        s,
        Inches(0.7),
        Inches(1.4),
        Inches(7.2),
        Inches(1.6),
        "ILIA\nFormación en IA certificada con prompts reales",
        size=32,
        bold=True,
        color=INK,
        font="Georgia",
    )

    meta_box = card(s, Inches(0.7), Inches(3.35), Inches(7.2), Inches(3.5))
    lines = [
        ("Asignatura", "Gestión de Proyectos de Software"),
        ("Universidad", "ULEAM"),
        ("Docente", "Ing. Carlos Anchundia"),
        ("Tema", "ILIA — plataforma de formación y certificación en IA"),
        ("Cliente", "Dirección de Educación Complementaria — Alcaldía de Manta"),
        ("Líder", "Carlos Chile"),
        ("Integrantes", "Carlos Chile · Luis Figueroa · Bryan Menoscal · Miquel Muñiz"),
    ]
    y0 = 3.5
    for i, (k, v) in enumerate(lines):
        tb(s, Inches(0.95), Inches(y0 + i * 0.42), Inches(1.7), Inches(0.35), k, size=12, bold=True, color=BLUE_DEEP)
        tb(s, Inches(2.7), Inches(y0 + i * 0.42), Inches(4.9), Inches(0.35), v, size=13, color=INK)

    landing = CAP / "01-landing.png"
    pic(s, landing, Inches(8.15), Inches(1.15), width=Inches(4.7))
    tb(s, Inches(8.15), Inches(6.85), Inches(4.7), Inches(0.35), "Captura real · landing del proyecto", size=11, color=MUTED, align=PP_ALIGN.CENTER)

    # ---------- 2 PROTOTIPO + CAPTURAS ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.55), Inches(0.3), Inches(12), Inches(0.3), "EL PROYECTO · QUÉ ENTREGAMOS AL CLIENTE", size=12, bold=True, color=BLUE_DEEP)
    tb(
        s,
        Inches(0.55),
        Inches(0.65),
        Inches(12.2),
        Inches(0.7),
        "Cursos para docentes, laboratorio que evalúa prompts y certificado verificable",
        size=26,
        bold=True,
        color=INK,
        font="Georgia",
    )

    # three value cards
    valores = [
        ("Problema", "Charlas que enganchan, pero sin continuidad ni certificación con evidencia."),
        ("Solución", "ILIA: aprendes haciendo prompts; EVALs puntúa pedido y resultado."),
        ("Alcance del proyecto", "Inscripción → lección → laboratorio → PDF con código verificable."),
    ]
    for i, (h, body) in enumerate(valores):
        x = 0.55 + i * 4.2
        card(s, Inches(x), Inches(1.5), Inches(4.0), Inches(1.55))
        tb(s, Inches(x + 0.2), Inches(1.65), Inches(3.6), Inches(0.3), h, size=14, bold=True, color=BLUE_DEEP)
        tb(s, Inches(x + 0.2), Inches(2.05), Inches(3.6), Inches(0.85), body, size=13, color=MUTED)

    # screenshots row
    shots = [
        (CAP / "02-catalogo.png", "Catálogo de cursos"),
        (CAP / "03-login.png", "Inicio de sesión"),
        (CAP / "04-curso.png", "Ficha de curso / temario"),
    ]
    for i, (path, label) in enumerate(shots):
        x = 0.55 + i * 4.2
        pic(s, path, Inches(x), Inches(3.3), width=Inches(4.0))
        tb(s, Inches(x), Inches(6.95), Inches(4.0), Inches(0.3), label, size=12, bold=True, color=MUTED, align=PP_ALIGN.CENTER)

    # ---------- 3 APORTES + MAPA DE VIDEOS ----------
    s = prs.slides.add_slide(blank)
    bg(s)
    bar(s)
    tb(s, Inches(0.55), Inches(0.3), Inches(12), Inches(0.3), "APORTES DEL EQUIPO · MAPA DE LOS 6 VIDEOS", size=12, bold=True, color=BLUE_DEEP)
    tb(
        s,
        Inches(0.55),
        Inches(0.65),
        Inches(12.2),
        Inches(0.55),
        "Orden al juntar: entra → contenido → certifica → evaluación",
        size=24,
        bold=True,
        color=INK,
        font="Georgia",
    )

    # Orden = flujo del docente: entra → contenido → certifica → evaluación
    aportes = [
        (
            "Video 3 · Luis Figueroa",
            "Entra a la app",
            "Home, catálogo, laboratorio UI, paneles instructor/admin",
            "Demo: home → catálogo → lab → panel",
        ),
        (
            "Video 4 · Miquel Muñiz",
            "Ve el curso",
            "Landing, cursos docentes, videos/TTS, mesa curricular",
            "Demo: curso → video → pedido de aula",
        ),
        (
            "Video 5 · Carlos Chile",
            "Estudia y certifica",
            "Lección, prompts copiables, práctica, PDF del certificado",
            "Demo: lección → pedido → certificado PDF",
        ),
        (
            "Video 6 · Bryan Menoscal",
            "Cómo se evalúa",
            "LLM multi-proveedor, EVALs, recovery, stub no certifica",
            "Demo: health/LLM → lab → recovery",
        ),
    ]
    for i, (title, role, done, demo) in enumerate(aportes):
        y = 1.4 + i * 1.25
        card(s, Inches(0.55), Inches(y), Inches(12.2), Inches(1.15))
        tb(s, Inches(0.75), Inches(y + 0.12), Inches(5.5), Inches(0.3), title, size=15, bold=True, color=INK)
        tb(s, Inches(6.4), Inches(y + 0.12), Inches(6.0), Inches(0.3), role, size=13, bold=True, color=BLUE_DEEP)
        tb(s, Inches(0.75), Inches(y + 0.45), Inches(11.7), Inches(0.3), done, size=13, color=MUTED)
        tb(s, Inches(0.75), Inches(y + 0.75), Inches(11.7), Inches(0.3), demo, size=13, bold=True, color=INK)

    tb(
        s,
        Inches(0.55),
        Inches(6.55),
        Inches(12.2),
        Inches(0.7),
        "Video 1 = estas 3 diapositivas (líder) · Video 2 = evidencia ante el cliente · Videos 3–6 = grabación de pantalla del proyecto en https://ilia-nu.vercel.app",
        size=12,
        color=MUTED,
    )

    # save with fallbacks if locked
    for path in (OUT, ROOT / "ILIA_3_Diapositivas_v2.pptx"):
        try:
            prs.save(path)
            print(f"OK {path}")
            break
        except PermissionError:
            continue
    else:
        raise PermissionError("Cerrá el PowerPoint abierto e intentá de nuevo.")


if __name__ == "__main__":
    build()
