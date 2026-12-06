#!/usr/bin/env bash
# Simulates the five machines on ONE computer (plan B and lab evidence).
# Each node is its own compose project with its own .env and no shared Docker
# network: they reach each other through the host (host.docker.internal) and a
# distinct published port, exactly as they would through a Tailscale address.
#   ./simulacion-local.sh generar | arriba | migrar | abajo | estado
set -eu
cd "$(dirname "$0")"
H=host.docker.internal
P=${NODE_PREFIX:-lab}
SECRETS=.simulacion-secretos   # outside Git (.env* and this file are ignored)

generar() {
  if [ ! -f "$SECRETS" ]; then
    { echo "DBPASS=$(openssl rand -hex 12)"; echo "JWT=$(openssl rand -hex 32)"; echo "S3KEY=$(openssl rand -hex 12)"; } > "$SECRETS"
  fi
  . "./$SECRETS"
  ALLOW=${DB_ALLOW:-172.16.0.0/12}   # Docker bridge range PostgreSQL sees in the simulation (one host)
  cat > db/.env <<E
NODE_PREFIX=$P
DB_BIND=127.0.0.1
DB_PORT=5433
POSTGRES_PASSWORD=$DBPASS
DB_ALLOW_API_A=$ALLOW
DB_ALLOW_API_B=$ALLOW
E
  cat > archivos/.env <<E
NODE_PREFIX=$P
ARCHIVOS_BIND=127.0.0.1
ARCHIVOS_PORT=9100
ILIA_STORAGE_ACCESS_KEY=ilia$S3KEY
ILIA_STORAGE_SECRET_KEY=$S3KEY
E
  for n in a b; do
    port=$([ $n = a ] && echo 8001 || echo 8002)
    cat > api/.env.$n <<E
NODE_PREFIX=$P
INSTANCE=$n
API_BIND=127.0.0.1
API_PORT=$port
ILIA_DATABASE_URL=postgresql+asyncpg://ilia:$DBPASS@$H:5433/ilia
ARCHIVOS_ADDR=$H:9100
ILIA_JWT_SECRET=$JWT
ILIA_STORAGE_ACCESS_KEY=ilia$S3KEY
ILIA_STORAGE_SECRET_KEY=$S3KEY
ILIA_CORS_ORIGINS='["http://localhost:8090","http://localhost:8080"]'
E
  done
  cat > proxy/.env <<E
NODE_PREFIX=$P
PROXY_BIND=127.0.0.1
PROXY_PORT=8080
API_A_ADDR=$H:8001
API_B_ADDR=$H:8002
ARCHIVOS_ADDR=$H:9100
E
  cat > cliente/.env <<E
NODE_PREFIX=$P
CLIENTE_BIND=127.0.0.1
CLIENTE_PORT=8090
CLIENTE_WEB_URL=http://localhost:8090
PROXY_ADDR=$H:8080
E
  echo "env files generated (values not shown)"
}
arriba() {
  [ -f db/.env ] || generar
  (cd db && docker compose up -d --wait)
  (cd archivos && docker compose up -d --wait rustfs && docker compose run --rm bucket 2>&1 | tail -1)
  (cd api && docker compose --env-file .env.a up -d --build --no-start >/dev/null)
  migrar
  for n in a b; do (cd api && docker compose --env-file .env.$n up -d --build --wait); done
  (cd proxy && docker compose up -d --wait)
  (cd cliente && docker compose up -d --build --wait cliente)
}
migrar() { (cd api && docker compose --env-file .env.a run --rm --no-deps api alembic upgrade head 2>&1 | tail -2); }
abajo() {
  (cd cliente && docker compose --profile pruebas down -v 2>/dev/null) || true
  (cd proxy && docker compose down -v 2>/dev/null) || true
  for n in a b; do (cd api && docker compose --env-file .env.$n down -v 2>/dev/null) || true; done
  (cd archivos && docker compose down -v 2>/dev/null) || true
  (cd db && docker compose down -v 2>/dev/null) || true
  echo "simulation removed"
}
estado() { docker ps --filter "name=$P-" --format 'table {{.Names}}\t{{.Ports}}\t{{.Status}}'; }
"$@"
