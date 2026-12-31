# MAL GALAXY Local Operations

## Start the control plane and PostgreSQL
1. Copy .env.example to .env in this directory.
2. Replace the database password, admin token and worker token with distinct long random values. Keep .env out of Git.
3. From this directory run: docker compose up --build -d
4. Check: docker compose ps
5. Open http://127.0.0.1:8000 and http://127.0.0.1:8000/docs. Enter the MAL_GALAXY_ADMIN_TOKEN in the dashboard to use the protected API.
6. Health check: curl http://127.0.0.1:8000/health
7. Stop: docker compose down. Preserve data with the named volume; use docker compose down -v only when intentionally deleting the local database.

The API is bound to loopback, not exposed to the public internet. The current dashboard has no end-user authentication and must remain private/local until identity, authorization, CSRF protections, rate limits and security review are implemented.

## Hybrid production topology
- Control plane: stateless API replicas behind private ingress.
- State: managed PostgreSQL or HA PostgreSQL with encrypted backups.
- Build plane: disposable, unprivileged BuildKit workers in isolated nodes/VMs; no host Docker socket; per-job CPU, memory, disk, time and network limits.
- Artifact plane: private OCI registry with immutable digests and retention policy.
- Runtime plane: Kubernetes or Nomad workers with namespaces, cgroups, seccomp/AppArmor, network policies, probes and quotas.
- Edge: ingress controller, external DNS automation and ACME certificate lifecycle.
- Owned capacity: add MAL-owned bare-metal nodes to the same scheduler when available; keep workloads portable.

## Safe release sequence
Do not expose this control plane or accept untrusted builds until authentication/RBAC, tenant isolation, secret storage, signed worker identity, build sandboxing, registry authorization, audit logging and restore tests pass.
