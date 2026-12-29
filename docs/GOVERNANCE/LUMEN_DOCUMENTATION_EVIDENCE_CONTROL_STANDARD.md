# LUMEN Project Documentation & Evidence Control Standard

**Effective date:** 2026-12-25  
**Program owner and originator:** Jemeill Llamar Jones  
**Applies to:** LUMEN research, software, simulations, experiments, engineering, product concepts, validation, governance, and release work.

## Governing requirement

All substantive project work must be documented in the appropriate repository location and traceable through the master milestone register. A conversation update is not a substitute for a repository record. Do not claim that work is saved, committed, tested, validated, proven, authorized, released, or merged unless the corresponding evidence has been checked.

## Required record for every substantive change

Each milestone or material change must record, as applicable:

1. **Identity:** milestone ID, descriptive title, date, workstream/branch, and project owner attribution.
2. **Purpose:** problem addressed, objective, scope, and decision being made.
3. **Prior state:** relevant baseline, earlier milestone, assumptions, dependencies, and existing limitations.
4. **Work performed:** design choices, implementation details, calculations, configuration, files changed, and why.
5. **Evidence provenance:** source title/authors/date/DOI or URL, exact experimental condition where available, source-data location, and distinction between directly measured results, derived quantities, model assumptions, estimates, and simulation inputs.
6. **Verification:** test names and outcomes, commands/workflows where available, exact commit SHA tested, environment, and reproducibility information.
7. **Results:** numerical outputs with units, uncertainty, sample size, and analysis method where available. Preserve negative, null, contradictory, and failed results.
8. **Limitations:** untested claims, model mismatch, missing data, uncertainty, scope exclusions, and what the result does not establish.
9. **Next gates:** specific follow-on work and objective acceptance criteria.
10. **Repository traceability:** exact file paths, branch, commit SHA(s), pull-request state, and CI state.

Not every field will apply to every change; mark it “not applicable” or “not yet available” rather than silently omitting a material evidence gap.

## Evidence and claim-status vocabulary

Use precise statuses and keep them separate:

- **Proposed / designed:** a concept or design exists.
- **Implemented:** code or artifact exists in the repository.
- **Tested:** specified tests were executed; include exact results and commit.
- **Software-verified:** required checks passed on the exact recorded commit.
- **Literature-supported:** external publications support the stated, bounded claim.
- **Experimentally observed:** a result was measured in a described experiment; preserve conditions and raw-data provenance.
- **Calibrated:** model parameters were estimated against declared data using a documented method and uncertainty analysis.
- **Independently validated:** performance was evaluated against predeclared, independent/held-out data.
- **Physically demonstrated:** a physical prototype or experiment produced recorded results.
- **Proven:** reserve for claims with an explicit proof or validation standard and complete supporting evidence. A successful simulation, literature analogy, unit test, or open pull request alone does not establish physical or scientific proof.

Never conflate a literature model's assumed/selected rate with a directly measured elementary rate. Never call a simulation result an experimental observation. Never generalize beyond the tested conditions.

## Repository layout and recordkeeping

- Keep technical reports, evidence ledgers, source notes, model specifications, and validation reports in the relevant project/workstream documentation directory.
- Keep executable source and tests in their established source/test locations.
- Update `docs/MILESTONE_REGISTER.md` for every substantive milestone, recording a concise summary, changed paths, evidence status, limitations, and commit SHA.
- Preserve the history of prior records; correct errors with dated amendments rather than silently rewriting historical conclusions.
- Keep external references and data provenance with the artifact that uses them. Record access dates for changing sources.
- Keep secrets, credentials, private keys, and sensitive personal data out of repository documentation and commit history.
- Keep PR status, merge status, and CI status distinct. A commit is not a merge; queued/running checks are not passed checks.

## Completion gate

A milestone is not documentation-complete until:
1. Its workstream report or decision record exists.
2. Source/tests/data artifacts are committed where applicable.
3. The master milestone register contains the entry and exact commit reference.
4. Repository files are fetched back to confirm the recorded paths and content.
5. Test/CI status and unresolved limitations are explicitly stated.

If a required artifact cannot be created or verified, report the gap plainly and leave the milestone pending. Do not invent commit IDs, data, results, approvals, or test outcomes.

## Operating rule

**Document as the work happens, not afterward.** Before closing a work session, reconcile the changed files, evidence, tests, decisions, limitations, next actions, and repository state into the relevant report and master register.
