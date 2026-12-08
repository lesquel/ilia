# ILIA — suite E2E (Playwright)

Pruebas de extremo a extremo contra la **web** (mismo origin que la API).
Cubren invitado, estudiante, instructor y administrador.

## Requisitos

1. Stack arriba en **mismo origin** (cookies `SameSite=lax`):

   ```sh
   docker compose up -d --build
   ```

   Por defecto: `http://localhost:8080`.

2. Credenciales de admin en `e2e/.env` (`E2E_ADMIN_*`).

   El `global-setup` crea el primer admin solo si aún no existe (`create-admin`
   vía CLI). Necesita `ILIA_DATABASE_URL` en el entorno o en `.env` /
   `apps/api/.env`.

3. (Opcional, para inscripción y detalle de curso) catálogo sembrado:

   ```sh
   docker compose run --rm api python -m scripts.seed_catalog
   ```

## Puesta en marcha

```sh
cd e2e
cp env.example .env   # completar E2E_ADMIN_PASSWORD
npm install
npm run install:browsers
npm test
```

## Qué cubre

| Spec | Rol | Contenido |
|---|---|---|
| `public.spec.ts` | invitado | Portada, catálogo, planes, verify, legal, RequireAuth |
| `auth.spec.ts` | invitado | Login inválido, registro, logout, forgot-password |
| `role-boundaries.spec.ts` | los 3 | Nav y pantallas vedadas por rol |
| `student.spec.ts` | estudiante | Nav, mis cursos, certificados, comunidad, 403 instructor/admin |
| `catalog.spec.ts` | estudiante | Listado y detalle (skip si no hay catálogo) |
| `enrollment.spec.ts` | estudiante | Inscribirme (skip si no hay catálogo) |
| `account.spec.ts` | estudiante | Perfil y cerrar sesión |
| `instructor.spec.ts` | instructor | Aula, crear borrador, bandeja, 403 admin |
| `admin.spec.ts` | admin | Resumen, promover rol, cohortes, LLM, auditoría |

## Variables

Ver `env.example`. Lo crítico:

- `E2E_BASE_URL` / `E2E_API_URL` — mismo host (edge).
- `E2E_ADMIN_*` — coinciden con `ILIA_BOOTSTRAP_ADMIN_*` si creas el admin a mano.

## Notas

- No sirve `make web` en `:8081` con API en `:8000`: la cookie de sesión no
  viaja cross-origin con `SameSite=lax`.
- Artefactos locales: `.auth/`, `test-results/`, `playwright-report/` (ignorados).
