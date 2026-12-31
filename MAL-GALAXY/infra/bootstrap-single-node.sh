#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GALAXY_DIR="$ROOT/MAL-GALAXY"
ENV_FILE="$GALAXY_DIR/.env"

if [[ ! -f "$GALAXY_DIR/docker-compose.yml" || ! -f "$GALAXY_DIR/.env.example" ]]; then
  echo "Run this from a MAL GALAXY checkout; required compose/env files are missing." >&2
  exit 1
fi
if [[ -e "$ENV_FILE" ]]; then
  echo "Refusing to overwrite existing $ENV_FILE. Back it up and edit it deliberately." >&2
  exit 1
fi
for bin in docker openssl; do
  command -v "$bin" >/dev/null || { echo "Missing prerequisite: $bin" >&2; exit 1; }
done
docker compose version >/dev/null

DB_PASS="$(openssl rand -hex 32)"
ADMIN_TOKEN="$(openssl rand -hex 48)"
WORKER_TOKEN="$(openssl rand -hex 48)"
cat > "$ENV_FILE" <<EOF
POSTGRES_DB=mal_galaxy
POSTGRES_USER=mal_galaxy
POSTGRES_PASSWORD=$DB_PASS
DATABASE_URL=postgresql+psycopg://mal_galaxy:$DB_PASS@db:5432/mal_galaxy
MAL_GALAXY_ADMIN_TOKEN=$ADMIN_TOKEN
MAL_GALAXY_WORKER_TOKEN=$WORKER_TOKEN
PORT=8000
EOF
chmod 600 "$ENV_FILE"

cd "$GALAXY_DIR"
docker compose up --build -d
printf '\nMAL GALAXY control plane started privately.\n'
printf 'Health: http://127.0.0.1:8000/health\n'
printf 'Dashboard: http://127.0.0.1:8000\n'
printf 'Admin token (store securely; shown once): %s\n' "$ADMIN_TOKEN"
printf '\nNo public ingress was enabled. Do not expose port 8000; production identity, tenant isolation, isolated builders and runtime scheduling remain required.\n'
