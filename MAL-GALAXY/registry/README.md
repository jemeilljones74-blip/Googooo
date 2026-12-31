# MAL GALAXY private OCI registry

This optional Compose service provides a private Distribution-compatible OCI registry for development/staging. It is not a hosted multi-region registry and is not a production approval by itself.

## Provision registry authentication

On the host, create the auth directory and generate a bcrypt htpasswd entry without placing the password in shell history:

```sh
install -d -m 0700 MAL-GALAXY/registry/auth
read -r -s -p "Registry password: " REGISTRY_PASSWORD
printf '\n'
docker run --rm --entrypoint htpasswd httpd:2 -Bbn galaxy "$REGISTRY_PASSWORD" > MAL-GALAXY/registry/auth/htpasswd
unset REGISTRY_PASSWORD
chmod 0600 MAL-GALAXY/registry/auth/htpasswd
```

Do not commit the generated htpasswd file. The repository ignore rules must exclude `MAL-GALAXY/registry/auth/`.

## Start and validate

```sh
docker compose -f MAL-GALAXY/docker-compose.yml --profile registry up -d registry
docker compose -f MAL-GALAXY/docker-compose.yml exec registry   wget -qO- http://127.0.0.1:5000/v2/ || true
```

The registry port is bound to host loopback only (`127.0.0.1:5000`); containers on the private Compose network use `registry:5000`. Docker clients on the host use `localhost:5000`. Basic auth must be combined with TLS before use beyond a local isolated development host. Do not configure Docker as an insecure registry for a public network.

## Security and production boundary

- Never expose port 5000 publicly without TLS and network policy.
- Store the htpasswd file outside source control and restrict file permissions.
- Use separate credentials per automation identity; rotate them.
- Pin images by immutable digest and enforce GALAXY DNA verification before runtime admission.
- This registry does not yet provide per-tenant repository authorization, OIDC, retention automation, replication, or a managed secret backend. Do not treat it as the final production registry.


## Host-side bootstrap

On the MAL GALAXY Linux host, from the repository root, run:

```bash
bash MAL-GALAXY/registry/bootstrap-registry.sh
```

The script prompts for a registry username and password, creates a bcrypt htpasswd entry under `MAL-GALAXY/registry/auth/htpasswd`, refuses to overwrite existing credentials, and starts the Compose registry profile. The credential directory and file are created with restrictive permissions. The file is intentionally excluded from Git; verify the repository ignore rules before use.

The registry is bound to loopback port 5000 only. It is not exposed to the internet. Remote build workers require a separately configured private network path and TLS/authenticated gateway. Do not disable TLS verification or mark the registry as an insecure registry on remote workers.

This script has been added to CI shell-syntax validation. Actual registry startup and authenticated push/pull still require execution on a provisioned Linux host and are not yet claimed as verified.
