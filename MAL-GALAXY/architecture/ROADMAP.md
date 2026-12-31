# MAL GALAXY Architecture Roadmap

## Control plane
- Web dashboard and API
- Organization, user and role model
- Application and environment registry
- Deployment orchestration and audit events
- Secret references (vault-backed; never raw secrets)

## Build plane
- Git provider webhook and commit verification
- Disposable build worker per job
- Buildpacks or Dockerfile builds via rootless BuildKit
- Signed OCI images and private registry
- SBOM, vulnerability scan and provenance

## Execution plane
- Kubernetes or equivalent orchestrator
- Per-app resource limits and network policies
- Health checks, restart policy and rolling deployments
- Ingress, custom domains and automated TLS
- Persistent volumes and managed database provisioning

## Operations
- Logs, metrics, traces and alerts
- Backup/restore and disaster recovery
- Usage metering, quotas and cost controls
- Deployment rollback and release history

## Release gates
1. Local control-plane smoke tests.
2. Authentication and tenant isolation tests.
3. Isolated build-worker security review.
4. Runtime networking and storage tests.
5. Backup/restore exercise.
6. Staging deployment and operational acceptance.
7. Production launch only after all gates pass.
