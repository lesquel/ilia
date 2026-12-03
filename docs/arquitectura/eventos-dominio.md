# Eventos de dominio

ILIA tiene un mecanismo de eventos **en proceso** para que una funcionalidad
reaccione a un hecho ocurrido en otra sin que el productor la conozca. El primer
caso de uso es la publicación y el retiro de cursos, que ahora quedan
registrados en el audit log.

- Bus: `apps/api/app/core/events.py` (`DomainEvent`, `EventBus`).
- Eventos: `apps/api/app/features/instructor/domain/events.py`.
- Productores: `PublishCourse` y `UnpublishCourse`
  (`app/features/instructor/application/use_cases.py`).
- Consumidor: `RecordCourseStatusAudit`
  (`app/features/admin/application/use_cases.py`), suscrito en `create_app`
  (`app/main.py`).

## Garantías y límites

| Propiedad | Comportamiento |
|-----------|----------------|
| Alcance | En proceso. No cruza procesos ni servicios. |
| Entrega | Síncrona: `publish` regresa cuando todos los consumidores terminaron. |
| Momento | Se emite **después** de que el cambio de estado se escribió. Si la escritura falla, la validación de listo-para-publicar falla o el curso es ajeno, no se emite nada. |
| Semántica | A lo sumo una vez (*at-most-once*). Sin reintentos. |
| Durabilidad | **No durable.** No hay *outbox*: si el proceso cae entre el cambio de estado y los consumidores, el evento se pierde. |
| Aislamiento | Un consumidor que falla se registra (`event_handler_failed`) y no detiene a los demás ni hace fallar la petición del productor. |
| Orden | Los consumidores corren en el orden de suscripción. |

Consecuencia práctica: la auditoría de publicación es de mejor esfuerzo. Si el
consumidor falla, el curso queda publicado y el fallo solo se ve en los logs.

## Sobre común

Todo evento incluye:

| Campo | Tipo | Significado |
|-------|------|-------------|
| `name` | string (atributo de clase) | Nombre del evento, p. ej. `course.published`. |
| `event_id` | UUID v4 | Identificador único de esta emisión. |
| `occurred_at` | datetime ISO 8601 (UTC) | Momento del hecho, tomado del reloj inyectado (no de `datetime.now`). |
| `request_id` | string o `null` | Correlación de la petición HTTP (`X-Request-Id`); `null` fuera de una petición. |

## `course.published` (versión 1)

- **Productor:** `PublishCourse`.
- **Disparador:** `POST /api/v1/instructor/courses/{course_id}/publish`.
- **Rol requerido:** `instructor` (el dueño del curso) o `admin` (puede publicar cualquier curso).
- **Se emite cuando:** el curso cumple `check_publish_readiness` y `set_status` terminó con éxito.

## `course.unpublished` (versión 1)

- **Productor:** `UnpublishCourse`.
- **Disparador:** `POST /api/v1/instructor/courses/{course_id}/unpublish`.
- **Rol requerido:** igual que el anterior.
- **Se emite cuando:** el curso estaba `published` y pasó a `archived`.

### Payload (ambos eventos)

| Campo | Tipo | Significado |
|-------|------|-------------|
| `course_id` | UUID | Curso afectado. |
| `slug` | string | Dirección legible del curso. |
| `title` | string | Título del curso. |
| `instructor_id` | UUID | Autor/dueño del curso. |
| `instructor_name` | string | Nombre del autor. |
| `actor_id` | UUID | Quién ejecutó la acción. Normalmente igual a `instructor_id`; distinto si un admin actúa sobre un curso ajeno. |
| `actor_name` | string | Nombre de quien ejecutó la acción. |
| `previous_status` | `draft` \| `published` \| `archived` | Estado antes del cambio. |
| `new_status` | `published` (publicar) \| `archived` (retirar) | Estado después del cambio. |
| `published_at` | datetime ISO 8601 o `null` | Fecha de primera publicación. Se conserva al republicar. |

`actor_id` y `actor_name` son un añadido al contrato mínimo: el audit log debe
nombrar a quien actuó, no al autor del curso.

### Ejemplo (representación en logs)

```json
{
  "event": "event_published",
  "event_name": "course.published",
  "event_id": "5f0c2a52-6b0e-4a48-9d0f-0c1f2f7a9a11",
  "request_id": "8e4f4d6e-3f55-4f0b-b3c1-9a0d4b7f1c22",
  "occurred_at": "2026-09-08T12:00:00+00:00",
  "payload": {
    "course_id": "0230466b-1dc9-4208-a6bc-aca4afc9ec3f",
    "slug": "prompting-docentes",
    "title": "Prompting para docentes",
    "instructor_id": "89b90417-4fd7-4264-8eeb-f41ffd4d75b5",
    "instructor_name": "Eduardo Calvache",
    "actor_id": "89b90417-4fd7-4264-8eeb-f41ffd4d75b5",
    "actor_name": "Eduardo Calvache",
    "previous_status": "draft",
    "new_status": "published",
    "published_at": "2026-09-08T12:00:00+00:00"
  }
}
```

## Consumidores

| Consumidor | Eventos | Efecto |
|------------|---------|--------|
| `RecordCourseStatusAudit` | `course.published`, `course.unpublished` | Agrega una entrada al audit log con acción `course_published` / `course_unpublished`, `target_type = "course"`, `target_id = course_id`, actor = `actor_id`/`actor_name` y `detail = {"from", "to", "event_id", "slug"}`. |

Funciona con el audit log SQL (`audit.audit_log`) y con el de memoria. Con base
de datos, la escritura usa la sesión compartida de la petición HTTP
(`Database.request_scope`), de modo que se confirma junto con el resto de la
petición; no abre una transacción aparte.

## Cómo observarlo

1. **Logs** (estructurados, con el `request_id` de la petición):
   - `event_published`: una vez por evento (`event_name`, `event_id`, `request_id`, `payload`).
   - `event_handled`: una vez por consumidor que terminó bien (`handler`).
   - `event_handler_failed`: consumidor que falló (`handler`, `error` = clase de la excepción, con traza).
2. **Audit log:** `GET /api/v1/admin/audit` (rol `admin`). Buscar entradas con
   `action` = `course_published` o `course_unpublished`; `detail.event_id`
   enlaza la entrada con la línea `event_published` del log.

## Cómo añadir un evento o un consumidor

1. Definir el evento como `@dataclass(frozen=True, kw_only=True)` que herede de
   `DomainEvent`, con `name: ClassVar[str]`.
2. Inyectar `EventBus` en el caso de uso y llamar `await events.publish(...)`
   solo tras el cambio de estado exitoso, usando el reloj inyectado.
3. Suscribir el consumidor en `create_app` (`events.subscribe(Tipo, handler)`).
   El consumidor es un `async def` y no debe asumir que se ejecutará siempre.
