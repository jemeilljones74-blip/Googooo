# MAL GALAXY isolated build executor — implementation specification

Status: implementation specification; no production build executor is deployed by this document.

## Purpose

Turn a queued deployment into a reproducible OCI image without executing untrusted source in the control-plane process or on a privileged host.

## Required topology

```text
Git source (pinned commit)
        |
        v
Control plane -- short-lived, single-job lease
        |
        v
Worker coordinator (trusted, no source execution)
        |
        v
Disposable rootless BuildKit sandbox
        |
        +--> OCI image digest
        +--> SBOM
        +--> build log metadata
        |
        v
Private OCI registry
        |
        v
GALAXY DNA signing / verification service
        |
        v
Deployment admission queue
```

## Worker state machine

1. Poll the authenticated claim endpoint and obtain one leased deployment.
2. Validate repository URL against an explicit allowlist and validate the immutable source commit.
3. Request a single-use, narrowly scoped repository read credential from the credential broker.
4. Start a disposable rootless BuildKit job in a separate worker pool. Never mount the Docker/container runtime socket, host filesystem, cloud metadata endpoint, control-plane secrets, or signing keys into the sandbox.
5. Apply hard CPU, memory, PID, disk, wall-clock, log-size and network-egress limits. Deny access to private address ranges by default; allow only explicitly required source and package endpoints through an egress proxy.
6. Build using a pinned builder image and pinned base-image digests. Do not run privileged containers or accept arbitrary runtime flags from application source.
7. Export the OCI image to the private registry using a short-lived, per-job push credential. Record the immutable sha256 digest; never use a mutable tag as the deployment identity.
8. Generate an SBOM and build metadata. A separate signing service signs a manifest binding tenant, application, source repository, commit, builder identity, image digest and SBOM digest. The worker never receives the signing private key.
9. Submit the image digest and signed manifest through the existing worker result endpoint using the deployment lease token.
10. Remove the sandbox, temporary credentials and workspace even on failure. Report a bounded error and final status.

## Admission rules

- Reject non-HTTPS or non-allowlisted source repositories.
- Reject mutable or missing source commit references.
- Reject image references that are not sha256 digests.
- Reject missing, invalid, expired or mismatched GALAXY DNA attestations.
- Reject failed vulnerability, license or policy checks according to the configured release policy.
- Reject jobs whose lease has expired or whose lease token is stale.
- Never launch an image directly from a build tag; launch only the verified digest.

## Required negative tests

- Sandbox cannot reach the host, control plane database, cloud metadata, registry admin API, or another tenant's workspace.
- Build process cannot read worker credentials, DNA signing keys, other jobs' files or host paths.
- CPU, memory, PID, disk and wall-clock limits terminate abusive builds.
- Expired job credentials cannot read source or push images.
- A tampered image, SBOM or manifest fails admission.
- Tenant A cannot read, cancel, inspect or deploy Tenant B's build.
- Worker crash and lease expiry safely requeue the job without duplicate release.
- Cleanup removes temporary workspaces after success, timeout and crash.

## Release evidence required

The executor is not complete until CI runs a real rootless BuildKit job in a disposable sandbox, pushes an image to a private test registry, verifies the signed DNA manifest, and proves all negative isolation tests. A mocked worker or a documentation-only workflow does not satisfy this gate.
