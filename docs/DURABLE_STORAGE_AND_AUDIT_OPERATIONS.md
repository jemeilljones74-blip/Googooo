# LUMEN CAD durable request and audit operations

## Scope

This document defines the release requirements for durable project-request records and download-audit evidence. It does not enable checkout, payment collection, refunds, or paid entitlements.

## Storage contract

- Project artifacts and project metadata remain on the existing PostgreSQL/private-object-storage path.
- Project requests and request-status history currently use SQLite through `ProjectRequestStore`. Until a reviewed database migration is complete, the SQLite database MUST be placed on a Railway persistent volume, not the container filesystem.
- Set `LUMENCAD_DATA_DIR=/data` and `LUMENCAD_REQUESTS_DB=/data/project-requests.sqlite3` only after confirming that `/data` is mounted to the intended persistent volume in the target environment.
- Set `LUMEN_AUDIT_LOG=/data/audit.jsonl` only when the same durable mount is confirmed.
- `LUMEN_AUDIT_HMAC_KEY` must be a randomly generated secret of at least 32 bytes, stored only in Railway's secret-variable facility. Never commit the key or print its value in logs.
- Do not copy production secrets or production data into preview/sandbox environments. Use isolated test keys and synthetic records.

## Audit archive and retention

The local JSONL HMAC chain detects modifications within the chain, but it is not an immutable archive. A separate archive job/service must:

1. Read only completed audit-log segments or take a consistent snapshot.
2. Verify the full HMAC chain before archival.
3. Upload the verified segment to a separately administered, private object-storage bucket or account.
4. Use object versioning or write-once retention controls where supported.
5. Record the archive object identifier, byte length, SHA-256 digest, event range, and verification result in an archive manifest.
6. Alert on failed verification, upload failure, missing expected archive, or retention-policy drift.
7. Never delete the source log until archive verification and a tested recovery copy both exist.

Recommended initial policy, subject to owner/legal review: daily archive, 35-day online retention, 12 monthly archive copies, and a quarterly restore drill. This is a proposed policy, not a claim that Railway or the current bucket enforces it.

## Recovery acceptance

A release is not accepted until a clean isolated environment demonstrates:

- Create a request, transition it, restart/recreate the application process, and retrieve the same request and complete status history.
- Confirm a different owner cannot read or list the request.
- Generate a real download callback and verify the event is appended.
- Verify the HMAC chain, modify a test copy, and confirm tampering is detected.
- Archive a verified segment, retrieve it into a clean environment, and verify its manifest digest and HMAC chain.
- Restore a project backup as a new project and verify artifact hashes.
- Record test run identifiers, commit SHA, environment, timestamps, and pass/fail output.

## Railway deployment gates

- Confirm the volume mount path and service attachment before setting file paths.
- Confirm the app and PostgreSQL are healthy after configuration.
- Do not change production variables or mounts as part of a preview test.
- Automated Railway service backups are a separate feature and may require a higher Railway plan. An object-storage archive is not a substitute for a tested database backup.
- Keep payment integration disabled and separate from this work.

## Current implementation notes

The current application uses SQLite for project requests and local JSONL for download audit. The HMAC log itself explicitly requires shipping to separately administered append-only storage. The tests in this branch add store-recreation coverage; they do not by themselves prove Railway volume persistence or external archive recovery.
