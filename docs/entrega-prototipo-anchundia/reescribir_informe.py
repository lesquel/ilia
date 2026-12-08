"""Reescribe el Informe Técnico ILIA con estructura académica correcta."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.text.paragraph import Paragraph

TEMPLATE = Path(
    r"C:\Users\carlo\Downloads\Informe Técnico Proyecto Desarrollo Software 2026(2) Final (1).docx"
)
OUT_DIR = Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia")
OUT = OUT_DIR / "Informe_Tecnico_ILIA_GPS_estructurado.docx"
OUT_DL = Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_estructurado.docx")

URL = "https://ilia-nu.vercel.app"
FECHA = "13/10/2026"
HORA = "16:00"
MEDIO = "Google Meet"

MIEMBROS = [
    {
        "full": "Carlos Chile",
        "ci": "1315125870",
        "email": "e1315125870@live.uleam.edu.ec",
        "cel": "0997426572",
        "rol": "Líder del grupo · experiencia de estudio, certificados PDF, foro",
    },
    {
        "full": "Luis Figueroa",
        "ci": "2300372667",
        "email": "e2300372667@live.uleam.edu.ec",
        "cel": "0993646247",
        "rol": "Desarrollador cliente · recorrido UI, laboratorio, paneles instructor/admin",
    },
    {
        "full": "Bryan Steven Menoscal Santana",
        "ci": "13168187",
        "email": "e13168187@live.uleam.edu.ec",
        "cel": "0997399441",
        "rol": "Desarrollador backend/ops · same-host, LLM, EVALs, recovery",
    },
    {
        "full": "Miquel Leopoldo Muñiz",
        "ci": "1313618686",
        "email": "e1313618686@live.uleam.edu.ec",
        "cel": "0992568789",
        "rol": "Desarrollador contenido/media · cursos docentes, videos, currículo",
    },
]


def set_text(para: Paragraph, text: str) -> None:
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


def ensure_rows(table, needed_data_rows: int) -> None:
    while len(table.rows) < needed_data_rows + 1:
        table._tbl.append(deepcopy(table.rows[-1]._tr))


def fill_table(table, rows: list[tuple[str, ...]]) -> None:
    ensure_rows(table, len(rows))
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            set_cell(table.rows[i].cells[j], val)
    # clear leftover template rows
    for i in range(len(rows) + 1, len(table.rows)):
        for cell in table.rows[i].cells:
            set_cell(cell, "")


def main() -> None:
    doc = Document(str(TEMPLATE))

    # Portada
    set_text(doc.paragraphs[7], "PROYECTO: ILIA — Plataforma de formación y certificación en Inteligencia Artificial")
    set_text(
        doc.paragraphs[8],
        "CLIENTE: Dirección de Educación Complementaria — Alcaldía de Manta "
        "(Representante: Eduardo Calvache)",
    )
    set_text(doc.paragraphs[10], f"DIRECCIÓN WEB DEL PROYECTO DESPLEGADO: {URL}")
    set_text(doc.paragraphs[11], f"ENLACE AL PROYECTO EN LÍNEA: {URL}")
    set_text(doc.paragraphs[16], "GRUPO 1 (4 integrantes):")
    set_text(
        doc.paragraphs[17],
        f"LÍDER DEL GRUPO: {MIEMBROS[0]['full']} — {MIEMBROS[0]['email']} — "
        f"C.I. {MIEMBROS[0]['ci']} — Cel. {MIEMBROS[0]['cel']}",
    )
    set_text(
        doc.paragraphs[18],
        f"{MIEMBROS[1]['full']} — {MIEMBROS[1]['email']} — "
        f"C.I. {MIEMBROS[1]['ci']} — Cel. {MIEMBROS[1]['cel']}",
    )
    set_text(
        doc.paragraphs[19],
        f"{MIEMBROS[2]['full']} — {MIEMBROS[2]['email']} — "
        f"C.I. {MIEMBROS[2]['ci']} — Cel. {MIEMBROS[2]['cel']}",
    )
    set_text(
        doc.paragraphs[20],
        f"{MIEMBROS[3]['full']} — {MIEMBROS[3]['email']} — "
        f"C.I. {MIEMBROS[3]['ci']} — Cel. {MIEMBROS[3]['cel']}",
    )
    set_text(doc.paragraphs[21], "No aplica quinto integrante.")
    set_text(
        doc.paragraphs[22],
        "INFORME TÉCNICO DEL PROYECTO DE DESARROLLO DE SOFTWARE DEL GRUPO 1 — ILIA",
    )

    # 1. Datos generales (tabla 0)
    tg = doc.tables[0]
    datos = [
        "ILIA — Plataforma de formación y certificación en Inteligencia Artificial",
        "IT-PDS-GPS-G1",
        "1.0",
        "Dirección de Educación Complementaria — Alcaldía de Manta / Eduardo Calvache",
        " | ".join(
            f"{m['full']} ({m['rol'].split('·')[0].strip()}) — C.I. {m['ci']} — {m['email']} — Cel. {m['cel']}"
            for m in MIEMBROS
        ),
        FECHA,
        FECHA,
        "Implementado (prototipo piloto / demostración web)",
        "Este informe cubre el prototipo piloto de ILIA: autenticación, catálogo, lecciones, "
        "laboratorio EVALs, certificados, roles instructor/admin, contenido curricular y despliegue demo. "
        "No cubre pagos, publicación en tiendas ni acreditación ministerial oficial.",
    ]
    for i, val in enumerate(datos):
        set_cell(tg.rows[i].cells[1], val)

    # 2. Resumen ejecutivo — prosa + bullets claros
    set_text(
        doc.paragraphs[25],
        "ILIA es una plataforma de formación en inteligencia artificial dirigida a docentes. "
        "Su diferenciador es que no certifica por asistencia ni por exámenes de opción múltiple, "
        "sino por la calidad de los prompts que el docente escribe y de los resultados que obtiene. "
        "El proyecto responde a la necesidad de la Dirección de Educación Complementaria de la "
        "Alcaldía de Manta de dar continuidad, medición y evidencia después de las charlas "
        f"presenciales de capacitación en IA. La reunión de acuerdos con el cliente se realizó por "
        f"{MEDIO} el {FECHA}, con inicio a las {HORA}.",
    )
    set_text(
        doc.paragraphs[26],
        "Problema que resuelve: las charlas enganchan, pero faltan continuidad digital, medición del aprendizaje real y certificación con evidencia de que el docente sabe promptear.",
    )
    set_text(
        doc.paragraphs[27],
        "Solución implementada: prototipo multiplataforma (Expo + FastAPI) con cursos prácticos, laboratorio de prompts evaluado por LLM (EVALs) y certificado PDF verificable por código/QR.",
    )
    set_text(
        doc.paragraphs[28],
        "Usuarios principales: Estudiante (docente de colegio que se capacita), Instructor (quien arma y revisa cursos en ILIA) y Administrador.",
    )
    set_text(
        doc.paragraphs[29],
        "Beneficios: valor aplicable en la primera sesión, continuidad tras la charla municipal y trazabilidad institucional del certificado.",
    )
    set_text(
        doc.paragraphs[30],
        "Módulos y entregables: autenticación, catálogo e inscripción, lecciones, laboratorio EVALs, certificados, foro, paneles instructor/admin, contenido curricular y media.",
    )
    set_text(
        doc.paragraphs[31],
        "Resultados de calidad: CI con lint, tipos y pruebas; regla de no certificar con stub; recorrido piloto verificado en web.",
    )
    set_text(
        doc.paragraphs[32],
        "Limitaciones: piloto sin pagos ni hosting institucional definitivo; el certificado no es acreditación ministerial; las notas reales dependen de un proveedor LLM configurado.",
    )

    # 3. Introducción — prosa
    set_text(
        doc.paragraphs[34],
        "El presente informe técnico documenta el desarrollo del prototipo ILIA por el Grupo 1 de la "
        "asignatura Gestión de Proyectos de Software (ULEAM, octavo semestre 2026-2), bajo la tutoría "
        "del Ing. Carlos Eduardo Anchundia Betancourt Mg. Sc. El trabajo se realizó en alianza con la "
        "Dirección de Educación Complementaria de la Alcaldía de Manta.",
    )
    set_text(
        doc.paragraphs[35],
        "Contexto organizacional: las capacitaciones docentes ocurren en horario extendido; la municipalidad ya cuenta con charlas presenciales de IA que demuestran ahorro de tiempo, pero necesita un recurso digital de continuidad.",
    )
    set_text(
        doc.paragraphs[36],
        "Situación actual y problema: se certifica por asistencia o por tests teóricos; no se verifica si la persona sabe usar prompts en su práctica docente.",
    )
    set_text(
        doc.paragraphs[37],
        "Propósito del proyecto: entregar un prototipo usable que forme, evalúe prompts y certifique con evidencia verificable.",
    )
    set_text(
        doc.paragraphs[38],
        "Usuarios destinatarios: docentes de colegio (rol Estudiante en la plataforma), instructores de contenido e institución municipal/operativa (admin).",
    )
    set_text(
        doc.paragraphs[39],
        "Justificación: el enganche presencial ya funciona; faltaba el paso 2 de formación continua medible y certificable.",
    )
    set_text(
        doc.paragraphs[40],
        "Metodología: enfoque ágil con entregas verticales (Scrum-like), control de versiones en GitHub, integración continua y validaciones con el cliente.",
    )
    set_text(
        doc.paragraphs[41],
        "Alcance del informe: describe producto, requisitos, arquitectura, plan de desarrollo, seguridad, despliegue, conclusiones y anexos del prototipo piloto.",
    )

    # 4. Objetivos
    set_text(
        doc.paragraphs[44],
        "Desarrollar e implementar un prototipo de plataforma de formación y certificación en inteligencia artificial para docentes, con evaluación por prompts y certificado verificable, orientado al piloto de Manta.",
    )
    set_text(doc.paragraphs[46], "Implementar el recorrido del estudiante: autenticación, catálogo, lecciones y progreso.")
    set_text(doc.paragraphs[47], "Implementar el laboratorio de evaluación de prompts (EVALs) con proveedores LLM y reglas honestas de certificación.")
    set_text(doc.paragraphs[48], "Habilitar emisión y verificación de certificados PDF, junto con roles instructor y administrador.")
    set_text(doc.paragraphs[49], "Publicar contenido curricular para docentes y evidenciar el prototipo ante el cliente y el docente de la asignatura.")

    # 5. Alcance
    set_text(doc.paragraphs[52], "Módulos incluidos: autenticación, catálogo, inscripción, lecciones, laboratorio, certificados, foro, instructor, administrador, contenido de cursos y media.")
    set_text(doc.paragraphs[53], "Funcionalidades incluidas: registro/login, consumo de lecciones, envío de prompts, puntuación EVALs, PDF/código de certificado, gestión básica de cursos y usuarios.")
    set_text(doc.paragraphs[54], "Integraciones incluidas: LLM multi-proveedor, almacenamiento S3-compatible y despliegue web de demostración.")
    set_text(doc.paragraphs[55], "Usuarios y dispositivos: roles Estudiante, Instructor y Administrador; web en Chrome/Edge para el piloto; misma base Expo para iOS/Android.")
    set_text(doc.paragraphs[57], "Funcionalidades futuras: pagos, SEO, publicación en tiendas, hosting institucional con TLS definitivo y cursos interactivos avanzados.")
    set_text(doc.paragraphs[58], "Personalizaciones no solicitadas: fuera del piloto municipal acordado.")
    set_text(doc.paragraphs[59], "Sistemas no integrados: plataformas académicas del Ministerio o sistemas de nómina municipal.")
    set_text(doc.paragraphs[61], "Se dispone de conexión a internet para consumir lecciones, media y proveedores LLM.")
    set_text(doc.paragraphs[62], "Se puede acceder a servicios externos de LLM y almacenamiento de objetos según configuración del entorno.")
    set_text(doc.paragraphs[63], f"El cliente participó en la validación; reunión de acuerdos el {FECHA} por {MEDIO} a las {HORA}.")
    set_text(doc.paragraphs[65], "Presupuesto: costos de LLM asumidos por el equipo/plataforma en piloto; sin checkout de pagos.")
    set_text(doc.paragraphs[66], "Tiempo de entrega: semestre 2026(2); evidencia del prototipo en diciembre 2026.")
    set_text(doc.paragraphs[67], "Normativa: no declarar el certificado como oficial o ministerial.")
    set_text(doc.paragraphs[68], "Infraestructura: Docker Compose en local, demo en Vercel y dependencia de proveedor LLM.")
    set_text(doc.paragraphs[70], "El sistema cumple los requisitos funcionales aprobados para el piloto.")
    set_text(doc.paragraphs[71], "Las pruebas críticas del recorrido y la regla de no certificar con stub han sido aplicadas.")
    set_text(doc.paragraphs[72], "La documentación técnica y de acuerdos fue entregada.")
    set_text(doc.paragraphs[73], "El cliente validó las funcionalidades principales del recorrido piloto.")

    # 6. Análisis del problema
    set_text(
        doc.paragraphs[75],
        "Proceso actual: charla presencial → demostración puntual de herramientas (Gemini/NotebookLM) → uso aislado → poca continuidad y sin certificación por evidencia de prompts.",
    )
    set_text(
        doc.paragraphs[76],
        "Actores: docentes de colegio, Dirección de Educación Complementaria, pasantes municipales y el equipo de desarrollo ULEAM.",
    )
    set_text(
        doc.paragraphs[77],
        "Cuellos de botella: fatiga en horario extendido, cobertura dependiente de personas y certificados sin verificación de habilidad real.",
    )
    set_text(
        doc.paragraphs[78],
        "Necesidades del negocio: continuidad digital, medición del aprendizaje y certificación verificable después de la charla.",
    )
    set_text(
        doc.paragraphs[79],
        "Proceso objetivo con ILIA: charla → demo útil → curso en plataforma → laboratorio de prompts → certificado verificable.",
    )
    set_text(
        doc.paragraphs[80],
        "Riesgos iniciales: pasantes no asignados, costo de LLM, disponibilidad limitada del equipo estudiantil y malinterpretación del certificado como título oficial.",
    )

    # Riesgos table
    fill_table(
        doc.tables[1],
        [
            ("Retraso por disponibilidad del equipo", "Media", "Alto", "Roles claros y alcance piloto recortado"),
            ("Cambios de requisitos del cliente", "Media", "Medio", "Acta de acuerdos y control de cambios"),
            ("Notas stub confundidas con evaluación real", "Media", "Alto", "Regla: stub no certifica; health/ready visible"),
            ("Malinterpretación del certificado como oficial", "Media", "Alto", "Redacción explícita en producto y documentos"),
        ],
    )

    # 7. Requisitos — tablas RF/RNF
    fill_table(
        doc.tables[2],
        [
            ("RF-001", "Registro, login y sesión segura del docente", "Alta", "El usuario inicia sesión y accede a su perfil/cursos"),
            ("RF-002", "Catálogo, inscripción a curso/cohorte y progreso", "Alta", "El docente se inscribe y retoma lecciones"),
            ("RF-003", "Laboratorio de prompts con evaluación EVALs", "Alta", "La entrega recibe puntuación y feedback del motor"),
            ("RF-004", "Emisión y verificación de certificado PDF", "Alta", "Se emite PDF con código verificable; stub no certifica"),
            ("RF-005", "Roles instructor y administrador", "Alta", "Instructor revisa/edita; admin gestiona usuarios/cohortes"),
        ],
    )
    fill_table(
        doc.tables[3],
        [
            ("RNF-001", "Evaluación de prompts no bloquea la interfaz", "Alta", "La entrega obtiene identificador y estado consultable"),
            ("RNF-002", "Contraseñas con hash; cookies httpOnly en web", "Alta", "No hay tokens en localStorage en el flujo web del piloto"),
            ("RNF-003", "Permisos revalidados siempre en backend", "Alta", "Acciones no autorizadas responden 401/403"),
            ("RNF-004", "Compatibilidad con navegadores Chromium del piloto", "Media", "Recorrido verificado en Chrome/Edge"),
            ("RNF-005", "LLM multi-proveedor configurable por entorno", "Alta", "health/ready reporta proveedor; stub no certifica"),
        ],
    )

    set_text(doc.paragraphs[85], "Protección de datos personales: no tratar en prompts datos sensibles de menores; avisos en el dominio educativo.")
    set_text(doc.paragraphs[86], "Políticas internas de seguridad: roles y auditoría de acciones administrativas (por ejemplo, revocación de certificados).")
    set_text(doc.paragraphs[87], "Accesibilidad: se mejoró contraste y formularios; la evolución continúa.")
    set_text(doc.paragraphs[88], "Requisitos legales/sectoriales: el certificado no se declara equivalente a acreditación profesional o ministerial.")

    # 8. Reglas de negocio (fix heading level if needed - template has Heading 2 wrongly; leave content)
    set_text(doc.paragraphs[89], "8. Reglas de negocio")
    doc.paragraphs[89].style = doc.styles["Heading 1"]
    set_text(doc.paragraphs[90], "No se emite certificado con notas del stub o simuladas.")
    set_text(doc.paragraphs[91], "Solo roles autorizados gestionan cursos, cohortes, usuarios y revocaciones.")
    set_text(doc.paragraphs[92], "La evaluación del laboratorio se basa en prompt y resultado según rúbrica; el instructor puede revisar.")

    # 9. Especificación funcional
    set_text(
        doc.paragraphs[94],
        "Casos de uso principales: autenticarse; explorar catálogo; estudiar lección; enviar prompt al laboratorio; emitir y verificar certificado; revisar entregas como instructor; administrar usuarios y cohortes.",
    )
    set_text(
        doc.paragraphs[95],
        "Historias de usuario: se priorizaron recorridos de docente, instructor y administrador (ver tabla HU).",
    )
    set_text(
        doc.paragraphs[96],
        "Diagramas de casos de uso: se mantienen como anexo/repositorio; el flujo operativo se describe a continuación.",
    )
    set_text(
        doc.paragraphs[97],
        "Flujo de trabajo feliz: registro → inscripción → lección → laboratorio → certificado → verificación pública.",
    )
    set_text(
        doc.paragraphs[98],
        f"Prototipos y pantallas: prototipo en línea en {URL}; mockup histórico en docs/mockup del repositorio.",
    )

    fill_table(
        doc.tables[4],
        [
            ("HU-001", "Como docente, quiero inscribirme y estudiar una lección para preparar mi próxima clase", "Completo la lección y puedo copiar un pedido usable"),
            ("HU-002", "Como docente, quiero enviar un prompt al laboratorio y recibir puntuación", "La entrega queda evaluada con feedback"),
            ("HU-003", "Como docente, quiero obtener un certificado verificable al cumplir criterios", "Descargo PDF y el código verifica sin cuenta"),
            ("HU-004", "Como instructor, quiero revisar entregas y editar el curso", "Veo roster/entregas y puedo publicar contenido"),
            ("HU-005", "Como administrador, quiero crear cohortes y gestionar roles", "Los cambios quedan aplicados y auditables"),
        ],
    )

    # 10. Diseño técnico
    set_text(
        doc.paragraphs[100],
        "Arquitectura: cliente-servidor multiplataforma. Cliente Expo (React Native + Web) + API FastAPI + PostgreSQL; en el piloto, edge same-host; evaluación mediante RunEvaluation.",
    )
    set_text(doc.paragraphs[101], "Diagrama lógico: Cliente ↔ Edge/API ↔ PostgreSQL / almacenamiento S3-compatible / proveedor LLM.")
    set_text(doc.paragraphs[102], "Componentes: apps/mobile (UI), apps/api (Clean Architecture por features), storage de media y motor EVALs.")
    set_text(doc.paragraphs[103], "Tecnologías: Expo, TypeScript, TanStack Query, FastAPI, SQLAlchemy async, Alembic, Docker Compose, RustFS/S3, Vercel (demo).")
    set_text(doc.paragraphs[104], "Lenguajes: TypeScript en el cliente y Python en la API.")
    set_text(doc.paragraphs[105], "Frameworks/librerías: Expo Router, React Native Web, FastAPI, TanStack Query.")
    set_text(doc.paragraphs[106], "Base de datos: PostgreSQL 17.")
    set_text(doc.paragraphs[107], f"Servidor/proveedor: demo web en {URL}; piloto local con Docker Compose.")
    set_text(doc.paragraphs[108], "Integraciones externas: proveedores LLM (Anthropic, OpenAI, Gemini, DeepSeek u openai-compatible) y almacenamiento de objetos S3.")
    set_text(doc.paragraphs[109], "Convenciones: Clean Architecture por features; lint/format (ESLint/Ruff); tipado estricto en cliente.")
    set_text(doc.paragraphs[110], "Errores: respuestas HTTP tipadas, validación de contratos y fallback de LLM solo si el proveedor no está disponible.")
    set_text(doc.paragraphs[111], "Respaldo y recuperación: migraciones Alembic, volúmenes en Compose y redeploy a versión conocida.")

    # 11. Modelo de datos
    set_text(doc.paragraphs[112], "11. Modelo de datos")
    doc.paragraphs[112].style = doc.styles["Heading 1"]
    set_text(
        doc.paragraphs[114],
        "El modelo se alinea a las migraciones Alembic de apps/api. Entidades principales: usuario, curso/lección, entrega de laboratorio, certificado, cohorte y foro.",
    )
    fill_table(
        doc.tables[5],
        [
            ("Usuario (app_user)", "id, nombre, correo, hash de contraseña, rol, avatar", "Se inscribe a cursos/cohortes y tiene plan"),
            ("Curso / lección", "slug, título, módulos, contenido, media", "Un curso contiene muchas lecciones y actividades"),
            ("Entrega de laboratorio", "prompt, resultado, puntuación, estado, uso LLM", "Pertenece a un usuario y a una actividad"),
            ("Certificado", "código, criterios, estado; PDF generado en cliente", "Se verifica públicamente por código"),
            ("Cohorte / foro", "código de cohorte, módulo, mensajes", "Alcance según inscripción e instructor"),
        ],
    )

    # 12. Plan de desarrollo
    set_text(doc.paragraphs[118], "Metodología de trabajo: ágil con entregas verticales y priorización del recorrido piloto.")
    set_text(doc.paragraphs[119], "Herramientas de gestión: GitHub Issues/Projects y documentación en docs/.")
    set_text(doc.paragraphs[120], "Control de versiones: Git + GitHub.")
    set_text(doc.paragraphs[121], "Estrategia de ramas: feature/* hacia main mediante pull requests con CI.")
    set_text(doc.paragraphs[122], "Definición de listo: funcional en el recorrido, pruebas relevantes en verde, sin errores críticos y documentado.")

    fill_table(
        doc.tables[6],
        [
            ("Planificación", "Levantamiento con cliente / PRD", MIEMBROS[0]["full"], "09/2026", "09/2026", "Completado"),
            ("Análisis", "Requisitos, fichas de curso, alcance piloto", f"{MIEMBROS[1]['full']} / {MIEMBROS[2]['full']}", "09/2026", "10/2026", "Completado"),
            ("Diseño", "Arquitectura, UI y currículo", f"{MIEMBROS[1]['full']} / {MIEMBROS[3]['full']}", "09/2026", "11/2026", "Completado"),
            ("Desarrollo", "Auth, lecciones, lab, certificados, contenido", "Los 4 integrantes según roles", "09/2026", "11/2026", "Completado"),
            ("Pruebas", "CI, recorrido piloto, reglas stub/certificado", f"{MIEMBROS[2]['full']} / equipo", "10/2026", "12/2026", "Completado"),
            ("Despliegue", "Demo web y operación local Compose", f"{MIEMBROS[3]['full']} / {MIEMBROS[2]['full']}", "11/2026", "12/2026", "Completado"),
            ("Cierre", "Acta, informe y videos de evidencia", f"{MIEMBROS[0]['full']} / grupo", "12/2026", "12/2026", "En curso"),
        ],
    )

    # 13. Seguridad
    set_text(doc.paragraphs[125], "Control de acceso por roles estudiante, instructor y administrador, con autorización en la API.")
    set_text(doc.paragraphs[126], "Autenticación segura: cookies httpOnly en web y bearer en nativo.")
    set_text(doc.paragraphs[127], "Autorización revalidada en backend para acciones sensibles (emitir/revocar, admin, instructor).")
    set_text(doc.paragraphs[128], "Contraseñas con hash (Argon2); secretos únicamente en variables de entorno.")
    set_text(doc.paragraphs[129], "Protección mediante validación de entrada, ORM, CSRF en flujos cookie y saneamiento de contenido de usuario.")
    set_text(doc.paragraphs[130], "Gestión de sesiones con access/refresh; en web no se almacenan tokens en localStorage.")
    set_text(doc.paragraphs[131], "Auditoría de bootstrap de administrador y de revocaciones.")
    set_text(doc.paragraphs[132], "Persistencia en volúmenes de Compose; respaldos según el entorno destino.")
    set_text(doc.paragraphs[133], "Recuperación por redeploy de versión conocida y migraciones controladas.")
    set_text(doc.paragraphs[134], "Cumplimiento de protección de datos: aviso de no pegar datos sensibles de menores en prompts.")

    # 14. Implementación
    fill_table(
        doc.tables[7],
        [
            ("Ambiente de desarrollo", "Docker Compose + Expo web; API FastAPI; PostgreSQL; RustFS"),
            ("Ambiente de pruebas", f"CI en GitHub; demo {URL}; cuentas de prueba del equipo"),
            ("Ambiente de producción", "Demo en Vercel; piloto institucional pendiente de host/TLS definitivo"),
            ("Requisitos de hardware", "Equipo de desarrollo con 8 GB RAM o más; servidor según Compose"),
            ("Requisitos de software", "Node.js, Python/uv, Docker, PostgreSQL 17"),
            ("Base de datos", "PostgreSQL 17 + Alembic"),
            ("Variables de entorno", "ILIA_LLM_*, ILIA_STORAGE_*, EXPO_PUBLIC_*, CORS y cookies"),
            ("Procedimiento de instalación", "Ver README: compose up, seed del catálogo y create-admin"),
            ("Procedimiento de actualización", "Rebuild de imágenes / redeploy en Vercel tras CI"),
            ("Plan de reversión", "Volver al deploy anterior; no destruir datos sin respaldo"),
        ],
    )

    # 15. Conclusiones
    set_text(doc.paragraphs[137], "Cumplimiento de objetivos: se entregó un prototipo vertical usable para docentes con evaluación por prompts.")
    set_text(doc.paragraphs[138], "Cumplimiento del alcance: el piloto quedó cubierto; lo fuera de alcance (pagos, tiendas, acreditación oficial) se documentó explícitamente.")
    set_text(doc.paragraphs[139], "Problemas encontrados: dependencia de LLM, coordinación de contenido/media y límites de tiempo del equipo.")
    set_text(doc.paragraphs[140], "Limitaciones: la demo web no equivale a producción municipal; el certificado no es ministerial.")
    set_text(doc.paragraphs[141], "Riesgos pendientes: host definitivo, asignación de pasantes y costo de tokens.")
    set_text(doc.paragraphs[142], "Recomendaciones: probar en dispositivos reales, ampliar cursos y añadir correo transaccional propio.")
    set_text(doc.paragraphs[143], "Trabajos futuros: expansión hacia Manta Capacita, hardening productivo y pagos si el cliente lo requiere.")
    set_text(doc.paragraphs[144], "Decisión final propuesta: aceptado con observaciones (piloto válido para demostración y continuidad formativa).")

    # 16. Anexos
    set_text(doc.paragraphs[146], "Glosario técnico: EVALs, prompt, cohorte, stub, same-host, estudiante vs instructor.")
    set_text(doc.paragraphs[147], "Diccionario de datos: ver migraciones y modelo de la sección 11.")
    set_text(doc.paragraphs[148], "Manual de usuario: recorrido docente en la demo web.")
    set_text(doc.paragraphs[149], "Manual técnico: README, PRD y TRD del repositorio.")
    set_text(doc.paragraphs[150], "Manual de instalación: README y docs/deploy.env.example.")
    set_text(doc.paragraphs[151], f"Código fuente / demo: repositorio ILIA y {URL}.")
    set_text(doc.paragraphs[152], "Diagramas adicionales: arquitectura y mockups en docs/.")
    set_text(doc.paragraphs[153], "Presupuesto detallado: costos LLM variables según uso; sin checkout en piloto.")
    set_text(doc.paragraphs[154], f"Actas de reuniones: acta de acuerdo cliente–equipo; reunión {MEDIO} {FECHA} {HORA}.")
    set_text(doc.paragraphs[155], "Registro de cambios: historial Git y control de versiones de este informe.")
    set_text(doc.paragraphs[156], "Evidencia de pruebas/videos: PDF de enlaces Moodle de la presentación del prototipo.")

    # 17. Control de versiones
    fill_table(
        doc.tables[8],
        [
            ("1.0", FECHA, MIEMBROS[0]["full"], "Versión inicial estructurada del informe técnico ILIA", MIEMBROS[0]["full"]),
            ("1.1", FECHA, "Grupo 1 ILIA", "Integración de datos de integrantes, RF/RNF y plan", MIEMBROS[0]["full"]),
            ("1.2", FECHA, "Grupo 1 ILIA", "Versión final reestructurada para entrega docente Anchundia", MIEMBROS[0]["full"]),
        ],
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for path in (OUT, OUT_DL):
        try:
            doc.save(str(path))
            print(f"OK {path}")
        except PermissionError:
            alt = path.with_name(path.stem + "_v2.docx")
            doc.save(str(alt))
            print(f"OK {alt}")


if __name__ == "__main__":
    main()
