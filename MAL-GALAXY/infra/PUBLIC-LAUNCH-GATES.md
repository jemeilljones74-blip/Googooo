# MAL GALAXY Public Launch Gates

This file prevents a private control-plane bootstrap from being mistaken for a public multi-tenant application-hosting service.

## Current verified boundary
- Ubuntu cloud-init and private single-node Docker Compose bootstrap are committed.
- The bootstrap creates local database, admin and worker credentials on the host.
- No production compute instance, registry, DNS zone, public gateway or public domain has been provisioned by this repository.
- The control plane currently relies on shared service tokens. It is not approved for direct public exposure or untrusted tenants.
- No customer application runtime is approved until the isolated builder, scheduler and runtime isolation checks pass.

## Provisioning prerequisites
An authorized account owner must provision an Ubuntu 24.04 x86_64 host and approve provider billing. Starting development capacity: 4 vCPU, 8 GiB RAM, 100 GiB SSD. Production capacity must be sized from measured build and runtime workloads; do not treat this minimum as a production recommendation.

Record privately in the provider account:
- Instance ID, region, public IP and SSH host key.
- Admin SSH public key and restricted management source IP.
- Private registry endpoint and robot/service account.
- DNS zone ownership and chosen root domain.
- Secret-manager/KMS location and recovery contact.

Never commit passwords, private keys, API tokens, registry credentials, DNS API keys, or provider credentials.

## Network exposure policy
Until identity and tenant authorization are complete:
- SSH: allow only trusted management source addresses or a VPN.
- Public internet: do not expose the control-plane API, dashboard, PostgreSQL, Docker socket/API, worker control endpoint or orchestration API.
- PostgreSQL: private container network only.
- Docker: never mount the host Docker socket into application/build workloads.
- Application ingress: disabled until tenant routing, workload isolation, quotas, abuse controls and TLS automation are verified.

## Required engineering release gates
1. PostgreSQL migrations, concurrency, queue lease recovery and Compose health checks pass in CI.
2. Builder runs each build in a disposable isolated environment with CPU/memory/disk/time limits, no host socket, restricted network egress, non-root execution and cleanup.
3. Private OCI registry uses scoped short-lived credentials; images have immutable digests, SBOM and signed provenance.
4. Scheduler enforces per-tenant quotas, placement, health checks, restart/backoff, stop/delete and deployment rollback.
5. Runtime workloads have per-application identity, network policies, filesystem isolation, resource limits and secrets mounted only at runtime.
6. Public gateway routes only application hostnames, provisions TLS, validates host ownership and prevents cross-tenant routing. Admin/control plane remains separately authenticated.
7. Identity provides verified accounts, MFA support, organization membership, role-based authorization, session revocation and audit logs.
8. GALAXY DNA verifies artifact digest, source revision, build provenance, policy decision and deployment identity before release; verification failures deny deployment.
9. Backups are encrypted and restore-tested; metrics, logs, alerts and incident procedures are available.
10. Independent security review and staging acceptance pass before public customer workloads are enabled.

## Launch sequence
A. Provision the owner-controlled host and restricted SSH access.
B. Run `infra/bootstrap-single-node.sh` and verify the private health endpoint locally over SSH.
C. Deploy and test builder, registry, scheduler and runtime on private networks.
D. Complete identity, tenant isolation, DNA enforcement and restore tests.
E. Only then configure the public gateway, DNS and TLS for application subdomains.

## Status
Current state: infrastructure templates and private bootstrap committed; actual host provisioning and all public-launch gates remain outstanding. This is a release checklist, not evidence of a running service.
