#!/bin/sh
set -eu

# Materialize Streamlit's required OIDC secrets file from Railway runtime
# variables. Never log credential values and never commit this generated file.
if [ -n "${LUMENCAD_OIDC_CLIENT_ID:-}" ] || [ -n "${LUMENCAD_OIDC_CLIENT_SECRET:-}" ] || [ -n "${LUMENCAD_OIDC_COOKIE_SECRET:-}" ]; then
  : "${LUMENCAD_OIDC_CLIENT_ID:?Set LUMENCAD_OIDC_CLIENT_ID}"
  : "${LUMENCAD_OIDC_CLIENT_SECRET:?Set LUMENCAD_OIDC_CLIENT_SECRET}"
  : "${LUMENCAD_OIDC_COOKIE_SECRET:?Set LUMENCAD_OIDC_COOKIE_SECRET}"
  : "${LUMENCAD_OIDC_SERVER_METADATA_URL:?Set LUMENCAD_OIDC_SERVER_METADATA_URL}"
  : "${LUMENCAD_OIDC_REDIRECT_URI:?Set LUMENCAD_OIDC_REDIRECT_URI}"
  mkdir -p /app/.streamlit
  python - <<'PY'
import json
import os
from pathlib import Path

keys = {
    "redirect_uri": "LUMENCAD_OIDC_REDIRECT_URI",
    "cookie_secret": "LUMENCAD_OIDC_COOKIE_SECRET",
    "client_id": "LUMENCAD_OIDC_CLIENT_ID",
    "client_secret": "LUMENCAD_OIDC_CLIENT_SECRET",
    "server_metadata_url": "LUMENCAD_OIDC_SERVER_METADATA_URL",
}
lines = ["[auth]"]
for key, env_name in keys.items():
    lines.append(f"{key} = {json.dumps(os.environ[env_name])}")
path = Path("/app/.streamlit/secrets.toml")
path.write_text("\n".join(lines) + "\n", encoding="utf-8")
path.chmod(0o600)
PY
fi

exec "$@"
