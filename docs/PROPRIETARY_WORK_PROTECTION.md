# LUMEN CAD — Proprietary Work and Repository Protection Policy

**Project attribution:** Jemeill Jones  
**Repository:** `jemeilljones74-blip/Googooo`  
**Status:** Ownership and formal IP paperwork pending; protect project materials as proprietary in the interim.  
**Effective record date:** 2026-12-24

## 1. Handling rule

Treat LUMEN CAD source, product plans, technical methods, designs, customer workflows, engineering records, and unpublished project materials as proprietary project work pending completion of the owner's formal ownership and protection paperwork.

This is an internal handling instruction and repository notice. It does not itself establish registration, patent rights, trademark rights, a signed assignment, or a legal determination of ownership. Preserve provenance and dated records; do not invent filing numbers, registrations, assignments, or third-party permissions.

## 2. Public repository warning

The GitHub repository is currently public. Public visibility means repository contents and commit history can be viewed and copied by others. A proprietary notice, CODEOWNERS file, and `.gitignore` do not make a public repository private and do not remove information already committed.

Until visibility is changed by an authorized repository administrator:
- Do not commit secrets, customer data, private inventory, non-public product roadmaps, sensitive design files, unreleased reference imagery, or credentials.
- Keep private assets in a separately controlled private storage environment.
- Review the full Git history before moving any sensitive material; deleting a file in a later commit does not erase earlier public commits.
- If a secret was ever committed, revoke/rotate it first and perform an appropriate history-remediation process; never rely on deleting the visible file alone.

## 3. Repository change control

- Keep changes on reviewed feature branches until they pass automated checks.
- Require owner review before merging to the release branch.
- Use a protected default branch with required pull requests, required status checks, and no force pushes.
- Limit repository administration and deployment credentials to explicitly authorized maintainers.
- Keep production secrets in the deployment provider's secret manager, never in GitHub source, issues, workflow logs, or documentation.
- Review third-party dependencies, licenses, model weights, datasets, fonts, and generated assets before commercial distribution.
- Preserve dated commit SHAs, test runs, design decisions, and source provenance in the Development Record.

The `.github/CODEOWNERS` file identifies the project owner's GitHub account as the requested reviewer. CODEOWNERS alone does not enforce review; repository rules must be enabled separately by an authorized administrator.

## 4. Asset and customer-data boundaries

- Customer uploads and private project assets must remain in private storage with server-side account authorization.
- Do not place customer files or proprietary inventory in this public repository.
- Do not expose service-role keys or payment-provider secrets to browser code.
- Use short-lived signed links for private downloads and verify ownership server-side before issuing them.
- Keep untrusted uploads quarantined until malware scanning and isolated file processing are deployed.
- Maintain retention, deletion, incident-response, and backup/restore controls before production launch.

## 5. Commercial and ownership documentation

Record each material invention, design, code module, and contribution with date, author/source, repository commit, supporting evidence, and status. Track third-party and open-source components separately from original project work. Formal IP assignments, registrations, corporate ownership, and licensing terms must be completed and reviewed through the appropriate legal process before making legal-status claims to customers or partners.

## 6. Incident response

If confidential material or credentials are exposed:
1. Restrict access or take the affected service offline where necessary.
2. Revoke and rotate exposed credentials immediately.
3. Identify affected commits, files, users, and downstream copies.
4. Preserve incident evidence and record the event in the Development Record.
5. Notify affected parties where required and obtain qualified security/legal review.

## 7. Release gate

No production release is approved solely because source code is committed or CI passes. Release requires verified repository access controls, live tenant-isolation tests, private-storage tests, malware scanning/quarantine, payment and entitlement validation (if monetized), backup/restore evidence, monitoring, and security review.
