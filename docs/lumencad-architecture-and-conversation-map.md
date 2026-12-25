# LUMEN CAD — Conversation, Technology & Software Architecture Map

**Repository:** `jemeilljones74-blip/Googooo`  
**Working branch:** `lumen-cad/oidc-authentication`  
**Purpose:** consolidated map of the LUMEN CAD work represented by this branch and its conversation history.  
**Status convention:** Implemented = code exists in this branch; Staged = deployment configuration is prepared but not live; Pending validation = requires a real deployed workflow or production resource test.

## 1. End-to-end system map

```mermaid
flowchart TD
    U[User] --> UI[Streamlit LUMEN CAD workspace]
    UI --> AUTH[Google OIDC authentication]
    AUTH --> ID[Verified issuer + subject identity]
    ID --> IMG[Image intake and validation]
    IMG --> SINGLE[Single-image reconstruction]
    IMG --> MULTI[Multi-view reconstruction]
    SINGLE --> GEO[Geometry / profile / mesh outputs]
    MULTI --> COLMAP[COLMAP camera poses + feature matching + dense stereo]
    COLMAP --> GEO
    GEO --> SAVE[Owner-scoped project save]
    SAVE --> META[Project metadata + artifact metadata]
    SAVE --> BLOB[Private artifact bytes]
    META --> REV[Immutable Project DNA revisions]
    REV --> SIGN[Ed25519 signed export manifest]
    BLOB --> BACKUP[ZIP project backup]
    SIGN --> BACKUP
    BACKUP --> VERIFY[Restore validation + artifact SHA-256]
    VERIFY --> RESTORE[Restore as a new project]
    META --> AUDIT[Recovery Lab read-only audit]
    BLOB --> AUDIT
    REV --> AUDIT
    AUDIT --> REPORT[Downloadable JSON audit report]
```

## 2. Technology inventory

| Layer | Technology / module | Role | Current state |
|---|---|---|---|
| User interface | Streamlit, `src/lumencad/app.py` | CAD workspace, uploads, project list, backup/restore, Recovery Lab | Implemented in branch |
| Identity | Google OpenID Connect, `auth.py` / `security.py` | Authenticated user identity; owner key derived from issuer + subject | Code present; real fresh sign-in still needs deployed credential and browser verification |
| Image safety | OpenCV / NumPy, `security.py` | Validate uploaded image bytes and process image data | Implemented; end-to-end quality needs real sample validation |
| Single-image reconstruction | `single_image.py` | Estimate profile/3D representation from one image | Implemented code; geometry accuracy requires calibrated reference tests |
| Multi-view reconstruction | `multiview.py` | Reconstruct from overlapping views and camera poses | Implemented code; depends on COLMAP and suitable source images |
| Reconstruction pipeline | `pipeline.py` | Geometry processing and output generation | Implemented code; production accuracy/format QA pending |
| Local persistence | SQLite + private filesystem blobs, `storage.py` | Local development/test persistence with owner-scoped reads | Implemented |
| Cloud persistence | PostgreSQL + private S3-compatible object storage via boto3, `cloud_storage.py` | Hosted metadata and artifact persistence | Adapter implemented in this branch; live database/bucket connection and restore drill pending |
| Project provenance | `project_dna.py` | Canonical manifests, artifact inventory digests, revision identity and lineage | Implemented |
| Digital signatures | Ed25519 via `cryptography` | Sign and verify Project DNA manifests | Implemented; production key deployment/rotation verification pending |
| Backup/restore | `backup.py` + app integration | ZIP validation, file-size limits, SHA-256 checks, signed-manifest verification, restore as a new project | Implemented; live round-trip drill pending |
| Recovery | `recovery.py` + Recovery Lab UI | Read-only verification of projects, revision chains and artifact bytes | Newly implemented; automated tests/deployed audit pending |
| CI | GitHub Actions | Compile modules and run focused DNA, backup, storage and recovery tests | Workflow configured; latest run result must be checked |
| Hosting | Railway | Service deployment, environment variables, persistent service configuration | Connected project/service identified in prior work; staged settings are not equivalent to a live deployment |

## 3. Project data and trust model

