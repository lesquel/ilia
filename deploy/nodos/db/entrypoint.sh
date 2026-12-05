#!/bin/sh
# Renders pg_hba.conf from the allowed API addresses, then starts PostgreSQL
# with that file. Anything not listed there is rejected before authentication.
set -eu
sed -e "s|__API_A__|${DB_ALLOW_API_A}|g" -e "s|__API_B__|${DB_ALLOW_API_B}|g" \
  /etc/ilia/pg_hba.conf.template > /tmp/pg_hba.conf
chmod 644 /tmp/pg_hba.conf
exec docker-entrypoint.sh postgres -c hba_file=/tmp/pg_hba.conf -c listen_addresses='*'
