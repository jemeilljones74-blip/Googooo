# MAL GALAXY Build Worker Contract

## Current control-plane contract
The authenticated `POST /internal/worker/claim` endpoint returns:
- deployment identity and requested commit;
- application ID, name, HTTPS repository, configured branch and runtime;
- explicit requirements for immutable image digests and signed GALAXY DNA manifests;
- an instruction that untrusted source must execute only in an isolated ephemeral builder.

The worker reports completion through `POST /internal/worker/deployments/{id}/result`. An `image_ready` result is rejected unless it includes a trusted signed GALAXY DNA manifest bound to the registered application, repository, requested commit (when set), runtime and exact image digest.

Workers must poll `GET /internal/worker/deployments/{id}` and stop work promptly when `cancelled=true`.

## Required executor design before running user code
Do not run repository code in the control-plane process or a privileged long-lived worker. The build executor must be a separate disposable workload with:
- rootless BuildKit or equivalent daemonless/isolated builder;
- no host Docker socket, host PID namespace, host filesystem mounts or privileged mode;
- dedicated unprivileged UID, user namespaces, seccomp and mandatory access controls where available;
- CPU, memory, process-count, disk, and wall-clock limits;
- bounded logs and output sizes;
- network disabled by default, with narrowly allow-listed dependency access when required;
- short-lived credentials scoped to a single repository checkout and image push;
- ephemeral workspace destroyed after each job;
- cancellation propagation and timeout cleanup;
- pinned base images and dependency provenance;
- image vulnerability and policy scans before signing;
- signer isolated from build process; the builder must never receive the release-signing private key.

## Release sequence
1. Claim job and validate application/repository allow-list.
2. Fetch exact requested commit (or resolve configured branch to an immutable commit and record it).
3. Create an isolated ephemeral build workload.
4. Build and scan the image; push to a private OCI registry.
5. Obtain registry-confirmed immutable image digest.
6. Send build metadata to a trusted signing service. The service independently validates job identity and digest, then signs a GALAXY DNA manifest.
7. Report digest plus signed manifest to the control plane.
8. Control plane verifies signature and application/repository/commit/runtime/digest binding and stores the attestation.
9. Destroy build workspace and revoke short-lived credentials.

## Explicit non-capabilities
This contract is not itself an executor. No real BuildKit worker, registry, image scanner, signing service, or application runtime is connected yet. Do not report a deployment as live until the separate runtime scheduler confirms a healthy running workload.
