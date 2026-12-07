#!/bin/sh
# Smoke test from the client: what must answer and what must not.
P="http://${PROXY_ADDR}"
t() { printf '%-34s -> ' "$1"; curl -s -o /dev/null -m 6 -w '%{http_code}\n' "$P$2" || true; }
t "proxy vivo (/lb-health)" /lb-health
t "liveness (/health)" /health
t "readiness (/health/ready)" /health/ready
t "catalogo (/api/v1/catalog/courses)" /api/v1/catalog/courses
t "bucket privado (/archivos/ilia/)" /archivos/ilia/
t "ruta no publicada (/admin)" /admin
