# Nodos de ILIA como cinco máquinas independientes

Cada carpeta es un nodo que se despliega solo, en su propio equipo, con su propio
`docker compose`. **No comparten red de Docker.** Se hablan únicamente por
`dirección:puerto`, configuradas en el `.env` de cada nodo.

| Nodo | Carpeta | Qué corre | Puerto | Quién lo debe alcanzar |
|---|---|---|---|---|
| 1 Cliente | `cliente/` | la web real de ILIA (export de Expo servido por NGINX) que reenvía `/api`, `/health` y `/archivos` al proxy; `pruebas` (curl) como perfil opcional | 80 | el público / el navegador |
| 2 Proxy / balanceador | `proxy/` | NGINX con `upstream` de dos réplicas | 8080 | el nodo cliente |
| 3 API (réplica A y B) | `api/` | `apps/api`, una réplica por equipo | 8000 | solo el proxy |
| 4 Base de datos | `db/` | PostgreSQL 17 con `pg_hba` restringido | 5432 | solo las dos API |
| 5 Archivos | `archivos/` | RustFS (S3) | 9000 | las dos API y el proxy |

El nodo de API se despliega **dos veces** (réplicas A y B) en equipos distintos,
así que en total son cinco roles y seis procesos de servidor.

## Aislamiento de la red interna sin una red de Docker compartida

En una sola máquina, `internal: true` aísla los servicios. Con equipos separados
el aislamiento se logra en tres capas y cada nodo aplica la suya:

1. **Dirección de enlace** (`*_BIND`): el puerto se publica solo en la interfaz
   privada (la IP de Tailscale, `100.x.y.z`) y nunca en `0.0.0.0`.
2. **Lista de permitidos en la aplicación**: PostgreSQL acepta conexiones solo
   desde las IP de las dos API (`pg_hba.conf` generado desde `DB_ALLOW_API_A` y
   `DB_ALLOW_API_B`); NGINX solo publica las rutas declaradas.
3. **ACL de Tailscale / firewall del equipo**: la base solo acepta 5432 desde
   las dos API (ver `GUIA_PRESENTACION_TAILSCALE.md` fuera del repositorio).

**Límite de la capa 2.** Al publicar un puerto, Docker traduce direcciones, de modo que
PostgreSQL puede ver la puerta de enlace del puente (por ejemplo `172.24.0.1`) y no la IP de
Tailscale de la API. Si `alembic` falla con `no pg_hba.conf entry for host "X"`, use esa `X`
en `DB_ALLOW_API_A` y `DB_ALLOW_API_B`. En ese caso `pg_hba` ya no distingue a la API de otro
cliente de la tailnet y el filtro por origen real lo aplica la ACL de Tailscale o el firewall.

## Simulación en una sola máquina

`NODE_PREFIX=lab ./simulacion-local.sh arriba` levanta los cinco nodos como proyectos de Compose
separados que se hablan por `host.docker.internal` y puertos distintos. Es una simulación de cinco
equipos, no una prueba de red real. `abajo` la elimina.

## El nodo cliente es la web de ILIA

`cliente/` construye `apps/mobile` (`expo export --platform web`, con `EXPO_PUBLIC_API_URL` vacío:
mismo origen) en una imagen multi-etapa y lo sirve con NGINX. Las páginas y `/api` comparten origen,
así que la cookie de sesión (host-only) funciona. `CLIENTE_WEB_URL` se incrusta al construir:
si cambia la IP, hay que reconstruir (`docker compose up -d --build`). Abra `http://<cliente>` en el navegador.

La tabla de estados con curl sigue disponible: `docker compose run --rm pruebas`.

`ILIA_CORS_ORIGINS` de las API debe incluir el origen del cliente (por ejemplo
`'["http://100.x.y.c"]'`).

**Videos.** La API firma URLs de S3 con el host de `ILIA_STORAGE_ENDPOINT` (`http://${ARCHIVOS_ADDR}`)
y el navegador las descarga **directamente** del nodo de archivos, sin pasar por el cliente. Por eso
el equipo con el navegador debe poder alcanzar `ARCHIVOS_ADDR` (en la demo, estar en la tailnet y que
la ACL permita 9000 hacia el nodo de archivos). En la simulación local, `host.docker.internal` no se
resuelve desde el navegador del anfitrión: la web, el catálogo y el registro funcionan, pero el video
no carga (la URL firmada responde 206 si el host se resuelve, ver pruebas en el PR).

## Módulo de entregas (servicio 6, opcional)

El módulo de código (`apps/entregas-codigo-victor`, Laravel) corre como sexto servicio en el equipo
de quien abre la web, en el puerto 8010 (`http://localhost:8010`, o `http://<IP-tailnet>:8010` para abrir la web desde
cualquier equipo de la tailnet: el botón acepta http en 100.64.0.0/10, el resto exige https). Todo está apagado si las variables van vacías.

1. API (ambas réplicas): `ILIA_CODE_MODULE_SHARED_SECRET` (32+ bytes, distinto de `ILIA_JWT_SECRET`) y
   `ILIA_CORS_ORIGINS` con `"http://localhost"`; `docker compose up -d`.
2. Cliente: `EXPO_PUBLIC_CODE_MODULE_URL=http://localhost:8010` y `EXPO_PUBLIC_CODE_MODULE_AUTH_MODE=ilia`
   en `cliente/.env`; `docker compose up -d --build`. Se incrustan al construir.
3. Módulo: `.env` con `ILIA_API_URL=http://localhost:8080/api/v1` (el proxy), `ILIA_MODULE_SHARED_SECRET`
   (la misma clave), `ILIA_PRACTICE_ENABLED=true`, `ILIA_WEB_ORIGIN=http://100.103.219.81,http://localhost` (lista; la primera se usa en redirecciones),
   `SESSION_SECURE_COOKIE=false`; `composer install`, `php artisan migrate` y
   `php artisan serve --host 0.0.0.0 --port 8010` (escucha también en la LAN/tailnet).
4. Abra la web en `http://100.103.219.81` (tailnet) o `http://localhost`; con la IP tailnet, el cliente
   se construye con `EXPO_PUBLIC_CODE_MODULE_URL=http://100.103.219.81:8010`.

## Orden de arranque

`db` -> `archivos` -> migración (desde una API) -> `api` A y B -> `proxy` -> `cliente`.

Cada nodo: `cp .env.example .env`, editar y `docker compose up -d --build`.
Los `.env` están ignorados por Git; las contraseñas nunca se versionan.

## Contenido real de producción (opcional)

Para mostrar los cursos y videos reales en vez de una base vacía, `importar/importar.sh`
**copia** el contenido de producción (Postgres y Storage de Supabase) a los nodos `db` y
`archivos`. Producción solo se lee. Las API siguen apuntando a los nodos locales.

```bash
cd importar && cp .env.example .env   # credenciales de Supabase (ignorado por Git)
./importar.sh descargar               # con internet: respaldo + videos en ./datos
./importar.sh cargar                  # con db y archivos arriba, antes de las API
```

Alternativa sin pasar credenciales: quien tiene acceso a Supabase ejecuta `descargar` y
`empaquetar` (zip con contraseña), envía el zip, y el dueño de `db`/`archivos` lo descomprime
en `importar/` y ejecuta solo `cargar`.

`importar/datos/` contiene datos personales (correos, hashes) y está ignorado por Git:
bórrelo después de usarlo. Con el contenido importado no hace falta `seed_catalog`.