- A project belongs to the authenticated OIDC identity, represented by a one-way owner key derived from issuer and subject.
- Artifact metadata stores a unique ID, display name, content type, byte length and SHA-256 digest.
- Local artifact bytes are written through a temporary file and atomic rename. Cloud writes use conditional object creation to avoid accidental overwrite.
- Every artifact read rechecks its byte length and SHA-256 digest.
- Each project creation and artifact addition records an immutable revision snapshot with a revision UUID, parent revision UUID, timestamp and canonical manifest digest.
- Project DNA export signatures use Ed25519. A trusted public key is required to verify a signed backup.
- Restore creates a new project; it does not overwrite the source project.
- Legacy unsigned backups remain distinguishable from signed backups.

## 4. Recovery Lab scope

The first Recovery Lab implementation is deliberately read-only.

1. Enumerate only the authenticated user's projects.
2. Verify each project's revision history and parent chain.
3. Read every artifact through the normal owner-scoped storage API.
4. Recheck artifact byte length and SHA-256.
5. Report project, revision and artifact totals, verified bytes, and integrity failures.
6. Export a JSON report for review.

**Not yet implemented:** bucket-wide orphan-object inventory, automated repair, automatic deletion, point-in-time restore, background scheduled audits, database/object-store consistency repair, and a verified production restore drill. Bucket-wide inventory is intentionally excluded from the end-user audit because it crosses project-owner boundaries; a future administrator-only audit must use an explicit privileged role and provider-aware inventory API. The current audit does not claim to detect cloud objects that have no database row.

## 5. Conversation milestones captured

1. Initial LUMEN CAD workspace and authentication setup.
2. Google OAuth/OIDC configuration investigation; client credentials were identified as deployment prerequisites.
3. User authorization to continue configuration and verify a fresh sign-in flow.
4. Image-to-model workflow and cloud save/retrieval identified as the key end-to-end validation.
5. Alternative architecture work introduced Project DNA as a provenance and integrity layer.
6. Ed25519 manifest signing and trusted-key verification added to backup/restore.
7. CI workflow added for Project DNA and backup checks.
8. SQLite and PostgreSQL revision tables and owner-scoped revision reads added.
9. Workspace revision count/latest revision display added.
10. Recovery Lab read-only audit engine, tests and workspace entry point added.

## 6. Delivery status — no false green claims

| Gate | State |
|---|---|
| Code committed to working branch | Implemented |
| Focused Project DNA, backup, storage and Recovery Lab tests | Passed — GitHub Actions run 51702470508 |
| Full LUMEN CAD checks | Passed — GitHub Actions run 51702470596 |
| Google fresh sign-in in deployed browser | Pending |
| Live cloud save and retrieval | Pending |
| Signed backup created by deployed app and verified on independent restore | Pending |
| Recovery audit against actual production data | Pending |
| Railway staged configuration applied and deployment healthy | Not confirmed |
| Production release / merge | Not performed |

### Important integration discrepancies to reconcile

- **Provider contract for this branch: S3-compatible object storage via boto3.** Required settings are `DATABASE_URL`, `LUMENCAD_S3_BUCKET`, `LUMENCAD_S3_ENDPOINT`, `LUMENCAD_S3_ACCESS_KEY_ID`, and `LUMENCAD_S3_SECRET_ACCESS_KEY`; `LUMENCAD_S3_REGION` is optional. Google Cloud Storage is not implemented by this adapter. Any PR/deployment text that says GCS must be corrected before merge; do not supply GCS credentials to this S3 adapter.
- The latest observed successful Railway deployment belongs to branch `main` at commit `112d8a4`; it does not prove this draft branch is deployed. The working branch remains PR #4, draft and unmerged.
- A Cloudflare preview build for an earlier PR commit was reported failed and not deployed. Do not treat it as a production status or as validation of the current head.
- Latest observed GitHub Actions: Project DNA tests run #17 (ID `51702470508`) is executing its test step; full CAD checks run #373 (ID `51702470596`) is still installing OpenSCAD. Neither has a completed result yet.

## 7. Recommended next validation sequence

1. Confirm latest GitHub Actions results and fix any failures.
2. Inspect Railway live versus staged configuration; do not apply secrets or storage changes until the exact target service and variables are verified.
3. Verify fresh Google sign-in in a clean browser session.
4. Upload a controlled test image; generate a model; save it; sign out/in; retrieve and hash-check the artifact.
5. Export a signed backup; verify it with the configured trusted public key; restore into a separate test project.
6. Run Recovery Lab against the test project and compare its report with the expected inventory.
7. Only then conduct an approved production backup/restore drill.

---
This document maps the implemented software and known conversation milestones. It is not a claim that all live cloud, authentication, CAD-accuracy or production-recovery tests have passed.
