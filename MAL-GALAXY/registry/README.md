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
