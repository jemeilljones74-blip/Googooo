# MAL GALAXY private OCI registry

The optional Compose registry provides a local/private Distribution-compatible OCI endpoint for development and staging. It is not a hosted multi-region service and does not yet provide per-tenant repository authorization.

## Provision credentials on the Linux host

From the repository root:

```bash
bash MAL-GALAXY/registry/bootstrap-registry.sh
```

The script prompts for a username and password, creates a bcrypt htpasswd record using a temporary `httpd` container, refuses to overwrite existing credentials, applies restrictive permissions, validates Compose configuration and starts the registry profile. It does not put the password in shell arguments or source control. Keep `MAL-GALAXY/registry/auth/htpasswd` out of Git and protect it with encrypted backups.

## Local use

The registry listens on host loopback at `127.0.0.1:5000`. Containers on the private Compose network use `registry:5000`. Authenticate with the username/password entered during bootstrap:

```bash
docker login localhost:5000
docker tag my-app:local localhost:5000/my-team/my-app:dev
docker push localhost:5000/my-team/my-app:dev
```

The Compose registry profile stores image layers in a named persistent volume. Do not remove that volume during routine upgrades.

## CI acceptance

The MAL GALAXY GitHub Actions workflow creates ephemeral credentials, starts the registry, authenticates, pushes a smoke-test image, deletes the local copy, pulls it back from the registry, logs out and tears down the test stack. This proves basic authenticated OCI push/pull in CI when that workflow run passes.

## Security boundary

- Registry host port is loopback-only; do not expose port 5000 to the public internet.
- Basic auth must be combined with TLS before remote use. Remote builders should connect over a private network through an authenticated TLS endpoint.
- Never disable TLS verification or configure an internet-facing insecure registry.
- Rotate credentials and use separate identities for automation.
- Pin deployable images by immutable digest; tags are mutable.
- Runtime admission must verify GALAXY DNA provenance, signature, SBOM and vulnerability policy.
- This single registry does not yet provide tenant-level authorization, OIDC, managed secrets, replication, retention automation or production disaster recovery.

Actual host startup and production operation still require a provisioned Linux host and independent operational/security validation.
