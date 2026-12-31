# MAL GALAXY Deployment Status

## Identity and separation
- Project: MAL GALAXY.
- Owner: Jemeill Llamar Jones.
- Enterprise: MANSA AURUM LUMEN VENTURES, INC.
- Dedicated branch: mal-galaxy/release-1.
- Independent from LUMEN; no LUMEN application code or Railway projects were modified.
- Infrastructure decision: hybrid (MAL-owned control plane and product code, dedicated compute initially, owned hardware added as capacity grows).

## Implemented in repository
- FastAPI control-plane API and browser dashboard.
- SQLAlchemy persistence with SQLite local default and PostgreSQL DATABASE_URL support.
- Application registry and deployment request/history records.
- Authenticated build-worker claim/result API using MAL_GALAXY_WORKER_TOKEN.
- OCI sha256 image digest validation, deployment events, cancellation and worker cancellation polling.
- API test suite and CI workflow with compile and pytest steps.

## Verification evidence
- GitHub Actions workflow: MAL GALAXY CI, run 5, completed successfully (compile and API/queue tests passed) for the release branch workflow update commit.
- Follow-on worker cancellation-polling endpoint and its added assertion were committed after that successful run; a fresh CI result for those final follow-on changes is not yet confirmed.
- Repository updates were accepted by GitHub; latest code should be checked by a fresh CI run before release.

## Not yet provisioned or operational
- No production host/cluster has been provisioned for MAL GALAXY.
- No isolated build executor or OCI registry is connected.
- No live application container runtime, scheduler, ingress, custom domain or TLS automation.
- No end-user authentication, organization RBAC, tenant isolation, vault-backed secrets or production security review.
- No managed database provisioning, persistent volumes, backups/restore, metrics/logging pipeline or metering.
- Therefore the platform is a tested control-plane foundation, not yet a live Railway-equivalent service. Do not expose the current dashboard/API publicly or describe app deployments as live.
