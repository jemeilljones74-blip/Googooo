# DNA Launch Guardian

DNA Launch Guardian is an evidence-driven deployment gate.

## Release rule

A release is VERIFIED only when every required check is explicitly PASS.
FAIL blocks with BLOCKED_FAILURE. Missing or inconclusive evidence blocks
with BLOCKED_INCOMPLETE. Optional checks remain visible in the report but
do not independently block release.

## Standard checks

- Build and dependency installation
- Full automated test suite
- Security checks
- Deployment is live
- Public route can be opened
- Expected application identity/content is visible
- Persistence can be read and written safely

## Operational workflow

1. Build an immutable candidate.
2. Run unit, integration, security, and container-health checks.
3. Deploy the candidate to a preview environment.
4. Probe the public route and assert expected application content.
5. Verify persistence and critical user journeys.
6. Evaluate all evidence with `standard_launch_checks`.
7. Promote only if `release_allowed` is true.
8. Re-run a short smoke suite after promotion and monitor rollback signals.

## Safety properties

- No evidence is inferred from a deployment's existence.
- UNKNOWN is not PASS.
- Every check must include evidence or an explicit reason.
- Duplicate check names are rejected to avoid overwriting evidence.
- This decision engine does not itself deploy, approve legal compliance,
  prove data durability, or replace human review for high-impact releases.
- Store reports with candidate commit SHA, deployment ID, environment,
  timestamp, check results, and verifier recording/screenshot references.

## Integration

Import `standard_launch_checks` into the CI/CD release stage. Map actual
observed tool results to booleans; use `None` whenever a check was not run
or its result could not be established. Never hard-code successful results.
