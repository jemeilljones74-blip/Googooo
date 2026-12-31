#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$ROOT/.env"
SIGNER_FILE="$ROOT/.env.signer"

fail(){ printf 'PREFLIGHT FAILED: %s\n' "$1" >&2; exit 1; }
pass(){ printf 'OK: %s\n' "$1"; }

[[ -f "$ENV_FILE" ]] || fail "Missing MAL-GALAXY/.env. Copy .env.example and generate unique secrets."
[[ ! -L "$ENV_FILE" ]] || fail ".env must not be a symlink."
mode="$(stat -c '%a' "$ENV_FILE" 2>/dev/null || stat -f '%Lp' "$ENV_FILE")"
(( (8#$mode & 077) == 0 )) || fail ".env permissions are too broad; run chmod 600 MAL-GALAXY/.env."
pass "private environment file exists with restrictive permissions"

command -v docker >/dev/null || fail "Docker CLI is not installed."
docker info >/dev/null 2>&1 || fail "Docker daemon is unavailable to this account."
docker compose version >/dev/null 2>&1 || fail "Docker Compose v2 is required."
pass "Docker Engine and Compose are available"

# Parse the env file without sourcing it as shell code.
get_env(){
  local key="$1"
  awk -v key="$key" 'index($0, key "=")==1 {sub(/^[^=]*=/,""); print; exit}' "$ENV_FILE"
}
admin="$(get_env MAL_GALAXY_ADMIN_TOKEN)"
worker="$(get_env MAL_GALAXY_WORKER_TOKEN)"
dbpass="$(get_env POSTGRES_PASSWORD)"
dburl="$(get_env DATABASE_URL)"
[[ "${#admin}" -ge 32 ]] || fail "MAL_GALAXY_ADMIN_TOKEN must be at least 32 characters."
[[ "${#worker}" -ge 32 ]] || fail "MAL_GALAXY_WORKER_TOKEN must be at least 32 characters."
[[ "$admin" != "$worker" ]] || fail "Admin and worker tokens must be different."
[[ "${#dbpass}" -ge 24 ]] || fail "POSTGRES_PASSWORD must be at least 24 characters."
[[ "$dburl" == postgresql* ]] || fail "DATABASE_URL must point to PostgreSQL for the private Compose deployment."
unset admin worker dbpass dburl
pass "required secrets are present and independently sized"

[[ -f "$SIGNER_FILE" ]] || fail "Missing .env.signer. Configure the separate DNA signer before starting the complete stack."
signer_mode="$(stat -c '%a' "$SIGNER_FILE" 2>/dev/null || stat -f '%Lp' "$SIGNER_FILE")"
(( (8#$signer_mode & 077) == 0 )) || fail ".env.signer permissions are too broad; run chmod 600 MAL-GALAXY/.env.signer."
pass "separate signer environment file exists with restrictive permissions"

cd "$ROOT"
docker compose config --quiet || fail "Docker Compose configuration is invalid."
pass "Docker Compose configuration is valid"
printf '\nPreflight passed. This checks local configuration only; it does not provision compute, publish a service, or certify production security.\n'
