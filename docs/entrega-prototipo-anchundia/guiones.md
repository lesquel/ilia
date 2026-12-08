# Guiones — orden para juntar los videos

Orden y empalmes: `orden-videos.md`  
Video 1: `GUION_VIDEO1_3_DIAPOSITIVAS.md` + `ILIA_3_Diapositivas.pptx`  
Auditoría commits: `aportes-por-commits.md`

**Flujo al juntar:** entra a la app → contenido del curso → estudia y certifica → evaluación real

| # | Quién | Eje |
|---|---|---|
| 1 | Carlos Chile | Portada (3 diapositivas) |
| 2 | Grupo | Evidencia ante el cliente |
| **3** | **Luis Figueroa** | Recorrido UI (home → catálogo → lab → panel) |
| **4** | **Miquel Muñiz** | Contenido (curso → video → pedido de aula) |
| **5** | **Carlos Chile** | Estudio (lección → práctica → PDF certificado) |
| **6** | **Bryan Menoscal** | Ops/EVALs (LLM → lab → recovery) |

Prototipo: https://ilia-nu.vercel.app

---

## Video 3 — Luis Figueroa (recorrido de la app)

**Commits:** rediseño home/catálogo/lab, instructor/admin, comparar intentos, recetario, perf API (~138).

### Pantalla

1. Home  
2. Catálogo → ficha  
3. Laboratorio  
4. Panel instructor o admin  

### Guion

> Continúo la demo de ILIA. Soy Luis Figueroa. Muestro el **recorrido de la aplicación**: home, catálogo, laboratorio y paneles.  
> Entro al home… abro el catálogo… el laboratorio… y el panel de instructor.  
> **Experiencia:** web y nativo en una sola base; sin skeletons y sin cuidar el viewport, el docente se pierde.  
> Luis deja la app lista; **sigue Miquel** con el contenido del curso.

---

## Video 4 — Miquel Muñiz (contenido del curso)

**Commits:** landing, mesa curricular, cursos docentes, videos/TTS, Empieza aquí, Vercel (~48).

### Pantalla

1. Landing o Empieza aquí  
2. Abrir curso docente  
3. Reproducir video de lección  
4. Mostrar pedido / estructura en la lección  

### Guion

> Sigo yo, Miquel Muñiz. Este es el **material que el docente consume**: cursos, videos y el pedido pensado para el aula.  
> Abro el curso… reproduzco un tramo del video… y muestro cómo se arma el pedido.  
> **Experiencia:** el video tiene que servir el lunes, no explicar IA en abstracto.  
> Con el curso abierto, **sigue Carlos** con estudio y certificado.

---

## Video 5 — Carlos Chile (estudio y certificado)

**Commits:** PDF certificados, prompts copiables, quiz/Lía, foro, avatares, revisión instructor (~29).

### Pantalla

1. Lección → copiar pedido  
2. Práctica / progreso  
3. Emitir certificado → PDF  

### Guion

> Soy Carlos Chile. Acá el docente **estudia, practica y certifica**: pedidos copiables, práctica y el PDF con código.  
> Abro la lección… copio el pedido… emito el certificado y muestro el PDF.  
> **Experiencia:** el certificado acredita criterios cumplidos; no es título ministerial.  
> Ese certificado se sostiene con la evaluación; **eso lo muestra Bryan**.

---

## Video 6 — Bryan Menoscal (evaluación y operación)

**Commits:** same-host, LLM multi-proveedor, fallback EVAL, recovery, no certificar con stub, PRD/TRD (~31).

### Pantalla

1. Health / evidencia de LLM  
2. Entrega al laboratorio (evaluación)  
3. Recuperación de contraseña  

### Guion

> Soy Bryan Menoscal. Muestro **cómo se evalúa de verdad** y la operación del piloto: LLM, laboratorio EVALs y recovery.  
> Health… una entrega al lab… recovery.  
> **Experiencia:** el stub no puede certificar; same-host evitó pelear CORS a mitad del piloto.  
> Con esto **cierra** la evidencia técnica del prototipo ILIA.

---

## Frases de empalme (obligatorias para juntar)

- Inicio 3–6: “Continúo / Sigo la presentación de ILIA…”  
- Cierre 3 → 4 → 5 → 6: pasar el testigo al siguiente (texto de arriba).  
- Misma resolución 1080p y misma URL.
