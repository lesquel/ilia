#!/usr/bin/env bash
# Copies production content (Supabase Postgres + Supabase Storage) into the
# local db and archivos nodes, so the demo runs with real courses and videos.
# Production is only READ: nothing is written back to Supabase.
#
# Run it on the machine of the db + archivos nodes, after both are up
# (guide steps 1 and 2) and BEFORE the API nodes start.
#
#   cp .env.example .env      # Supabase credentials, never committed
#   ./importar.sh descargar   # dump + videos into ./datos (needs internet)
#   ./importar.sh cargar      # restore into the db node, upload to archivos
#   ./importar.sh todo        # both
#   ./importar.sh verificar   # row counts and object count
#   ./importar.sh empaquetar  # zip ./datos to hand it over (then: unzip here + cargar)
set -euo pipefail
cd "$(dirname "$0")"
# Git Bash on Windows: Docker needs a Windows path (C:/...) and no MSYS path rewriting.
HOST_PWD=$PWD
if pwd -W >/dev/null 2>&1; then HOST_PWD=$(pwd -W); export MSYS_NO_PATHCONV=1; fi

DATOS=./datos               # ignored by Git: holds personal data
DUMP=$DATOS/ilia.dump
MEDIA=$DATOS/media
AWS_IMG=public.ecr.aws/aws-cli/aws-cli:latest
PG_IMG=postgres:17-alpine

leer_env() {  # leer_env <file> <VAR>: value without sourcing the whole file
  [ -f "$1" ] || { echo "Missing $1 (copy it from .env.example)." >&2; exit 1; }
  sed -n "s/^$2=//p" "$1" | tail -1 | sed -e "s/^['\"]//" -e "s/['\"]\$//"
}

config_supabase() {
  SUPABASE_DB_URL=$(leer_env .env SUPABASE_DB_URL)
  SUPABASE_S3_ENDPOINT=$(leer_env .env SUPABASE_S3_ENDPOINT)
  SUPABASE_S3_REGION=$(leer_env .env SUPABASE_S3_REGION)
  SUPABASE_S3_ACCESS_KEY=$(leer_env .env SUPABASE_S3_ACCESS_KEY)
  SUPABASE_S3_SECRET_KEY=$(leer_env .env SUPABASE_S3_SECRET_KEY)
  SUPABASE_BUCKET=$(leer_env .env SUPABASE_BUCKET)
  SUPABASE_SCHEMAS=$(leer_env .env SUPABASE_SCHEMAS)
  SUPABASE_SCHEMAS=${SUPABASE_SCHEMAS:-public assessment audit billing catalog community identity learning}
}

cargar_nodos() {  # local node settings: only needed to load, not to download
  PREFIX=$(leer_env ../db/.env NODE_PREFIX); PREFIX=${PREFIX:-ilia}
  PG_USER=$(leer_env ../db/.env POSTGRES_USER); PG_USER=${PG_USER:-ilia}
  PG_DB=$(leer_env ../db/.env POSTGRES_DB); PG_DB=${PG_DB:-ilia}
  S3_KEY=$(leer_env ../archivos/.env ILIA_STORAGE_ACCESS_KEY)
  S3_SECRET=$(leer_env ../archivos/.env ILIA_STORAGE_SECRET_KEY)
  BUCKET=$(leer_env ../archivos/.env ILIA_STORAGE_BUCKET); BUCKET=${BUCKET:-ilia}
  DB_CT=$PREFIX-db
  S3_CT=$PREFIX-archivos
}

aws_en() {  # aws_en <network> <endpoint> <key> <secret> <region> <aws args...>
  local net=$1 ep=$2 key=$3 secret=$4 region=$5; shift 5
  docker run --rm --network "$net" -v "$HOST_PWD/${MEDIA#./}:/media" \
    -e AWS_ACCESS_KEY_ID="$key" -e AWS_SECRET_ACCESS_KEY="$secret" \
    -e AWS_DEFAULT_REGION="$region" -e AWS_EC2_METADATA_DISABLED=true \
    --entrypoint sh "$AWS_IMG" -c \
    'aws configure set default.s3.addressing_style path && aws "$@"' aws "$@" --endpoint-url "$ep"
}

