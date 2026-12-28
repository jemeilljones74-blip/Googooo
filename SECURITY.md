# Security policy

## Scope

This repository contains LUMEN CAD application source code. Do not store confidential inventory records, original private asset photographs, CAD source files containing sensitive designs, credentials, access tokens, personal information, or production audit logs in this repository.

The repository is currently used as a software source repository. Before any confidential inventory is stored, move the application source to a private repository and place inventory data in a separately administered private data store with encryption at rest, TLS in transit, managed key rotation, least-privilege access, and independently controlled backups.

## Reporting a vulnerability

Do not publish exploit details, credentials, private inventory records, or sensitive screenshots in a public issue. Report suspected vulnerabilities privately to the repository owner through GitHub's private vulnerability reporting feature when enabled. Include the affected component, impact, reproduction conditions, and a safe contact method. Do not include live secrets or real customer/asset data.

## Minimum release gates

A production inventory deployment is not approved until all of the following are demonstrated:

- Authentication through a maintained identity provider with MFA/passkeys; no shared or default accounts.
- Server-side authorization on every read, write, export, delete, and administrative operation.
- Separate owner, administrator, editor, and read-only permissions with deny-by-default behavior.
- Private encrypted object/database storage; keys held in a managed KMS or secret manager, separate from stored data.
- Upload validation, malware scanning, file-size and pixel-count limits, and isolated processing for untrusted files.
- Append-only audit export to a separately administered immutable/WORM destination; the local HMAC chain alone is not immutable.
- Encrypted, access-separated backups and successful restore drills.
- Dependency/container scanning, secret scanning, patch process, alerting, incident response, and periodic access reviews.
- Independent security review and documented acceptance tests before real inventory is loaded.

## Current implementation status

The code currently provides filename normalization, image extension/signature/byte-size checks, Pillow-based image decoding verification, a 40-million-pixel image limit, SHA-256 upload fingerprints, and an HMAC-linked local audit log. These are supporting controls, not a complete security boundary. Image validation does not replace malware scanning or isolated processing. The Streamlit application does not yet implement production authentication, server-side role-based authorization, encrypted inventory persistence, malware scanning, immutable external audit storage, or managed backup/restore. Do not treat this application as production-secure for confidential inventory until those controls are implemented and tested.
