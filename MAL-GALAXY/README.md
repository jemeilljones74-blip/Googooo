# MAL GALAXY — Release 1

Owner: Jemeill Llamar Jones  
Enterprise: MANSA AURUM LUMEN VENTURES, INC.

MAL GALAXY is an independent application deployment platform. This repository branch is dedicated to MAL GALAXY and does not change LUMEN application code.

## Release 1 scope
- Application registry and configuration
- Deployment request and history records
- Runtime selection (Python, Node.js, static, Docker)
- Health and status dashboard
- Deployment logs and lifecycle controls
- Control-plane API

## Engineering truth
The first release is a control-plane foundation. It does not yet build arbitrary repositories or execute containers. A production PaaS requires isolated build workers, an image registry, runtime orchestration, ingress/DNS/TLS, secret management, authentication/RBAC, quotas, observability, backups and security testing.

## Safety
Never store deployment secrets in source code or ordinary application records. Never run untrusted builds on the control-plane host. Build jobs must execute in disposable isolated workers with resource limits and no privileged host access.
