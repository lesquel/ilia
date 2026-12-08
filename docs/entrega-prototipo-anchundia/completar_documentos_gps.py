"""Completa Acta e Informe Técnico GPS con los 4 integrantes de ILIA."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.text.paragraph import Paragraph

OUT_DIR = Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia")
DOWNLOADS = Path(r"C:\Users\carlo\Downloads")

ACTA_IN = DOWNLOADS / "Acta proyecto 2026(2) - FINAL (3).docx"
INFORME_IN = DOWNLOADS / "Informe Técnico Proyecto Desarrollo Software 2026(2) Final (1).docx"

ACTA_OUT = OUT_DIR / "Acta_ILIA_GPS_compleada.docx"
INFORME_OUT = OUT_DIR / "Informe_Tecnico_ILIA_GPS_completado.docx"
ACTA_OUT_DL = DOWNLOADS / "Acta_ILIA_GPS_compleada.docx"
INFORME_OUT_DL = DOWNLOADS / "Informe_Tecnico_ILIA_GPS_completado.docx"

# Datos del grupo (correo institucional = e{cédula}@live.uleam.edu.ec)
LIDER = "Carlos Chile"
ESTUDIANTES = [
    {
        "full": "Carlos Chile",
        "ci": "1315125870",
        "email": "e1315125870@live.uleam.edu.ec",
        "role": "Director del proyecto (líder) · experiencia de estudio, certificados PDF, foro",
    },
    {
        "full": "Luis Figueroa",
        "ci": "2300372667",
        "email": "e2300372667@live.uleam.edu.ec",
        "role": "Desarrollador frontend/cliente · recorrido UI, laboratorio, paneles instructor/admin",
    },
    {
        "full": "Bryan Steven Menoscal Santana",
        "ci": "13168187",
        "email": "e13168187@live.uleam.edu.ec",
        "role": "Desarrollador backend/ops · same-host, LLM multi-proveedor, EVALs, recovery",
    },
    {
        "full": "Miquel Leopoldo Muñiz",
        "ci": "1313618686",
        "email": "e1313618686@live.uleam.edu.ec",
        "role": "Desarrollador contenido/media · cursos docentes, videos, mesa curricular",
    },
]
CLIENTE_ORG = "Dirección de Educación Complementaria — Alcaldía de Manta"
CLIENTE_REP = "Eduardo Calvache (Dirección de Educación Complementaria)"
PROYECTO = "ILIA — Plataforma de formación y certificación en Inteligencia Artificial"
CODIGO_ACTA = "ACD-GPS-G1-001"
CODIGO_INF = "IT-PDS-GPS-G1"
URL = "https://ilia-nu.vercel.app"
DOCENTE = "Ing. Carlos Eduardo Anchundia Betancourt Mg. Sc."
FECHA = "03/12/2026"


def set_para_text(para: Paragraph, text: str) -> None:
    """Reemplaza el texto del párrafo conservando el estilo del primer run si existe."""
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


def fill_acta() -> Path:
    doc = Document(str(ACTA_IN))

    set_para_text(
        doc.paragraphs[1],
        (
            f"Proyecto: {PROYECTO}\n"
            f"Código: [{CODIGO_ACTA}]  G1 = número del grupo\n"
            f"Fecha: [{FECHA}]\n"
            f"Hora: [10:00]\n"
            f"Lugar / Medio: [Microsoft Teams / reunión con cliente institucional]"
        ),
    )

    set_para_text(
        doc.paragraphs[3],
        (
            f"Cliente / Patrocinador: {CLIENTE_REP}\n"
            f"Empresa: {CLIENTE_ORG}\n"
            f"Representante del cliente: {CLIENTE_REP}\n"
            f"Equipo de desarrollo: Grupo 1 — ILIA (ULEAM, Gestión de Proyectos de Software)"
        ),
    )

    set_para_text(
        doc.paragraphs[10],
        (
            "El proyecto tiene como finalidad desarrollar una plataforma multiplataforma "
            "(web, con base para iOS/Android) de formación y certificación en inteligencia artificial "
            "para docentes, con evaluación por calidad de prompts (motor EVALs) y certificado verificable, "
            "para responder a la necesidad de negocio de dar continuidad, medición y evidencia después de las "
            "charlas presenciales de capacitación en IA gestionadas por la municipalidad. "
            "El enfoque de trabajo será ágil (iteraciones con entregas verticales), de acuerdo con el contexto "
            "del proyecto y el nivel de adaptabilidad requerido."
        ),
    )

    # Tabla desarrolladores (4 integrantes; fila 5 = no aplica)
    t0 = doc.tables[0]
    for i, m in enumerate(ESTUDIANTES, start=1):
        set_cell(t0.rows[i].cells[0], str(i))
        set_cell(t0.rows[i].cells[1], f"{m['full']}\nC.I.: {m['ci']}\n{m['email']}")
        set_cell(t0.rows[i].cells[2], m["role"])
    set_cell(t0.rows[5].cells[0], "5")
    set_cell(t0.rows[5].cells[1], "No aplica (grupo de 4 integrantes)")
    set_cell(t0.rows[5].cells[2], "—")

    # Tabla acuerdos
    acuerdos = [
        (
            "Alcance inicial",
            "Prototipo ILIA: registro/login, catálogo e inscripción, lecciones, laboratorio de prompts con evaluación, certificado PDF verificable, roles estudiante/instructor/admin; piloto orientado a docentes de Manta.",
        ),
        (
            "Entregables",
            "Aplicación web desplegable; API FastAPI; cursos para docentes; laboratorio EVALs; certificados con código/QR; paneles instructor y admin; documentación PRD/TRD; videos de presentación del prototipo.",
        ),
        (
            "Prioridades",
            "1) Recorrido docente (inscripción→lección→lab→certificado). 2) Evaluación real de prompts. 3) Continuidad tras charla presencial. 4) Operación same-host / multi-proveedor LLM.",
        ),
        (
            "Plazo",
            "Inicio: septiembre 2026. Entrega del prototipo piloto y evidencia en video: diciembre 2026 (fecha Moodle 04/12/2026; máxima 11/12/2026).",
        ),
        (
            "Responsables",
            f"Cliente: {CLIENTE_REP}. Equipo: "
            + f"{ESTUDIANTES[0]['full']} (líder); "
            + f"{ESTUDIANTES[1]['full']}; "
            + f"{ESTUDIANTES[2]['full']}; "
            + f"{ESTUDIANTES[3]['full']}.",
        ),
        (
            "Canal de comunicación",
            "Reuniones por Microsoft Teams / correo institucional; seguimiento interno por GitHub y reuniones semanales del grupo.",
        ),
        (
            "Criterios de aceptación",
            "El docente puede inscribirse, completar una lección, enviar un prompt al laboratorio y obtener certificado verificable; no se emiten certificados con notas de stub; el cliente valida el recorrido piloto.",
        ),
        (
            "Gestión de cambios",
            "Todo cambio deberá solicitarse por escrito y evaluarse antes de su aprobación.",
        ),
        (
            "Pruebas y validación",
            "El cliente revisará y validará cada entrega según los criterios definidos.",
        ),
        (
            "Seguimiento",
            "Reuniones de avance semanales del equipo y validaciones puntuales con el representante del cliente.",
        ),
    ]
    t1 = doc.tables[1]
    for i, (titulo, detalle) in enumerate(acuerdos, start=1):
        set_cell(t1.rows[i].cells[1], titulo)
        set_cell(t1.rows[i].cells[2], detalle)

    # RF
    set_para_text(doc.paragraphs[14], "RF-01. El docente (rol estudiante) puede registrarse, iniciar sesión e inscribirse a un curso/cohorte.")
    set_para_text(doc.paragraphs[15], "RF-02. El docente puede consumir lecciones, copiar pedidos listos y practicar en el laboratorio de prompts.")
    set_para_text(doc.paragraphs[16], "RF-03. El sistema evalúa la calidad del prompt y del resultado (EVALs) y permite emitir un certificado PDF verificable.")
    set_para_text(doc.paragraphs[17], "RF-04. El instructor puede gestionar cursos/entregas y el administrador puede gestionar usuarios, roles y cohortes.")

    # RNF
    set_para_text(doc.paragraphs[20], "Seguridad: autenticación con sesión segura (cookies httpOnly en web); contraseñas con hash; control de roles en backend; el stub no certifica.")
    set_para_text(doc.paragraphs[21], "Rendimiento: evaluación de prompts asíncrona; optimización de consultas en API para historial de laboratorio e inscripción.")
    set_para_text(doc.paragraphs[22], "Disponibilidad: piloto operable en entorno local/same-host y despliegue web de demostración; dependencia de proveedor LLM cuando no se usa stub.")
    set_para_text(doc.paragraphs[23], "Usabilidad: interfaz pensada para docentes (voz de aula); recorrido completo en minutos; responsive web.")
    set_para_text(doc.paragraphs[24], "Compatibilidad: web en Chrome/Edge (piloto); misma base de código para web y nativo (Expo).")

    set_para_text(doc.paragraphs[36], "Dependencia de pasantes/cobertura presencial de la municipalidad para el enganche inicial de docentes.")
    set_para_text(doc.paragraphs[37], "Costo y disponibilidad de proveedores LLM; riesgo de evaluar con stub si no hay clave configurada.")
    set_para_text(doc.paragraphs[39], "El cliente validará el piloto con docentes de Manta y mantendrá el canal de charlas presenciales.")
    set_para_text(doc.paragraphs[40], "El equipo dispone de infraestructura local (Docker/Compose) y de un despliegue web de demostración.")

    set_para_text(
        doc.paragraphs[54],
        (
            "El certificado acredita el cumplimiento de criterios de finalización del curso; no se presenta como "
            "acreditación ministerial u oficial. El primer segmento son docentes de Manta. Integrantes del grupo: "
            f"{', '.join(m['full'] for m in ESTUDIANTES)}. Prototipo: {URL}."
        ),
    )

    # Firmas — 4 integrantes; desarrollador 5 = no aplica
    t2 = doc.tables[2]
    set_cell(
        t2.rows[1].cells[0],
        (
            f"Líder del proyecto\n{ESTUDIANTES[0]['full']}\n"
            f"C.I.: {ESTUDIANTES[0]['ci']}\n"
            f"E–mail: {ESTUDIANTES[0]['email']}\n"
            "Celular: [Completar]"
        ),
    )
    set_cell(
        t2.rows[1].cells[3],
        (
            f"Cliente\n{CLIENTE_REP}\n"
            "C.I.: [Completar / institucional]\n"
            "E–mail: [Completar]\n"
            "Celular: [Completar]"
        ),
    )
    set_cell(
        t2.rows[3].cells[0],
        (
            f"Desarrollador 2\n{ESTUDIANTES[1]['full']}\n"
            f"C.I.: {ESTUDIANTES[1]['ci']}\n"
            f"E–mail: {ESTUDIANTES[1]['email']}\n"
            "Celular: [Completar]"
        ),
    )
    set_cell(
        t2.rows[3].cells[3],
        (
            f"Desarrollador 3\n{ESTUDIANTES[2]['full']}\n"
            f"C.I.: {ESTUDIANTES[2]['ci']}\n"
            f"E–mail: {ESTUDIANTES[2]['email']}\n"
            "Celular: [Completar]"
        ),
    )
    set_cell(
        t2.rows[5].cells[0],
        (
            f"Desarrollador 4\n{ESTUDIANTES[3]['full']}\n"
            f"C.I.: {ESTUDIANTES[3]['ci']}\n"
            f"E–mail: {ESTUDIANTES[3]['email']}\n"
            "Celular: [Completar]"
        ),
    )
    set_cell(
        t2.rows[5].cells[3],
        "Desarrollador 5\nNo aplica (grupo de 4 integrantes)\nC.I.: —\nE–mail: —\nCelular: —",
    )

    doc.save(str(ACTA_OUT))
    doc.save(str(ACTA_OUT_DL))
    return ACTA_OUT


def fill_informe() -> Path:
    doc = Document(str(INFORME_IN))

    set_para_text(doc.paragraphs[7], f"PROYECTO: {PROYECTO}")
    set_para_text(doc.paragraphs[8], f"CLIENTE: {CLIENTE_ORG} / {CLIENTE_REP}")
    set_para_text(doc.paragraphs[10], f"DIRECCIÓN WEB DEL PROYECTO DESPLEGADO: {URL}")
    set_para_text(doc.paragraphs[11], f"ENLACE AL PROYECTO EN LÍNEA: {URL}")
    set_para_text(doc.paragraphs[16], "GRUPO 1:")
    set_para_text(
        doc.paragraphs[17],
        f"LÍDER DEL GRUPO: {ESTUDIANTES[0]['full']} — {ESTUDIANTES[0]['email']} — C.I. {ESTUDIANTES[0]['ci']}",
    )
    set_para_text(
        doc.paragraphs[18],
        f"{ESTUDIANTES[1]['full']} — {ESTUDIANTES[1]['email']} — C.I. {ESTUDIANTES[1]['ci']}",
    )
    set_para_text(
        doc.paragraphs[19],
        f"{ESTUDIANTES[2]['full']} — {ESTUDIANTES[2]['email']} — C.I. {ESTUDIANTES[2]['ci']}",
    )
    set_para_text(
        doc.paragraphs[20],
        f"{ESTUDIANTES[3]['full']} — {ESTUDIANTES[3]['email']} — C.I. {ESTUDIANTES[3]['ci']}",
    )
    set_para_text(doc.paragraphs[21], "(Grupo de 4 integrantes — no aplica quinto estudiante)")
    set_para_text(doc.paragraphs[22], "INFORME TÉCNICO DEL PROYECTO DE DESARROLLO DE SOFTWARE DEL GRUPO 1 — ILIA")

    # Tabla datos generales
    tg = doc.tables[0]
    datos = [
        PROYECTO,
        CODIGO_INF,
        "1.0",
        f"{CLIENTE_ORG} ({CLIENTE_REP})",
        (
            f"1) {ESTUDIANTES[0]['full']} (líder) — C.I. {ESTUDIANTES[0]['ci']} — {ESTUDIANTES[0]['email']}. "
            f"2) {ESTUDIANTES[1]['full']} — C.I. {ESTUDIANTES[1]['ci']} — {ESTUDIANTES[1]['email']}. "
            f"3) {ESTUDIANTES[2]['full']} — C.I. {ESTUDIANTES[2]['ci']} — {ESTUDIANTES[2]['email']}. "
            f"4) {ESTUDIANTES[3]['full']} — C.I. {ESTUDIANTES[3]['ci']} — {ESTUDIANTES[3]['email']}."
        ),
        FECHA,
        FECHA,
        "Implementado (prototipo piloto / demostración web)",
        "Cubre el prototipo ILIA (alcance piloto): auth, catálogo, lecciones, laboratorio EVALs, certificados, roles instructor/admin, despliegue demo. No cubre pagos, tiendas de apps ni acreditación ministerial oficial.",
    ]
    for i, val in enumerate(datos):
        set_cell(tg.rows[i].cells[1], val)

    # Resumen ejecutivo (reemplazar bullets guía)
    set_para_text(
        doc.paragraphs[25],
        (
            "ILIA es una plataforma de formación en IA para docentes cuyo diferenciador es certificar por la calidad "
            "de los prompts y sus resultados, no por exámenes de opción múltiple. El cliente institucional es la "
            f"{CLIENTE_ORG}. El prototipo permite registro, cursos, laboratorio con motor EVALs y certificado PDF "
            "verificable. Demo: {URL}. Equipo: "
            + f"{ESTUDIANTES[0]['full']} (líder), "
            + f"{ESTUDIANTES[1]['full']}, "
            + f"{ESTUDIANTES[2]['full']} y "
            + f"{ESTUDIANTES[3]['full']}."
        ),
    )
    set_para_text(doc.paragraphs[26], "Problema: las charlas presenciales enganchan, pero faltan continuidad, medición del aprendizaje real y certificación con evidencia de que el docente sabe promptear.")
    set_para_text(doc.paragraphs[27], "Solución: plataforma multiplataforma (Expo + FastAPI) con lecciones prácticas, laboratorio de prompts evaluado por LLM y certificado con código/QR verificable.")
    set_para_text(doc.paragraphs[28], "Usuarios: Estudiante (docente que se capacita), Instructor (quien arma cursos en ILIA) y Administrador.")
    set_para_text(doc.paragraphs[29], "Beneficios: valor en la primera sesión, continuidad tras la charla municipal, evidencia objetiva de prompts y trazabilidad institucional del certificado.")
    set_para_text(doc.paragraphs[30], "Módulos: auth, catálogo/inscripción, lecciones, laboratorio EVALs, certificados, foro, instructor, admin, contenido curricular y media.")
    set_para_text(doc.paragraphs[31], "Calidad: CI con lint/tipos/tests; reglas para no certificar con stub; pruebas de recorrido piloto en web.")
    set_para_text(doc.paragraphs[32], "Limitaciones: piloto sin pagos ni hosting institucional definitivo; certificado no es acreditación ministerial; depende de clave LLM para notas reales.")

    # Introducción
    set_para_text(doc.paragraphs[34], "Este informe documenta el prototipo ILIA desarrollado por el Grupo 1 de Gestión de Proyectos de Software (ULEAM, 2026-2), en alianza con la Dirección de Educación Complementaria de la Alcaldía de Manta.")
    set_para_text(doc.paragraphs[35], "Contexto: capacitaciones docentes en horario extendido; necesidad de continuidad digital tras charlas presenciales de IA.")
    set_para_text(doc.paragraphs[36], "Situación actual: se certifica por asistencia o tests teóricos; no se verifica si la persona sabe usar prompts en su práctica docente.")
    set_para_text(doc.paragraphs[37], "Propósito: entregar un prototipo usable que forme, evalúe prompts y certifique con evidencia.")
    set_para_text(doc.paragraphs[38], "Destinatarios: docentes de colegio (estudiante en la app); instructores de la plataforma; administración municipal/operativa.")
    set_para_text(doc.paragraphs[39], "Justificación: el enganche presencial ya funciona; falta el paso 2 de formación continua medible.")
    set_para_text(doc.paragraphs[40], "Metodología: ágil con entregas verticales (Scrum-like), control de versiones en GitHub y validaciones con el cliente.")
    set_para_text(doc.paragraphs[41], "Alcance del informe: producto, requisitos, arquitectura, plan, seguridad, despliegue y conclusiones del prototipo piloto.")

    # Objetivos
    set_para_text(doc.paragraphs[44], "Desarrollar e implementar un prototipo de plataforma de formación y certificación en IA para docentes, con evaluación por prompts y certificado verificable, orientado al piloto de Manta.")
    set_para_text(doc.paragraphs[46], "Implementar el recorrido estudiante: autenticación, catálogo, lecciones y progreso.")
    set_para_text(doc.paragraphs[47], "Implementar el laboratorio de evaluación de prompts (EVALs) con proveedores LLM y reglas honestas de certificación.")
    set_para_text(doc.paragraphs[48], "Habilitar emisión y verificación de certificados PDF, más roles instructor/admin.")
    set_para_text(doc.paragraphs[49], "Publicar contenido curricular para docentes y evidenciar el prototipo ante el cliente y el docente de la asignatura.")

    # Alcance
    set_para_text(doc.paragraphs[52], "Auth, catálogo, inscripción, lecciones, laboratorio, certificados, foro, instructor, admin, contenido de cursos y media.")
    set_para_text(doc.paragraphs[53], "Registro/login, consumo de lecciones, envío de prompts, puntuación EVALs, PDF/código de certificado, gestión básica de cursos y usuarios.")
    set_para_text(doc.paragraphs[54], "LLM multi-proveedor; almacenamiento S3-compatible; despliegue web de demostración.")
    set_para_text(doc.paragraphs[55], "Web (piloto Chrome/Edge); base Expo para iOS/Android; roles estudiante, instructor y admin.")
    set_para_text(doc.paragraphs[57], "Pagos/freemium cobrado, SEO, publicación en tiendas, hosting institucional con TLS definitivo, más cursos interactivos avanzados.")
    set_para_text(doc.paragraphs[58], "Personalizaciones fuera del piloto municipal.")
    set_para_text(doc.paragraphs[59], "Sistemas académicos externos del Ministerio o nómina municipal (no integrados en este corte).")

    set_para_text(doc.paragraphs[65], "Presupuesto: costos de LLM asumidos por el equipo/plataforma en piloto; sin checkout.")
    set_para_text(doc.paragraphs[66], "Tiempo: semestre 2026(2); evidencia de prototipo en diciembre 2026.")
    set_para_text(doc.paragraphs[67], "No declarar el certificado como oficial/ministerial.")
    set_para_text(doc.paragraphs[68], "Docker Compose local; despliegue demo en Vercel; dependencia de proveedor LLM.")

    # Análisis
    set_para_text(doc.paragraphs[75], "Proceso actual: charla presencial → uso puntual de herramientas (p. ej. Gemini/NotebookLM) → poca continuidad y sin certificación por evidencia de prompts.")
    set_para_text(doc.paragraphs[76], "Actores: docentes de colegio, Dirección de Educación Complementaria, pasantes, equipo de desarrollo ULEAM.")
    set_para_text(doc.paragraphs[77], "Cuellos de botella: fatiga en horario extendido; cobertura dependiente de personas; certificados sin verificación de habilidad real.")
    set_para_text(doc.paragraphs[78], "Necesidad: continuidad digital, medición y certificación verificable tras la charla.")
    set_para_text(doc.paragraphs[79], "Diagrama del proceso actual: charla → demo útil → (hoy) abandono / (ILIA) curso + lab + certificado.")
    set_para_text(doc.paragraphs[80], "Riesgos: pasantes no asignados; costo LLM; alcance de estudiantes con tiempo limitado; malinterpretación del certificado.")

    # RF table
    rf = [
        ("RF-001", "Registro, login y sesión segura del docente", "Alta", "El usuario inicia sesión y accede a su perfil/cursos"),
        ("RF-002", "Catálogo, inscripción a curso/cohorte y progreso", "Alta", "El docente se inscribe y retoma lecciones"),
        ("RF-003", "Laboratorio de prompts con evaluación EVALs", "Alta", "La entrega recibe puntuación/feedback del motor"),
        ("RF-004", "Emisión y verificación de certificado PDF", "Alta", "Se emite PDF con código verificable; stub no certifica"),
        ("RF-005", "Roles instructor y administrador", "Alta", "Instructor revisa/edita; admin gestiona usuarios/cohortes"),
    ]
    trf = doc.tables[2]
    # Expand rows if needed - template has 3 data rows; we'll overwrite and add via last row duplication if possible
    while len(trf.rows) < len(rf) + 1:
        trf._tbl.append(deepcopy(trf.rows[-1]._tr))
    for i, rowdata in enumerate(rf, start=1):
        for j, val in enumerate(rowdata):
            set_cell(trf.rows[i].cells[j], val)

    rnf = [
        ("RNF-001", "Evaluación de prompts no bloquea la UI (flujo asíncrono/consultable)", "Alta", "La entrega obtiene identificador y estado consultable"),
        ("RNF-002", "Contraseñas con hash; cookies httpOnly en web", "Alta", "No hay tokens en localStorage en el flujo web del piloto"),
        ("RNF-003", "Permisos siempre revalidados en backend", "Alta", "Acciones no autorizadas responden 401/403"),
        ("RNF-004", "Compatible con navegadores Chromium del piloto", "Media", "Recorrido verificado en Chrome/Edge del entorno de demo"),
        ("RNF-005", "LLM multi-proveedor configurable por entorno", "Alta", "health/ready reporta proveedor; stub no certifica"),
    ]
    trnf = doc.tables[3]
    while len(trnf.rows) < len(rnf) + 1:
        trnf._tbl.append(deepcopy(trnf.rows[-1]._tr))
    for i, rowdata in enumerate(rnf, start=1):
        for j, val in enumerate(rowdata):
            set_cell(trnf.rows[i].cells[j], val)

    set_para_text(doc.paragraphs[85], "Protección de datos: no tratar prompts con datos sensibles de menores; retención y avisos en el dominio educativo.")
    set_para_text(doc.paragraphs[86], "Políticas internas: roles y auditoría de acciones admin (p. ej. revocación de certificados).")
    set_para_text(doc.paragraphs[87], "Accesibilidad: mejoras de contraste y formularios; evolución continua.")
    set_para_text(doc.paragraphs[88], "No se declara equivalencia a acreditación profesional/ministerial.")

    set_para_text(doc.paragraphs[90], "No se emite certificado con notas del stub o simuladas.")
    set_para_text(doc.paragraphs[91], "Solo roles autorizados gestionan cursos, cohortes, usuarios y revocaciones.")
    set_para_text(doc.paragraphs[92], "La evaluación del laboratorio se basa en prompt + resultado según rúbrica; el instructor puede revisar.")

    # Historias de usuario
    hu = [
        ("HU-001", "Como docente, quiero inscribirme y estudiar una lección para preparar mi próxima clase", "Completo la lección y puedo copiar un pedido usable"),
        ("HU-002", "Como docente, quiero enviar un prompt al laboratorio y recibir puntuación", "La entrega queda evaluada con feedback"),
        ("HU-003", "Como docente, quiero obtener un certificado verificable al cumplir criterios", "Descargo PDF y el código verifica sin cuenta"),
        ("HU-004", "Como instructor, quiero revisar entregas y editar el curso", "Veo roster/entregas y puedo publicar contenido"),
        ("HU-005", "Como admin, quiero crear cohortes y gestionar roles", "Los cambios quedan aplicados y auditables"),
    ]
    thu = doc.tables[4]
    while len(thu.rows) < len(hu) + 1:
        thu._tbl.append(deepcopy(thu.rows[-1]._tr))
    for i, rowdata in enumerate(hu, start=1):
        for j, val in enumerate(rowdata):
            set_cell(thu.rows[i].cells[j], val)

    set_para_text(doc.paragraphs[94], "Casos de uso principales: autenticarse; explorar catálogo; estudiar lección; enviar prompt; emitir/verificar certificado; moderar/revisar como instructor; administrar usuarios.")
    set_para_text(doc.paragraphs[95], "Historias de usuario priorizadas en la tabla HU (docente, instructor, admin).")
    set_para_text(doc.paragraphs[96], "Diagrama de casos de uso: ver anexos / documentación del repositorio.")
    set_para_text(doc.paragraphs[97], "Flujo feliz: registro → inscripción → lección → laboratorio → certificado → verificación pública.")
    set_para_text(doc.paragraphs[98], f"Prototipo en línea: {URL}. Mockup histórico en docs/mockup del repositorio.")

    # Diseño técnico
    set_para_text(doc.paragraphs[100], "Arquitectura cliente-servidor multiplataforma: cliente Expo (React Native + Web) + API FastAPI + PostgreSQL; edge same-host en piloto; evaluación por RunEvaluation.")
    set_para_text(doc.paragraphs[101], "Diagrama: cliente ↔ edge/API ↔ PostgreSQL / S3-compatible / proveedor LLM.")
    set_para_text(doc.paragraphs[102], "Componentes: apps/mobile (UI), apps/api (features Clean Architecture), storage de media, motor EVALs.")
    set_para_text(doc.paragraphs[103], "Expo, TypeScript, TanStack Query, FastAPI, SQLAlchemy async, Alembic, Docker Compose, RustFS/S3, Vercel (demo).")
    set_para_text(doc.paragraphs[104], "TypeScript (cliente) y Python (API).")
    set_para_text(doc.paragraphs[105], "Expo Router, React Native Web, FastAPI, TanStack Query.")
    set_para_text(doc.paragraphs[106], "PostgreSQL 17.")
    set_para_text(doc.paragraphs[107], f"Demo web: {URL}. Piloto local por Docker Compose.")
    set_para_text(doc.paragraphs[108], "Proveedores LLM (Anthropic/OpenAI/Gemini/DeepSeek/compatible); almacenamiento de objetos S3.")
    set_para_text(doc.paragraphs[109], "Clean Architecture por features; lint/format (ruff/eslint); tipado estricto en cliente.")
    set_para_text(doc.paragraphs[110], "Errores HTTP tipados; validación de contratos; fallback de LLM solo si el proveedor no está disponible.")
    set_para_text(doc.paragraphs[111], "Migraciones Alembic; volúmenes en Compose; plan de sync/producción documentado en scripts del equipo.")

    # Modelo de datos table
    ents = [
        ("Usuario (app_user)", "id, nombre, correo, hash contraseña, rol, avatar", "Tiene plan; se inscribe a cohortes/cursos"),
        ("Curso / lección", "slug, título, módulos, contenido, media", "Un curso tiene muchas lecciones y actividades"),
        ("Entrega de laboratorio", "prompt, resultado, puntuación, estado, uso LLM", "Pertenece a un usuario y actividad"),
        ("Certificado", "código, criterios, estado, PDF cliente", "Se verifica públicamente por código"),
        ("Cohorte / foro", "código cohorte, módulo, mensajes", "Alcance por inscripción e instructor"),
    ]
    tent = doc.tables[5]
    while len(tent.rows) < len(ents) + 1:
        tent._tbl.append(deepcopy(tent.rows[-1]._tr))
    for i, rowdata in enumerate(ents, start=1):
        for j, val in enumerate(rowdata):
            set_cell(tent.rows[i].cells[j], val)

    set_para_text(doc.paragraphs[114], "Modelo alineado a tablas de usuario, curso, inscripción, entregas de evaluación, certificados, cohortes y foro (ver migraciones Alembic en apps/api).")

    # Plan desarrollo
    set_para_text(doc.paragraphs[118], "Metodología ágil con entregas verticales y priorización del recorrido piloto.")
    set_para_text(doc.paragraphs[119], "GitHub Issues/Projects y documentación en docs/.")
    set_para_text(doc.paragraphs[120], "Git + GitHub.")
    set_para_text(doc.paragraphs[121], "Ramas feature/* hacia main; PRs con CI.")
    set_para_text(doc.paragraphs[122], "Listo = funcional en el recorrido, pruebas relevantes en verde, sin errores críticos y documentado.")

    plan = [
        ("Planificación", "Levantamiento con cliente municipal / PRD", LIDER, "09/2026", "09/2026", "Completado"),
        ("Análisis", "Requisitos, fichas de curso, alcance piloto", "Luis Figueroa / Bryan Menoscal", "09/2026", "10/2026", "Completado"),
        ("Diseño", "Arquitectura, UI, currículo", "Luis Figueroa / Miquel Muñiz", "09/2026", "11/2026", "Completado"),
        ("Desarrollo", "Auth, lecciones, lab, certificados, contenido", "Los 4 integrantes según roles", "09/2026", "11/2026", "Completado"),
        ("Pruebas", "CI, recorrido piloto, reglas stub/certificado", "Bryan Menoscal / equipo", "10/2026", "12/2026", "Completado"),
        ("Despliegue", "Demo web y operación local Compose", "Miquel Muñiz / Bryan Menoscal", "11/2026", "12/2026", "Completado"),
        ("Cierre", "Acta, informe, videos de evidencia", LIDER + " / grupo", "12/2026", "12/2026", "En curso"),
    ]
    tp = doc.tables[6]
    for i, rowdata in enumerate(plan, start=1):
        for j, val in enumerate(rowdata):
            set_cell(tp.rows[i].cells[j], val)

    # Seguridad bullets already numbered - enrich key lines
    set_para_text(doc.paragraphs[125], "Control de acceso por roles estudiante, instructor y administrador (autorización en API).")
    set_para_text(doc.paragraphs[126], "Autenticación segura: cookies httpOnly en web; bearer en nativo.")
    set_para_text(doc.paragraphs[127], "Autorización revalidada en backend para acciones sensibles (emitir/revocar, admin, instructor).")
    set_para_text(doc.paragraphs[128], "Contraseñas con Argon2/hash; secretos solo en entorno.")
    set_para_text(doc.paragraphs[129], "Validación de entrada; ORM; CSRF en flujos cookie; sanidad de contenido de usuario.")
    set_para_text(doc.paragraphs[130], "Sesión con access/refresh; renovación sin dejar tokens en localStorage web.")
    set_para_text(doc.paragraphs[131], "Auditoría de bootstrap admin y revocaciones.")
    set_para_text(doc.paragraphs[132], "Volúmenes/persistencia en Compose; estrategia de backup según entorno destino.")
    set_para_text(doc.paragraphs[133], "Reversión por redeploy de imagen/versión conocida; migraciones controladas.")
    set_para_text(doc.paragraphs[134], "Aviso de no pegar datos sensibles de estudiantes menores en prompts.")

    # Implementación table
    impl = [
        ("Ambiente de desarrollo", "Docker Compose + Expo web; API FastAPI; PostgreSQL; RustFS"),
        ("Ambiente de pruebas", f"CI en GitHub; demo {URL}; cuentas de prueba del equipo"),
        ("Ambiente de producción", "Demo en Vercel; piloto institucional pendiente de host/TLS definitivo"),
        ("Requisitos de hardware", "PC desarrollo 8GB+ RAM; servidor según Compose"),
        ("Requisitos de software", "Node.js, Python/uv, Docker, PostgreSQL 17"),
        ("Base de datos", "PostgreSQL 17 + Alembic"),
        ("Variables de entorno", "ILIA_LLM_*, ILIA_STORAGE_*, EXPO_PUBLIC_*, cookies/CORS"),
        ("Procedimiento de instalación", "Ver README del repo: compose up, seed catálogo, create-admin"),
        ("Procedimiento de actualización", "Rebuild imágenes / redeploy Vercel tras CI"),
        ("Plan de reversión", "Volver a deploy anterior; no migrar destruye datos sin respaldo"),
    ]
    ti = doc.tables[7]
    for i, (k, v) in enumerate(impl, start=1):
        set_cell(ti.rows[i].cells[0], k)
        set_cell(ti.rows[i].cells[1], v)

    set_para_text(doc.paragraphs[137], "Se cumplió el objetivo de entregar un prototipo vertical usable para docentes con evaluación por prompts.")
    set_para_text(doc.paragraphs[138], "Alcance piloto cubierto; fuera de alcance (pagos, tiendas, acreditación oficial) quedó explícito.")
    set_para_text(doc.paragraphs[139], "Problemas: dependencia de LLM, coordinación de contenido/media y límites de tiempo del equipo.")
    set_para_text(doc.paragraphs[140], "Limitaciones: demo web ≠ producción municipal; certificado no ministerial.")
    set_para_text(doc.paragraphs[141], "Riesgos pendientes: host definitivo, pasantes, costo de tokens.")
    set_para_text(doc.paragraphs[142], "Mejoras: pruebas en dispositivos reales, más cursos, correo transaccional propio.")
    set_para_text(doc.paragraphs[143], "Trabajos futuros: expansión Manta Capacita, hardening productivo, pagos si aplica.")
    set_para_text(doc.paragraphs[144], "Decisión final propuesta: aceptado con observaciones (piloto válido para demostración y continuidad formativa).")

    set_para_text(doc.paragraphs[151], "Repositorio del proyecto ILIA (código fuente) y demo web https://ilia-nu.vercel.app")
    set_para_text(doc.paragraphs[154], "Acta de acuerdo cliente–equipo (documento adjunto del grupo).")
    set_para_text(doc.paragraphs[156], "Evidencia de videos de presentación del prototipo (PDF de enlaces Moodle).")

    # Control versiones
    tv = doc.tables[8]
    set_cell(tv.rows[1].cells[0], "1.0")
    set_cell(tv.rows[1].cells[1], FECHA)
    set_cell(tv.rows[1].cells[2], LIDER)
    set_cell(tv.rows[1].cells[3], "Versión inicial del informe técnico ILIA — Grupo 1")
    set_cell(tv.rows[1].cells[4], LIDER)
    set_cell(tv.rows[2].cells[0], "1.1")
    set_cell(tv.rows[2].cells[1], FECHA)
    set_cell(tv.rows[2].cells[2], "Luis Figueroa / Bryan Menoscal / Miquel Muñiz")
    set_cell(tv.rows[2].cells[3], "Aportes por integrante, RF/RNF y plan de desarrollo")
    set_cell(tv.rows[2].cells[4], LIDER)
    set_cell(tv.rows[3].cells[0], "1.2")
    set_cell(tv.rows[3].cells[1], FECHA)
    set_cell(tv.rows[3].cells[2], "Grupo 1 ILIA")
    set_cell(tv.rows[3].cells[3], "Versión final para entrega docente Anchundia")
    set_cell(tv.rows[3].cells[4], LIDER)

    # Riesgos table keep structure but tune
    tr = doc.tables[1]
    riesgos = [
        ("Retraso por disponibilidad de estudiantes", "Media", "Alto", "Roles claros y alcance piloto recortado"),
        ("Cambios de requisitos del cliente", "Media", "Medio", "Acta de acuerdos y control de cambios"),
        ("Notas stub confundidas con evaluación real", "Media", "Alto", "Regla: stub no certifica; health/ready visible"),
        ("Malinterpretación del certificado como oficial", "Media", "Alto", "Redacción explícita en producto y documentos"),
    ]
    while len(tr.rows) < len(riesgos) + 1:
        tr._tbl.append(deepcopy(tr.rows[-1]._tr))
    for i, rowdata in enumerate(riesgos, start=1):
        for j, val in enumerate(rowdata):
            set_cell(tr.rows[i].cells[j], val)

    doc.save(str(INFORME_OUT))
    doc.save(str(INFORME_OUT_DL))
    return INFORME_OUT


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    a = fill_acta()
    i = fill_informe()
    print("OK", a)
    print("OK", i)
    print("OK", ACTA_OUT_DL)
    print("OK", INFORME_OUT_DL)


if __name__ == "__main__":
    main()
