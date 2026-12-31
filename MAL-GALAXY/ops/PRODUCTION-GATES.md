# Production acceptance gates

- [ ] GitHub Actions CI green on target branch
- [ ] API smoke tests cover create/list/delete and deployment request
- [ ] Authentication with secure session management
- [ ] Organization membership and role-based authorization
- [ ] Tenant isolation tests
- [ ] Secret manager integration; no secrets in app metadata
- [ ] Build workers isolated from control plane and each other
- [ ] Rootless build execution, CPU/memory/time limits, egress policy
- [ ] OCI registry with immutable digests and image provenance
- [ ] Runtime scheduler with per-app limits and health probes
- [ ] HTTPS ingress, custom domains and certificate renewal
- [ ] Logs, metrics, alerts and audit trail
- [ ] Database backups and tested restore
- [ ] Security review and incident response runbook
- [ ] Staging deployment verified before production approval

A green CI run does not establish production readiness. No release may be marked operational until all relevant gates have evidence.
