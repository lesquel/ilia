"""Reescribe el informe técnico en lenguaje claro (fácil de entender)."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt

SOURCES = [
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_ERD_claro.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_PROYECTO_v2.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_final.docx"),
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_final.docx"),
]

OUTS = [
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_CLARO.docx"),
    Path(r"C:\Users\carlo\Downloads\Informe_Tecnico_ILIA_GPS_final.docx"),
    Path(r"C:\Users\carlo\Music\ilia\docs\entrega-prototipo-anchundia\Informe_Tecnico_ILIA_GPS_final.docx"),
]


def set_text(para, text: str, size: int | None = 11) -> None:
    """Reemplaza el texto del párrafo conservando el primer run si existe."""
    if para.runs:
        para.runs[0].text = text
        for r in para.runs[1:]:
            r.text = ""
        if size is not None:
            para.runs[0].font.size = Pt(size)
            para.runs[0].font.name = "Calibri"
            rPr = para.runs[0]._element.get_or_add_rPr()
            rFonts = rPr.get_or_add_rFonts()
            rFonts.set(qn("w:ascii"), "Calibri")
            rFonts.set(qn("w:hAnsi"), "Calibri")
    else:
        run = para.add_run(text)
        if size is not None:
            run.font.size = Pt(size)
            run.font.name = "Calibri"


def set_cell(cell, text: str) -> None:
    if not cell.paragraphs:
        return
    p = cell.paragraphs[0]
    set_text(p, text, size=10)
    for extra in cell.paragraphs[1:]:
        set_text(extra, "", size=10)


# Textos claros indexados por número de párrafo del informe actual
CLEAR: dict[int, str] = {
    25: (
        "ILIA es una plataforma para capacitar a docentes en inteligencia artificial. "
        "Lo distinto es cómo certifica: no basta con asistir a una charla ni con un examen de opción múltiple. "
        "El docente demuestra que sabe escribir buenos prompts (pedidos claros a la IA) y obtener resultados útiles en el aula. "
        "El proyecto nace de un pedido de la Dirección de Educación Complementaria de la Alcaldía de Manta: "
        "después de las charlas presenciales hace falta continuidad digital, medición real y un certificado con evidencia. "
        "La reunión de acuerdos con el cliente fue por Google Meet el 13/10/2026 a las 16:00."
    ),
    26: (
        "Problema: las charlas motivan, pero después no hay un espacio digital para seguir practicando, "
        "medir si el docente realmente aprendió a promptear, ni entregar un certificado que se pueda verificar."
    ),
    27: (
        "Solución: una aplicación multiplataforma (móvil y web con Expo, y API con FastAPI) con cursos prácticos, "
        "un laboratorio donde se evalúan los prompts con un modelo de lenguaje (EVALs) "
        "y un certificado PDF que cualquiera puede comprobar con un código o QR."
    ),
    28: (
        "Quiénes lo usan: el Estudiante (docente de colegio que se capacita), "
        "el Instructor (quien arma y revisa cursos) y el Administrador (quien gestiona usuarios y cohortes)."
    ),
    29: (
        "Beneficios: en la primera sesión el docente ya se lleva algo aplicable; "
        "la municipalidad gana continuidad después de la charla; "
        "y el certificado deja rastro verificable para la institución."
    ),
    30: (
        "Qué incluye el producto: inicio de sesión, catálogo e inscripción a cursos, lecciones, "
        "laboratorio de prompts (EVALs), certificados, foro, paneles de instructor y administrador, "
        "contenido curricular y archivos multimedia."
    ),
    31: (
        "Calidad: hay integración continua (revisión automática de código, tipos y pruebas). "
        "Regla clave: si la evaluación está en modo de prueba (stub), no se emite certificado. "
        "El recorrido completo se verificó en la demo web."
    ),
    32: (
        "Límites claros: en esta entrega no hay pagos ni el hosting definitivo de la Alcaldía; "
        "el certificado no es un título del Ministerio; "
        "y las notas reales dependen de tener configurado un proveedor de IA."
    ),
    34: (
        "Este informe describe cómo el Grupo 1 desarrolló ILIA en la asignatura Gestión de Proyectos de Software "
        "(ULEAM, octavo semestre 2026-2), con la tutoría del Ing. Carlos Eduardo Anchundia Betancourt Mg. Sc. "
        "El trabajo se hizo en alianza con la Dirección de Educación Complementaria de la Alcaldía de Manta."
    ),
    35: (
        "Contexto: las capacitaciones docentes suelen ser en horario extendido. "
        "La municipalidad ya tiene charlas de IA que muestran ahorro de tiempo, "
        "pero necesita un recurso digital para que el aprendizaje no se quede solo en esa jornada."
    ),
    36: (
        "Situación actual: muchas capacitaciones certifican por asistencia o por tests teóricos. "
        "Eso no prueba si la persona sabe usar prompts en su trabajo diario como docente."
    ),
    37: (
        "Propósito: entregar una plataforma lista para usar que forme, evalúe prompts y certifique con evidencia comprobables."
    ),
    38: (
        "Destinatarios: docentes de colegio (en la app aparecen como Estudiante), "
        "instructores de contenido y el personal municipal/operativo (Administrador)."
    ),
    39: (
        "Por qué tiene sentido: la charla presencial ya engancha. "
        "Faltaba el segundo paso: formación continua que se pueda medir y certificar."
    ),
    40: (
        "Cómo trabajamos: método ágil, con entregas pequeñas y completas (una función usable por vez), "
        "código en GitHub, pruebas automáticas y revisiones con el cliente."
    ),
    41: (
        "Este informe cubre: el producto, los requisitos, la arquitectura, el plan de trabajo, "
        "la seguridad, el despliegue, las conclusiones y los anexos de ILIA."
    ),
    44: (
        "Desarrollar e implementar una plataforma de formación y certificación en inteligencia artificial para docentes, "
        "con evaluación por prompts y certificado verificable, pensada para el despliegue en Manta."
    ),
    46: "Poner en marcha el recorrido del estudiante: registrarse, ver cursos, estudiar lecciones y guardar su progreso.",
    47: "Construir el laboratorio de prompts (EVALs), con conexión a proveedores de IA y la regla de no certificar con notas de prueba.",
    48: "Permitir emitir y verificar certificados en PDF, y habilitar los roles de instructor y administrador.",
    49: "Publicar contenido pensado para docentes y demostrar el proyecto al cliente y al docente de la asignatura.",
    52: (
        "Incluye: autenticación, catálogo, inscripción, lecciones, laboratorio, certificados, foro, "
        "panel de instructor, panel de administrador, contenido de cursos y multimedia."
    ),
    53: (
        "El usuario puede registrarse e iniciar sesión, estudiar lecciones, enviar prompts al laboratorio, "
        "recibir una puntuación, descargar un certificado con código verificable "
        "y —según su rol— gestionar cursos o usuarios."
    ),
    54: (
        "Se conecta con proveedores de IA (LLM), con almacenamiento de archivos compatible con S3 "
        "y con una demo web publicada."
    ),
    55: (
        "Roles: Estudiante, Instructor y Administrador. "
        "La demo del proyecto se usa en Chrome o Edge. "
        "El mismo código Expo sirve también para iOS y Android."
    ),
    57: (
        "No incluye (por ahora): pagos, SEO, publicación en tiendas de apps, "
        "el servidor institucional definitivo con certificado TLS propio, ni cursos interactivos muy avanzados."
    ),
    58: "No se hicieron personalizaciones fuera de lo acordado con la municipalidad.",
    59: "No se integra con plataformas del Ministerio ni con sistemas de nómina municipal.",
    61: "Se asume que hay internet para ver lecciones, media y usar los proveedores de IA.",
    62: "Se asume acceso a un servicio de IA y a un almacenamiento de archivos, según la configuración del entorno.",
    63: "El cliente participó en la validación. La reunión de acuerdos fue el 13/10/2026 por Google Meet a las 16:00.",
    65: "Presupuesto: el costo de usar la IA en esta entrega lo asume el equipo/plataforma. No hay cobros al usuario.",
    66: "Tiempo: semestre 2026(2). La evidencia del proyecto se entrega en diciembre 2026.",
    67: "Norma importante: el certificado de ILIA no se presenta como título oficial ni ministerial.",
    68: "Infraestructura: en local se usa Docker Compose; la demo está en Vercel; depende de un proveedor de IA.",
    70: "El sistema cumple los requisitos funcionales acordados para el proyecto.",
    71: "Se probaron el recorrido principal y la regla de no emitir certificado con notas de prueba (stub).",
    72: "Se entregó la documentación técnica y el acta de acuerdos.",
    73: "El cliente validó las funciones principales del recorrido en la plataforma.",
    75: (
        "Hoy el proceso suele ser: charla presencial → demo rápida de herramientas (por ejemplo Gemini o NotebookLM) → "
        "cada docente sigue solo → poca continuidad y sin certificado basado en evidencia de prompts."
    ),
    76: (
        "Actores: docentes de colegio, la Dirección de Educación Complementaria, "
        "pasantes municipales y el equipo de desarrollo de ULEAM."
    ),
    77: (
        "Dónde se traba: cansancio por el horario extendido, dependencia de pocas personas para cubrir, "
        "y certificados que no prueban habilidad real."
    ),
    78: "Lo que necesita el negocio: continuidad digital, medición del aprendizaje y un certificado que se pueda verificar.",
    79: (
        "Proceso con ILIA: charla → demo útil → curso en la plataforma → laboratorio de prompts → certificado verificable."
    ),
    80: (
        "Riesgos previstos: pasantes no asignados, costo de la IA, poco tiempo del equipo estudiantil "
        "y que alguien confunda el certificado con un título oficial."
    ),
    85: (
        "Datos personales: en los prompts no se deben pegar datos sensibles de menores. "
        "Hay avisos en el entorno educativo."
    ),
    86: "Seguridad interna: roles claros y registro de acciones administrativas (por ejemplo, revocar un certificado).",
    87: "Accesibilidad: se mejoró el contraste y los formularios; el trabajo en esto continúa.",
    88: "Marco legal: el certificado no se declara equivalente a una acreditación profesional o ministerial.",
    90: "Regla 1: no se emite certificado si la nota viene del modo de prueba (stub) o está simulada.",
    91: "Regla 2: solo los roles autorizados pueden gestionar cursos, cohortes, usuarios y revocaciones.",
    92: (
        "Regla 3: el laboratorio evalúa el prompt y el resultado según una rúbrica. "
        "El instructor puede revisar la entrega."
    ),
    94: (
        "Casos de uso principales: iniciar sesión; ver el catálogo; estudiar una lección; "
        "enviar un prompt al laboratorio; emitir y verificar un certificado; "
        "revisar entregas como instructor; administrar usuarios y cohortes."
    ),
    95: "Historias de usuario: se priorizaron los recorridos de docente, instructor y administrador (ver tabla).",
    96: "Los diagramas de casos de uso están en el repositorio; aquí se describe el flujo operativo.",
    97: (
        "Flujo feliz (camino normal): registro → inscripción al curso → lección → "
        "laboratorio → certificado → verificación pública del código."
    ),
    98: (
        "Dónde probarlo: la demo en línea está en https://ilia-nu.vercel.app. "
        "El mockup histórico está en docs/mockup del repositorio."
    ),
    100: (
        "Arquitectura en pocas palabras: hay un cliente (app Expo para web y móvil) que habla con una API (FastAPI) "
        "y una base de datos (PostgreSQL). "
        "En el proyecto, cliente y API se sirven bajo el mismo dominio. "
        "La evaluación de prompts la hace el servicio RunEvaluation."
    ),
    101: (
        "Diagrama lógico: Cliente ↔ API ↔ PostgreSQL / archivos (almacenamiento tipo S3) / proveedor de IA."
    ),
    102: (
        "Piezas principales: apps/mobile (pantallas), apps/api (backend organizado por módulos), "
        "almacenamiento de media y motor de EVALs."
    ),
    103: (
        "Tecnologías: Expo, TypeScript, TanStack Query, FastAPI, SQLAlchemy, Alembic, Docker Compose, "
        "almacenamiento S3 (RustFS) y Vercel para la demo."
    ),
    104: "Lenguajes: TypeScript en el cliente y Python en la API.",
    105: "Frameworks: Expo Router y React Native Web en el cliente; FastAPI y TanStack Query en el stack.",
    106: "Base de datos: PostgreSQL 17.",
    107: "Servidores: demo web en https://ilia-nu.vercel.app; en el computador del equipo se usa Docker Compose.",
    108: (
        "Integraciones: proveedores de IA (Anthropic, OpenAI, Gemini, DeepSeek u otros compatibles) "
        "y almacenamiento de archivos tipo S3."
    ),
    109: (
        "Convenciones del equipo: backend por módulos (features), lint/format automático "
        "y tipado estricto en el cliente."
    ),
    110: (
        "Errores: la API responde con códigos HTTP claros y valida los datos de entrada. "
        "Si el proveedor de IA no está disponible, hay un modo de respaldo; ese modo no certifica."
    ),
    111: (
        "Respaldo: las migraciones de base de datos van con Alembic; "
        "en local los datos viven en volúmenes de Docker; se puede volver a una versión conocida del software."
    ),
    114: (
        "El modelo de datos sale de las migraciones Alembic y de los modelos SQLAlchemy en apps/api. "
        "La figura se lee por columnas: Identidad → Catálogo → Aprendizaje → Evaluación → Comunidad. "
        "En corto: Usuario + Curso + Cohorte = Inscripción; el Curso se parte en Módulo y Lección; "
        "la Inscripción genera Progreso y Certificado; Módulo + Rúbrica definen Actividad y Entrega."
    ),
    118: "Método de trabajo: ágil, con entregas pequeñas y priorizando el recorrido completo del estudiante.",
    119: "Gestión: GitHub (Issues/Projects) y documentación en la carpeta docs/.",
    120: "Control de versiones: Git y GitHub.",
    121: "Ramas: cada función se desarrolla en feature/* y entra a main con pull request y CI.",
    122: (
        "Definición de listo: la función sirve en el recorrido real, las pruebas importantes pasan, "
        "no hay errores críticos y quedó documentada."
    ),
    125: "Acceso por roles: Estudiante, Instructor y Administrador. Los permisos se aplican en la API.",
    126: (
        "Inicio de sesión seguro: en la web se usan cookies httpOnly (el navegador las guarda sin que el JavaScript las lea); "
        "en la app nativa se usa un token bearer."
    ),
    127: (
        "Antes de acciones sensibles (emitir o revocar certificados, administrar, editar como instructor) "
        "el servidor vuelve a comprobar el permiso."
    ),
    128: "Las contraseñas se guardan con hash Argon2. Las claves secretas solo viven en variables de entorno.",
    129: (
        "Protección: se validan los datos de entrada, se usa ORM (sin armar SQL a mano), "
        "hay protección CSRF en los flujos con cookie y se limpia el contenido que escribe el usuario."
    ),
    130: (
        "Sesiones con token de acceso y de refresco. "
        "En la web del proyecto los tokens no se guardan en localStorage."
    ),
    131: "Se registra en auditoría la creación del administrador inicial y las revocaciones de certificados.",
    132: "Los datos locales se guardan en volúmenes de Docker Compose. Los respaldos dependen del entorno final.",
    133: "Si algo falla, se puede volver a desplegar una versión conocida y aplicar migraciones controladas.",
    134: "Protección de datos: se advierte no pegar en los prompts información sensible de menores.",
    137: "Objetivos: se entregó una plataforma usable de punta a punta para docentes, con evaluación por prompts.",
    138: (
        "Alcance: lo acordado quedó cubierto. "
        "Lo que quedó fuera (pagos, tiendas de apps, acreditación oficial) está escrito de forma explícita."
    ),
    139: (
        "Dificultades: dependencia del proveedor de IA, coordinación de contenido y multimedia, "
        "y el tiempo limitado del equipo."
    ),
    140: (
        "Límites: la demo web no es todavía el servidor definitivo de la Alcaldía; "
        "el certificado no es ministerial."
    ),
    141: "Riesgos que siguen abiertos: host definitivo, asignación de pasantes y costo de tokens de IA.",
    142: "Recomendaciones: probar en celulares reales, ampliar el catálogo de cursos y añadir correo propio del sistema.",
    143: (
        "Siguiente etapa posible: crecer hacia Manta Capacita, endurecer el entorno de producción "
        "y, si el cliente lo pide, agregar pagos."
    ),
    144: (
        "Decisión propuesta: aceptar el proyecto con observaciones. "
        "ILIA está listo para demostración y para dar continuidad formativa después de las charlas."
    ),
    146: (
        "Glosario breve: EVALs = evaluación automática de prompts; prompt = pedido a la IA; "
        "cohorte = grupo de docentes inscritos juntos; stub = modo de prueba (no certifica); "
        "Estudiante en la app = docente que se capacita."
    ),
    147: "Diccionario de datos: ver las migraciones y el modelo de la sección 11.",
    148: "Manual de usuario: recorrer la demo web como docente (inscripción → lección → laboratorio → certificado).",
    149: "Manual técnico: README, PRD y TRD dentro del repositorio.",
    150: "Manual de instalación: README y el archivo docs/deploy.env.example.",
    151: "Código y demo: repositorio ILIA y https://ilia-nu.vercel.app.",
    152: "Diagramas y mockups adicionales: carpeta docs/ del repositorio.",
    153: "Presupuesto: el costo de la IA varía según el uso. En esta entrega no hay checkout de pagos.",
    154: "Actas: acta de acuerdo cliente–equipo; reunión Google Meet del 13/10/2026 a las 16:00.",
    155: "Registro de cambios del software: historial Git (commits y pull requests) del repositorio ILIA.",
    156: "Evidencia de pruebas y videos: PDF con los enlaces Moodle de la presentación del proyecto.",
    158: (
        "Esta sección es el control de versiones del software ILIA (repositorio Git), no del documento Word. "
        "Abajo se listan commits e hitos desde el inicio hasta el cierre del proyecto. "
        "Historial completo: alrededor de 280 commits en la rama main."
    ),
}


def clarify_tables(doc: Document) -> None:
    # Tabla riesgos
    if len(doc.tables) > 1:
        t = doc.tables[1]
        fixes = {
            1: ("Retraso por poca disponibilidad del equipo", "Media", "Alto", "Roles claros y alcance bien recortado"),
            2: ("Cambios de requisitos del cliente", "Media", "Medio", "Acta de acuerdos y control de cambios"),
            3: ("Confundir notas de prueba (stub) con evaluación real", "Media", "Alto", "Stub no certifica; el estado del proveedor se ve en health/ready"),
            4: ("Creer que el certificado es título oficial", "Media", "Alto", "Texto claro en el producto y en los documentos"),
        }
        for ri, vals in fixes.items():
            if ri < len(t.rows):
                for ci, val in enumerate(vals):
                    set_cell(t.rows[ri].cells[ci], val)

    # RF
    if len(doc.tables) > 2:
        t = doc.tables[2]
        rf = {
            1: ("RF-001", "Registro, login y sesión segura del docente", "Alta", "El usuario inicia sesión y ve su perfil/cursos"),
            2: ("RF-002", "Catálogo, inscripción a curso/cohorte y progreso", "Alta", "El docente se inscribe y retoma lecciones"),
            3: ("RF-003", "Laboratorio de prompts con evaluación EVALs", "Alta", "La entrega recibe puntuación y comentarios del motor"),
            4: ("RF-004", "Emisión y verificación de certificado PDF", "Alta", "Se emite PDF con código verificable; stub no certifica"),
            5: ("RF-005", "Roles instructor y administrador", "Alta", "Instructor revisa/edita; admin gestiona usuarios/cohortes"),
        }
        for ri, vals in rf.items():
            if ri < len(t.rows):
                for ci, val in enumerate(vals):
                    set_cell(t.rows[ri].cells[ci], val)

    # RNF
    if len(doc.tables) > 3:
        t = doc.tables[3]
        rnf = {
            1: ("RNF-001", "La evaluación de prompts no congela la pantalla", "Alta", "La entrega obtiene un identificador y un estado que se puede consultar"),
            2: ("RNF-002", "Contraseñas con hash; cookies httpOnly en web", "Alta", "En la web del proyecto no se guardan tokens en localStorage"),
            3: ("RNF-003", "Los permisos se vuelven a validar en el servidor", "Alta", "Si no hay permiso, la API responde 401 o 403"),
            4: ("RNF-004", "Funciona en Chrome y Edge (demo del proyecto)", "Media", "El recorrido se verificó en Chrome/Edge"),
            5: ("RNF-005", "Se puede elegir el proveedor de IA por entorno", "Alta", "health/ready muestra el proveedor; stub no certifica"),
        }
        for ri, vals in rnf.items():
            if ri < len(t.rows):
                for ci, val in enumerate(vals):
                    set_cell(t.rows[ri].cells[ci], val)

    # HU
    if len(doc.tables) > 4:
        t = doc.tables[4]
        hu = {
            1: ("HU-001", "Como docente, quiero inscribirme y estudiar una lección para preparar mi próxima clase", "Completo la lección y puedo copiar un pedido usable"),
            2: ("HU-002", "Como docente, quiero enviar un prompt al laboratorio y recibir una puntuación", "La entrega queda evaluada con comentarios"),
            3: ("HU-003", "Como docente, quiero un certificado verificable cuando cumpla los criterios", "Descargo el PDF y el código se verifica sin cuenta"),
            4: ("HU-004", "Como instructor, quiero revisar entregas y editar el curso", "Veo el listado/entregas y puedo publicar contenido"),
            5: ("HU-005", "Como administrador, quiero crear cohortes y gestionar roles", "Los cambios quedan aplicados y quedan registrados"),
        }
        for ri, vals in hu.items():
            if ri < len(t.rows):
                for ci, val in enumerate(vals):
                    set_cell(t.rows[ri].cells[ci], val)

    # Entidades §11
    if len(doc.tables) > 5:
        t = doc.tables[5]
        ents = {
            1: ("Usuario (app_user)", "id, nombre, correo, hash de contraseña, rol, avatar", "Se inscribe a cursos y cohortes"),
            2: ("Curso / lección", "slug, título, módulos, contenido, media", "Un curso tiene muchas lecciones y actividades"),
            3: ("Entrega de laboratorio", "prompt, resultado, puntuación, estado, uso de IA", "Pertenece a un usuario y a una actividad"),
            4: ("Certificado", "código, criterios, estado; PDF generado en el cliente", "Se verifica en público con el código"),
            5: ("Cohorte / foro", "código de cohorte, módulo, mensajes", "El alcance depende de la inscripción y del instructor"),
        }
        for ri, vals in ents.items():
            if ri < len(t.rows):
                for ci, val in enumerate(vals):
                    set_cell(t.rows[ri].cells[ci], val)

    # Datos generales estado
    if len(doc.tables) > 0:
        t = doc.tables[0]
        if len(t.rows) > 7:
            set_cell(t.rows[7].cells[0], "Estado del proyecto")
            set_cell(t.rows[7].cells[1], "Implementado (proyecto completo / demo web publicada)")

    # Despliegue
    if len(doc.tables) > 7:
        t = doc.tables[7]
        deploy = {
            1: ("Ambiente de desarrollo", "Docker Compose + Expo web; API FastAPI; PostgreSQL; almacenamiento de archivos"),
            2: ("Ambiente de pruebas", "CI en GitHub; demo https://ilia-nu.vercel.app; cuentas de prueba del equipo"),
            3: ("Ambiente de producción", "Demo en Vercel; el despliegue institucional espera host y TLS definitivos"),
            4: ("Requisitos de hardware", "PC de desarrollo con 8 GB de RAM o más; servidor según Docker Compose"),
            5: ("Requisitos de software", "Node.js, Python/uv, Docker, PostgreSQL 17"),
            6: ("Base de datos", "PostgreSQL 17 + migraciones Alembic"),
            7: ("Variables de entorno", "ILIA_LLM_*, ILIA_STORAGE_*, EXPO_PUBLIC_*, CORS y cookies"),
        }
        for ri, vals in deploy.items():
            if ri < len(t.rows):
                for ci, val in enumerate(vals):
                    set_cell(t.rows[ri].cells[ci], val)

    # Versiones: aclarar filas con jerga
    if len(doc.tables) > 8:
        t = doc.tables[8]
        # fila 6 suele hablar de piloto same-host
        for row in t.rows[1:]:
            desc = row.cells[-1].text if row.cells else ""
            low = desc.lower()
            new = desc
            new = new.replace("Piloto same-host", "Despliegue same-host (un solo dominio)")
            new = new.replace("piloto same-host", "despliegue same-host (un solo dominio)")
            new = new.replace("prototipo", "proyecto")
            new = new.replace("Prototipo", "Proyecto")
            if "stub no certifica" in low and "Reglas EVALs" in desc:
                new = "Reglas del laboratorio: el modo de prueba (stub) no certifica; los envíos no se duplican."
            if new != desc:
                set_cell(row.cells[-1], new)


def main() -> None:
    src = next((p for p in SOURCES if p.exists()), None)
    if src is None:
        raise SystemExit("No se encontró el informe fuente.")

    doc = Document(str(src))
    changed = 0
    for idx, text in CLEAR.items():
        if idx < len(doc.paragraphs):
            set_text(doc.paragraphs[idx], text)
            changed += 1

    clarify_tables(doc)

    # Barrido residual de “piloto/prototipo” en párrafos
    for para in doc.paragraphs:
        t = para.text
        if not t:
            continue
        nt = t
        nt = nt.replace("piloto válido", "proyecto válido")
        nt = nt.replace("piloto sin pagos", "entrega sin pagos")
        nt = nt.replace("Alcance piloto", "Alcance del proyecto")
        nt = nt.replace("recorrido piloto", "recorrido del sistema")
        if nt != t:
            set_text(para, nt)
            changed += 1

    for out in OUTS:
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            doc.save(str(out))
            print(f"OK {out}")
        except PermissionError:
            alt = out.with_name(out.stem + "_claro.docx")
            doc.save(str(alt))
            print(f"OK {alt}")

    print(f"Párrafos reescritos: {changed}")


if __name__ == "__main__":
    main()