descargar() {
  config_supabase
  mkdir -p "$MEDIA"; chmod 700 "$DATOS"
  echo "1/2 Dumping the app schemas from Supabase ($SUPABASE_SCHEMAS)..."
  local args=() sch
  for sch in $SUPABASE_SCHEMAS; do args+=(--schema="$sch"); done
  docker run --rm "$PG_IMG" pg_dump "$SUPABASE_DB_URL" \
    "${args[@]}" --format=custom --no-owner --no-privileges > "$DUMP.tmp"
  mv "$DUMP.tmp" "$DUMP"
  echo "    dump: $(du -h "$DUMP" | cut -f1)"
  echo "2/2 Downloading the bucket '$SUPABASE_BUCKET' (may take a while)..."
  aws_en bridge "$SUPABASE_S3_ENDPOINT" "$SUPABASE_S3_ACCESS_KEY" "$SUPABASE_S3_SECRET_KEY" \
    "$SUPABASE_S3_REGION" s3 sync "s3://$SUPABASE_BUCKET" /media --only-show-errors
  echo "    media: $(du -sh "$MEDIA" | cut -f1), $(find "$MEDIA" -type f | wc -l | tr -d ' ') files"
}

cargar() {
  cargar_nodos
  [ -s "$DUMP" ] || { echo "No dump in $DUMP: run ./importar.sh descargar first." >&2; exit 1; }
  docker inspect "$DB_CT" >/dev/null 2>&1 || { echo "Container $DB_CT is not running (guide step 1)." >&2; exit 1; }
  docker inspect "$S3_CT" >/dev/null 2>&1 || { echo "Container $S3_CT is not running (guide step 2)." >&2; exit 1; }

  echo "1/2 Restoring into $DB_CT (the local database '$PG_DB' is replaced)..."
  docker exec "$DB_CT" dropdb -U "$PG_USER" --if-exists --force "$PG_DB"
  docker exec "$DB_CT" createdb -U "$PG_USER" "$PG_DB"
  # The dump recreates the public schema itself. Supabase keeps extensions in
  # their own schema, and column defaults may reference them.
  docker exec "$DB_CT" psql -U "$PG_USER" -d "$PG_DB" -qc "DROP SCHEMA public CASCADE;
    CREATE SCHEMA extensions; CREATE EXTENSION pgcrypto SCHEMA extensions;
    CREATE EXTENSION \"uuid-ossp\" SCHEMA extensions;"
  # Supabase policies may name these roles; creating them avoids noise.
  for r in anon authenticated service_role; do
    docker exec "$DB_CT" psql -U "$PG_USER" -d "$PG_DB" -qc \
      "DO \$\$BEGIN CREATE ROLE $r NOLOGIN; EXCEPTION WHEN duplicate_object THEN NULL; END\$\$;" >/dev/null
  done
  if ! docker exec -i "$DB_CT" pg_restore -U "$PG_USER" -d "$PG_DB" \
      --no-owner --no-privileges < "$DUMP" 2> "$DATOS/restore.log"; then
    echo "    pg_restore reported $(grep -c 'error:' "$DATOS/restore.log" || true) errors (see $DATOS/restore.log)."
    echo "    Supabase-only objects (auth.* policies, extensions) are expected to fail; tables and data load anyway."
  fi

  echo "2/2 Uploading media to $S3_CT, bucket '$BUCKET'..."
  local net
  net=$(docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' "$S3_CT" | awk '{print $1}')
  aws_en "$net" http://rustfs:9000 "$S3_KEY" "$S3_SECRET" us-east-1 \
    s3 sync /media "s3://$BUCKET" --only-show-errors
  verificar
}

verificar() {
  cargar_nodos
  echo "Tables with rows in '$PG_DB':"
  docker exec "$DB_CT" psql -U "$PG_USER" -d "$PG_DB" -Atc \
    "SELECT relname || ': ' || n_live_tup FROM pg_stat_user_tables WHERE n_live_tup > 0 ORDER BY relname;" \
    | sed 's/^/    /'
  docker exec "$DB_CT" psql -U "$PG_USER" -d "$PG_DB" -Atc \
    "SELECT 'alembic version: ' || version_num FROM alembic_version;" 2>/dev/null | sed 's/^/    /' || true
  local net
  net=$(docker inspect -f '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}' "$S3_CT" | awk '{print $1}')
  echo "Objects in bucket '$BUCKET': $(aws_en "$net" http://rustfs:9000 "$S3_KEY" "$S3_SECRET" us-east-1 \
    s3 ls "s3://$BUCKET" --recursive | wc -l | tr -d ' ')"
}

todo() { descargar; cargar; }

empaquetar() {  # zip ./datos to hand it to the db/archivos owner (password-protected)
  [ -s "$DUMP" ] || { echo "Nothing to pack: run ./importar.sh descargar first." >&2; exit 1; }
  (cd "$DATOS/.." && zip -r -e -q ilia-contenido.zip datos)
  echo "Created $(pwd)/ilia-contenido.zip ($(du -h ilia-contenido.zip | cut -f1)). Send the password separately."
}

case "${1:-}" in
  descargar|cargar|verificar|todo|empaquetar) "$1" ;;
  *) echo "Usage: $0 descargar | empaquetar | cargar | todo | verificar" >&2; exit 1 ;;
esac
