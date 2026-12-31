# MAL GALAXY — Render Provisioning Runbook

Scope: independent MAL GALAXY control plane only. LUMEN is not part of this deployment.

## Blueprint resources

The root `render.yaml` defines:
- One private Docker control-plane service in Ohio.
- One private PostgreSQL 16 database in Ohio.
- Independently generated admin and worker service tokens.
- A required operator-supplied `MAL_GALAXY_DNA_PUBLIC_KEY` value, prompted securely by Render because it is marked `sync: false`.

The private service is intentionally not exposed on a public hostname. It is a private control-plane foundation, not yet the public multi-tenant application hosting product.

## Provisioning

1. In the Render dashboard, create a Blueprint from this repository.
2. Select branch `mal-galaxy/release-1` and root Blueprint file `render.yaml`.
3. Review the proposed private service and PostgreSQL plan and any recurring charges before approving.
4. Supply the DNA verification public key in the Render prompt. Never enter the DNA private signing key.
5. Approve provisioning only after confirming the service and database plans.
6. Wait for the private service deployment to finish. Render private services use TCP health checks; the app's `/ready` endpoint is available for internal operational checks.
7. Confirm the private service can reach PostgreSQL and that `/ready` returns HTTP 200 from an authorized internal network location.
8. Verify `/api/platform` reports actual configured capabilities. Do not mark the system production-ready until identity/RBAC, tenant isolation, external audit storage, isolated build execution, runtime orchestration, and recovery are implemented and tested.

## Important deployment constraints

- The private service does not provide a public dashboard URL. Do not convert it to a public web service until a separately authenticated ingress gateway and user identity system are ready.
- The current control plane accepts deployment requests into a database queue. A complete isolated builder, registry, image signer, and runtime scheduler are not yet connected.
- The worker token is a service credential. It is not a user identity or authorization model.
- The DNA public key is public verification material only. Keep the private signing key outside the platform and outside build workers.
- The deployment plan may incur recurring charges. No resources are provisioned by committing this file; provisioning requires explicit approval in the hosting account.

## Release checks

- Docker image builds from repository root using `MAL-GALAXY/Dockerfile`.
- The image installs dependencies from `MAL-GALAXY/requirements.txt`.
- The app binds to the Render-provided `PORT`.
- PostgreSQL connection URLs are normalized to the installed psycopg 3 driver.
- `/health` is a process liveness check; `/ready` checks the database connection.
- GitHub Actions workflow `.github/workflows/mal-galaxy-ci.yml` runs control-plane and DNA tests on branch changes. Confirm a successful run before treating tests as passed.
