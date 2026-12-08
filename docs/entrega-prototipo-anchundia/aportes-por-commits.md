# Aportes reales de los 4 (auditoría de commits)

Fuente: `git log --author=… --no-merges` en el repo ILIA.  
No incluye a Víctor Zambrano (fuera del grupo de entrega).

| Integrante | Autor en git | Commits (aprox.) | Correo visto |
|---|---|---|---|
| Carlos Chile | `Carlos Chile` | 29 | carloschilesilva@gmail.com |
| Luis Figueroa | `lesquel` | 138 | Luis.Figueroa@trillionquest.com |
| Bryan Menoscal | `StevSant` | 31 | Bryanmenoscal2005@gmail.com |
| Miquel Muñiz | `DweskZ` | 48 | e2300372667@live.uleam.edu.ec |

---

## Carlos Chile — Video 3

**Eje:** experiencia de estudio del docente (lección → práctica → certificado) y comunidad.

**Hecho (commits):**
- Certificado imprimible PDF + logros / achievements  
- Prompts copiables y refinamiento de práctica en lecciones  
- Quiz, reacciones de Lía/mascota, videos reanudables, subtítulos/captions, progreso guiado  
- Foro por módulo y cohorte + comunidad y perfiles de miembros  
- Avatares de perfil (UI + validación en storage)  
- Flujo instructor: edición de curso y revisión  
- Auth: deep links tras login; web: rutas dinámicas e hidratación  
- RustFS local; alcance del piloto y entrega del certificado (docs)  
- Curso introductorio para docentes + tooling de media (base)  
- Validación de registro, contraste/a11y, esquemas de progreso, ESLint móvil  

**Demo en pantalla:** lección con pedido copiable → progreso/quiz → emitir y ver PDF del certificado → (opcional) foro/perfil.

---

## Luis Figueroa — Video 4

**Eje:** rediseño del cliente, recorridos estudiante/instructor/admin y rendimiento de API.

**Hecho (commits):**
- Proposal A: nav, home dashboard, catálogo con progreso, lección con Lía, resultado de lab más claro  
- Dashboard instructor (revisión en 3 columnas) y KPIs admin  
- Comparar dos intentos de lab; «Mi recetario»; tarjeta de compartir certificado con QR  
- Portadas/cápsulas de catálogo, posters de video, trails y skeletons  
- Perf API: sesión pooled, menos round-trips en enrollment/detalle/lab history  
- Términos y privacidad; editar nombre en cuenta  
- Pulido admin (tabs, revoke, overview), insights de instructor, certificados/verify framing  
- Stack local, cupos, índices, muchos fixes de UX móvil  

**Demo en pantalla:** home → catálogo/ficha → laboratorio (comparar intentos si aplica) → panel instructor o admin.

---

## Bryan Menoscal — Video 5

**Eje:** operación del piloto, motor de evaluación LLM y reglas honestas de certificación.

**Hecho (commits):**
- Piloto same-host (edge), MinIO/storage y LLM multi-proveedor  
- Fallback de evaluación cuando el proveedor cae  
- Idempotencia al enviar al laboratorio; suite EVAL de referencia en CI  
- Recuperación de contraseña (API asistida + pantallas móviles)  
- Certificado **no** se emite con notas stub/simuladas; stub no se vende como LLM real  
- Cohortes creadas en admin; compose nuevo publica los 3 cursos canónicos  
- Paridad mockup estudiante; typecheck móvil  
- PRD/TRD v0.2, plan de charla, fichas NotebookLM/Evaluación  
- Folio de prompting con destreza/cifra de mesa; bundle web alineado al compose  

**Demo en pantalla:** mismos origin / health ready (campo `llm`) → entrega al laboratorio → recovery de contraseña → explicar stub vs proveedor real.

---

## Miquel Muñiz — Video 6

**Eje:** producto pedagógico, contenido del curso, video/narración y publicación.

**Hecho (commits):**
- Landing e identidad visual del instituto; ficha de curso; lector de lección en bloques  
- Pedagogía: pedido como chat del docente; explica y luego arma estructura; prompting “en cristiano”  
- Mesa curricular Ecuador; ruta/currículo docente; seed que sincroniza lecciones  
- Cursos «IA para docentes», «Preparar tu clase con Gemini y tu libro»  
- Pipeline de video, voz clonada Qwen3-TTS, subtítulos, títulos alineados a videos  
- Catálogo «Empieza aquí»; renovar sesión; login con autocompletado Chrome  
- Docs de arquitectura V1; deploy a Vercel tras CI; script SQL sync producción  
- Skills/AGENTS, volver al curso desde el taller  

**Demo en pantalla:** landing/catálogo → abrir curso docente → reproducir video de lección → mostrar pedido/estructura de aula.
