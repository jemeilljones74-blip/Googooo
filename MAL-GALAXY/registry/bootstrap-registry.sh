#!/usr/bin/env bash
set -Eeuo pipefail
umask 077

# Creates the private registry's htpasswd file without committing credentials.
# Run from the repository root on the MAL GALAXY host.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
REGISTRY_DIR="$ROOT/MAL-GALAXY/registry"
AUTH_DIR="$REGISTRY_DIR/auth"
AUTH_FILE="$AUTH_DIR/htpasswd"

command -v docker >/dev/null || { echo "Docker is required." >&2; exit 1; }
docker info >/dev/null 2>&1 || { echo "Docker daemon is not reachable." >&2; exit 1; }
mkdir -p "$AUTH_DIR"
chmod 700 "$AUTH_DIR"

if [[ -e "$AUTH_FILE" ]]; then
  echo "Refusing to overwrite existing registry credentials: $AUTH_FILE" >&2
  exit 1
fi

read -r -p "Registry username: " REGISTRY_USER
[[ "$REGISTRY_USER" =~ ^[a-zA-Z0-9._-]{3,64}$ ]] || { echo "Username must be 3-64 safe characters." >&2; exit 1; }
read -r -s -p "Registry password (minimum 24 characters): " REGISTRY_PASSWORD
printf '\n'
[[ "${#REGISTRY_PASSWORD}" -ge 24 ]] || { echo "Password is too short." >&2; exit 1; }

# Password is supplied to the temporary container over stdin, not command args.
printf '%s\n' "$REGISTRY_PASSWORD" | docker run --rm -i httpd:2.4-alpine sh -ceu '
  IFS= read -r password
  htpasswd -Bbn "$1" "$password"
' sh "$REGISTRY_USER" > "$AUTH_FILE"
unset REGISTRY_PASSWORD
chmod 600 "$AUTH_FILE"

cd "$ROOT/MAL-GALAXY"
docker compose --profile registry config --quiet
docker compose --profile registry up -d registry
echo "Private registry started on loopback port 5000."
echo "It is not public-facing. Put a TLS-terminating, authenticated private network gateway in front before remote use."
echo "Credential file: $AUTH_FILE (keep it out of source control and backups without encryption)."
