# LUMEN / MAL Milestone Register

**Owner and originator:** Jemeill Llamar Jones  
**Mission:** CREATE. DISCOVER. IMPROVE. CONTRIBUTE.  
**Project principle:** Lumen is the project; Frequency Alchemy is the science.

This register preserves the milestones, decisions, and intended direction established by the project owner. It distinguishes completed project milestones from concepts, proposed designs, and work still requiring engineering validation. A recorded milestone is not, by itself, a claim of scientific proof, certification, production readiness, or commercial deployment.

## 1. LUMEN CAD — software and engineering platform

| Milestone | Record | Status |
|---|---|---|
| Repository and Railway integration | Connected GitHub repository `jemeilljones74-blip/Googooo` and Railway project; isolated verification environments established. | Access verified |
| PR #11 — revenue foundation | Feature branch and pull request reviewed; isolated Railway bring-up reported blocked by missing Railway deployment definition. | Open / blocked validation |
| PR #12 — commercial controls | Commit `95a83abaf813fa985b6b8bc80eb77747ad5ba5b0` checked in Railway sandbox: app HTTP 200, PostgreSQL readiness, database query, and image build passed. | 4/4 infrastructure checks; functional release gates remain |
| Request interface | Authenticated sidebar project-request workflow and lifecycle Draft → Submitted → Accepted → In Progress → Delivered were introduced in the development work. | Implemented in code; end-to-end persistence not accepted |
| Download audit | Local JSONL audit and HMAC-chain test path identified. | Local integrity work exists; independent immutable archive not implemented |
| PR #13 — durability and recovery | Branch `test/durable-request-audit-recovery`; restart-oriented request/audit regression coverage and storage/retention operations documentation added. | Draft; CI and review required |
| Railway persistence | Production application and PostgreSQL services reported online; application volume reported mounted at `/data`. | Infrastructure reported; request and audit restart recovery not proven |
| Backup/retention | Automated Railway backups were attempted; Railway rejected schedule changes because workspace plan requirements were not met. Independent archive policy documented as proposed. | Not configured / restore drill outstanding |
| Authentication | OIDC integration exists in application source. | Real Google OAuth client credentials and callback login/logout remain unverified |
| Payment | Explicitly separated from technical release. | Not activated; financial reconciliation remains separate |

### LUMEN CAD acceptance gates

1. CI passes on the exact PR head commits.
2. Request create/read/list and owner isolation tests pass.
3. Request status history survives a real service restart using the intended durable store.
4. Download callback creates an audit event in the deployed application.
5. HMAC verification succeeds and tampering is detected.
6. Audit records are archived to independently administered storage with manifest digest and retention controls.
7. Restore a verified archive into a clean isolated environment and verify the recovered chain.
8. Restore project/database backup and verify artifact hashes.
9. Verify actual OIDC login and logout.
10. Only then consider merge order and production promotion.

## 2. LUMEN research and invention portfolio

| Workstream | Owner-established milestone or design direction | Recorded status |
|---|---|---|
| LUMEN-M1 — Frequency & Vibration | Foundational frequency/vibration research package. | Completed by owner direction; do not reopen |
| M2 — Energy & Matter | Baseline enclosure 24 × 18 × 18 in; front/top windows, modular platforms, rear electronics. | Design baseline; engineering validation outstanding |
| M3 — Materials & Process | Materials and process research following M2. | Workstream established |
| Lumen E-ARRAY V0.1 | 16-electrode research platform; test-environment and geology applications. | Concept/design stage; validation outstanding |
| LUMEN-MJ1 Magnetic Jet Engine | Electric magnetic propulsion and hybrid turboelectric direction. | Concept/design stage |
| LUMEN-X1 | 30–50 passenger supersonic experimental research aircraft concept. | Concept design; no certification or flight validation claimed |
| AQUA-X1 | 500 m underwater research lab/city concept, six-engine architecture, magnetic/MHD and hydro systems. | Concept design; feasibility and safety validation outstanding |
| AU-GX2 | TERRA / SUBTERRA / AQUA geology remapper; GEO-INTELLIGENCE CORE and articulated track-leg concepts. | Concept design |
| Energy harvesting | Magnetic vibration harvester and motor research. | Research workstream; measured performance evidence required |
| Bioelectricity / neurofrequency | Research into bioelectricity and neurofrequency. | Research workstream; evidence and validation required |
| LST equation / Research OS | Equation documentation and Lumen Research OS. | Portfolio items; versioned technical review required |

## 3. MAL Ventures — business and product milestones

**Company:** MANSA AURUM LUMEN VENTURES, INC. (MAL Ventures).  
**Governance rule:** Incorporation remains pending until official evidence is available. Verified deployable capital starts at zero; proposed financing targets are not secured funds.

| Workstream | Milestone / decision | Status |
|---|---|---|
| Operating foundation | Founder Command Center, governance, capital planning, supplier and sales controls, and project boards defined. | Planned / staged work; verify each artifact separately |
| Property Intelligence | Separate B2B broker-operations/content workflow service; synthetic property records for pilots. | Offer and pilot validation outstanding |
| Transit 35 | First-sale and validation-gated product direction; 35 L main compartment, expanded pockets, executive styling. | Design/validation stage |
| MAL Performance / MAL Brands / MAL Global Commerce | Preferred revenue sequence. | Strategic direction |
| APEX-TR1 / APEX-C1 | Lumen vehicle concepts; raised off-road sports truck and exotic hypercar directions. | Concept designs |
| LOKI EXTREME | MAL personal-vehicle project; 6×4 drivetrain direction and 8–12 occupant concept. | Concept design |
| AU-GX2 geology rover | All-terrain geology, gold-detection, sonar and remapping direction. | Concept design |
| LUMEN MAGNUS | Watch and horology line. | Product-line concept |

## 4. Governance, provenance, and release discipline

- Preserve the owner's attribution as founder, creator, and originator where the owner directs.
- Keep the Master Invention Register with provenance, date, branch, evidence, and validation status.
- Use statuses DRAFT, PENDING REVIEW, and APPROVED FOR RESEARCH; do not imply approval or validation without evidence.
- Keep public materials separate from protected files and secrets.
- Never commit OAuth client secrets, HMAC keys, payment credentials, or production data.
- Keep payment integration and financial reconciliation separate from CAD engineering release.
- Do not reopen LUMEN-M1 unless the owner explicitly directs it.
- Keep production unchanged until release gates pass.

## 5. Evidence and change log

| Date | Milestone | Evidence / reference |
|---|---|---|
| 2026-12-25 | PR #12 isolated infrastructure verification | Commit `95a83abaf813fa985b6b8bc80eb77747ad5ba5b0`; Railway sandbox checks reported 4/4 |
| 2026-12-25 | PR #13 durability test and operations-documentation branch | `test/durable-request-audit-recovery`; draft pull request; CI/review pending |
| 2026-12-25 | Railway retention attempt | Automated schedule rejected due to workspace plan requirement; no schedule activation claimed |

| 2026-12-25 | Production configuration inventory | Railway production app and PostgreSQL services both reported live with successful latest deployments; app volume `/data` (500 MB) and database volume (500 MB) are mounted. App variable-name inventory includes OIDC, S3, and audit-HMAC settings; secret values were not read, so credential validity is not established. |
| 2026-12-25 | Railway source-binding inspection | Production service `lumen-cad-app` is live and its source is already `jemeilljones74-blip/Googooo`; latest deployment reports SUCCESS, with no staged changes. The 500 MB `/data` volume is mounted. This verifies the current source binding and deployment record, not automatic push-trigger behavior or actual OAuth login validity. |
| 2026-12-25 | PR #13 recovery-test scope review | CI workflow passed on `ead357fa027f3526658fea4e3f3734984f9bac2e`. Source review confirms the request test recreates a `ProjectRequestStore` against the same temporary SQLite file and the audit test appends twice in one test process; these are useful store/chain regression tests, not a true OS process restart or Railway-volume recovery drill. An isolated Railway sandbox was created at that commit with empty data stores (`unsupported` volume fork); it remained in `building` during this checkpoint, so no persistence verdict is claimed. Production was not changed. |
| 2026-12-25 | PR #13 subprocess-restart test improvement | Commit `8eecb0713a46df200585f80a0d940cdf3534d3ea` replaces same-process store recreation with separate Python interpreter processes for request recovery and HMAC-chain continuation. This tests process-boundary recovery on a temporary local filesystem. A CI run for this new commit has not yet appeared; Railway persistent-volume recovery and independent archive/restore remain unproven. |
| 2026-12-25 | PR #13 CI checkpoint | Head `ead357fa027f3526658fea4e3f3734984f9bac2e`: GitHub Actions workflow `LUMEN CAD checks` completed successfully (run `51756774857`). This confirms the CI workflow passed on that exact commit; it does not replace Railway persistent-volume restart/recovery, independent archive/restore, OIDC browser login, or production release acceptance tests. |

**Maintenance rule:** Update this register when a milestone is implemented, tested, accepted, superseded, or explicitly deferred. Record commit/PR identifiers and test evidence for software changes. Record drawings, calculations, test reports, and revision identifiers for physical engineering work.

## 6. LUMEN-DL1 — DNA Locomotion & Adaptive Molecular Systems

**Program owner and originator:** Jemeill Llamar Jones.  
**Mission:** CREATE. DISCOVER. IMPROVE. CONTRIBUTE.  
**Status:** DRAFT / proposed research architecture; no biological validation or novelty claim.

| Milestone | Scope | Status |
|---|---|---|
| DL1.01 | DNA self-motion / polymer translocation; distinguish DNA movement from movement of attached machinery. | Research charter established |
| DL1.02 | Engineered DNA surface and track walkers; attachment, release, and rebinding. | Research charter established |
| DL1.03 | Protein-assisted movement along DNA and DNA reorganization; identify the actual moving object. | Research charter established |
| DL1.04 | Shape-driven movement through bending, twisting, folding, looping, and conformational coupling. | Research charter established |
| DL1.05 | Integrated ATA-DNA architecture: attachment, pathway navigation, locomotion, shape control, adaptation. | Proposed concept |
| DL1.06 | Abstract stochastic simulator for comparative exploration. | Initial prototype added; execution/tests pending |
| DL1.07 | Literature-based parameter calibration, sensitivity analysis, and model verification. | Pending |
| DL1.08 | Reproducible technical contribution package. | Pending |

**Evidence discipline:** DNA is a polymer and does not autonomously walk like an organism. Artificial DNA walkers and protein molecular motors are distinct systems. The term “tunneling” means pathway navigation in this program unless quantum tunneling is specifically measured. Simulation outputs are illustrative until calibrated against compatible experimental measurements.

**Repository artifacts:** `docs/LUMEN-DL1/RESEARCH_CHARTER.md`; `tools/dl1_locomotion_sim.py`. Branch: `research/lumen-dl1-dna-locomotion`.


## LUMEN-DL1 research continuation — evidence and simulator verification

**Program owner and originator:** Jemeill Llamar Jones.

- Added `docs/LUMEN-DL1/EVIDENCE_REGISTER.md` with literature-supported baselines for polymer translocation, engineered DNA walkers, protein-assisted DNA movement/loop extrusion, and DNA conformational mechanics.
- Added `docs/LUMEN-DL1/MODEL_SPEC.md` defining moving-object/reference-frame distinctions, model outputs, and interpretation limits.
- Refined `tools/dl1_locomotion_sim.py` so attachment and conformation state persist across simulation ticks; adaptive mode now retains its module states across mode switches.
- Expanded `tests/test_dl1_locomotion_sim.py` to cover all five modes, deterministic seeds, adaptive switching, and invalid step counts.
- **Local smoke-test result:** 4 tests passed. This was a local execution of the simulator/test logic; GitHub Actions has not yet reported a run for this branch.
- **Limitations:** parameters remain illustrative; this is not molecular dynamics, biochemical kinetics, or experimental evidence. No wet-lab activity or production deployment was performed.

**Evidence anchors:** nanopore-driven DNA translocation; artificial DNA walkers; the 2026 artificial protein walker Tumbleweed; SMC-family DNA translocation/loop extrusion; and DNA mechanics in nanochannels. See the evidence register for bibliographic details and source links.

**Current branch:** `research/lumen-dl1-dna-locomotion`.

- Opened draft pull request **#14** against `test/durable-request-audit-recovery` for review; it is not merged.
- Latest GitHub Actions query for `research/lumen-dl1-dna-locomotion` returned zero workflow runs. CI remains pending/unreported; local tests are not a substitute for repository CI.
- Review link: https://github.com/jemeilljones74-blip/Googooo/pull/14


### LUMEN-DL1 Monte Carlo comparison continuation — 2026-12-25

- Added `tools/dl1_sensitivity_study.py` to run repeatable multi-seed comparisons across all five abstract simulator modes and report mean, sample standard deviation, minimum, and maximum for displacement, velocity, directionality, detachments, illustrative energy units, and adaptive switches.
- Added `tests/test_dl1_sensitivity_study.py` for output coverage, fixed-seed reproducibility, and invalid-input rejection.
- Added `docs/LUMEN-DL1/MONTE_CARLO_PROTOCOL.md` defining the run protocol and interpretation limits.
- Outputs are dimensionless simulator values. The energy field is an arbitrary cost proxy, not joules or ATP/free-energy accounting. The adaptive controller's environment switches are prescribed, not autonomous biological adaptation.
- Local execution and CI for these new files have not yet been independently confirmed. GitHub Actions lookup for the newest commit returned no runs at this checkpoint.
- No wet-lab activity, production deployment, or biological validation is claimed.


### LUMEN-DL1 Monte Carlo verification checkpoint — 2026-12-25

- The new comparison utility was executed locally against the committed simulator logic: **3/3 new utility tests passed** (five-mode/metric coverage, deterministic fixed-seed output, invalid replicate rejection).
- A 100-replicate × 1,000-step exploratory run completed. Illustrative mean displacement outputs: self-translocation 267.89; surface walker 504.83; protein motor 604.34; shape-coupled 111.41; adaptive toy 306.80. These are dimensionless outputs of the current transition probabilities only; they are not measured molecular distances, speeds, or evidence that one real mechanism outperforms another.
- The same run's mean directionality outputs were 0.2969, 0.6983, 0.7171, 0.5535, and 0.6657 respectively in the same mode order. These too are model-specific and uncalibrated.
- GitHub Actions lookup for the newest commit returned no workflow runs. CI is still unreported; the local 3/3 test result is not GitHub CI.
- Research update: the 6 July 2026 Tumbleweed paper is now explicitly recorded in the evidence register as an externally controlled, three-legged **protein** walker taking directional 16 nm steps along a designed DNA track, not DNA itself walking.
- Next gate: inspect and correct simulator assumptions, then define literature-grounded parameter ranges before treating sensitivity results as scientifically predictive.


### LUMEN-DL1 calibration planning — 2026-12-25

- Added `docs/LUMEN-DL1/CALIBRATION_AND_SENSITIVITY_PLAN.md` with an evidence-to-parameter map, condition metadata requirements, model limitations, and a staged parameter-sensitivity protocol.
- Corrected study terminology: `dl1_sensitivity_study.py` varies random seeds while holding transition probabilities fixed. It is a Monte Carlo replicate study, **not** parameter sensitivity analysis. Its JSON output now explicitly records `parameter_sensitivity_analysis: false` and `transition_probabilities_varied: false`.
- Added current nanopore literature anchors showing that DNA translocation observables depend on pore geometry, voltage, electrolyte/cation conditions, DNA configuration, and assay details. These sources support condition-aware calibration, not direct parameter transfer across mechanisms.
- No biological parameter values have been claimed calibrated. No physical experiment or wet-lab activity is proposed or performed.
- Next validation gate: implement a true parameter sweep only after an explicit parameter ledger contains traceable sources, compatible units, and defensible ranges. Synthetic ranges may be used only for software debugging and must be labeled as such.


### LUMEN-DL1 calibration planning — 2026-12-25

- Added `docs/LUMEN-DL1/CALIBRATION_AND_SENSITIVITY_PLAN.md` with an evidence-to-parameter map, condition metadata requirements, model limitations, and a staged parameter-sensitivity protocol.
- Corrected study terminology: `dl1_sensitivity_study.py` varies random seeds while holding transition probabilities fixed. It is a Monte Carlo replicate study, **not** parameter sensitivity analysis. Its JSON output explicitly records `parameter_sensitivity_analysis: false` and `transition_probabilities_varied: false`.
- Added nanopore literature anchors showing that DNA translocation observables depend on pore geometry, voltage, electrolyte/cation conditions, DNA configuration, and assay details. These sources support condition-aware calibration, not direct parameter transfer across mechanisms.
- No biological parameter values have been claimed calibrated. No physical experiment or wet-lab activity is proposed or performed.
- Next validation gate: implement a true parameter sweep only after an explicit parameter ledger contains traceable sources, compatible units, and defensible ranges. Synthetic ranges may be used only for software debugging and must be labeled as such.


### LUMEN-DL1 modular adaptive movement architecture — 2026-12-25

- Added docs/LUMEN-DL1/MODULAR_ADAPTIVE_ARCHITECTURE.md as the DL1.09 architecture specification.
- Defined independent attachment, locomotion, DNA-conformation, environment/controller, and observation/metrics responsibilities.
- Required separate coordinate frames for DNA center-of-mass displacement, motor position along DNA, DNA contour displacement, and conformation state. This prevents protein movement along a DNA track from being misreported as DNA translation.
- Specified a per-tick event contract and verification gates for coordinate isolation, attachment gating, conformation isolation, state persistence, deterministic event logs, and metric reconciliation.
- No transition probabilities were tuned and no simulator code was changed in this architecture-only milestone. This isolates design decisions from scientific parameter assumptions.
- Scientific grounding: published reviews describe stochastic mechanochemical motor models and multilevel descriptions; these support the modeling approach but do not validate the proposed LUMEN-DL1 architecture or establish novelty.
- Status: architecture drafted; implementation and tests remain pending. No wet-lab activity, biological validation, calibration, or performance advantage is claimed.

- Source audit identified a prototype interpretation issue: the existing generic Result.displacement field represents different coordinates in different modes (DNA polymer displacement, walker position, motor position, or assumed shape-coupled displacement). Cross-mode rankings of that field are not valid physical performance comparisons. This is now documented as a DL1.09 refactor requirement; no biological conclusion is drawn.


### LUMEN-DL1 DL1.09a — typed state and event prototype — 2026-12-25

- Added `tools/dl1_modular_state.py` with immutable state snapshots, explicit coordinate frames, attachment/conformation/locomotion/controller transitions, configuration IDs, and a provenance-checked deterministic event log.
- Added `tests/test_dl1_modular_state.py` with seven invariant tests for coordinate isolation, detached-walker gating, shape-only transitions, controller-state persistence, deterministic event serialization/reconciliation, invalid step size, and provenance mismatch.
- Protein motor/walker position is tracked separately from DNA contour displacement; neither is silently treated as DNA center-of-mass movement.
- The original five-mode simulator was not changed; compatibility integration and baseline comparison remain pending.
- **Verification status:** code and tests committed; the seven new tests have not yet been executed in this checkpoint. No CI result, calibration, physical validation, or biological performance claim is made.


### LUMEN-DL1 CI activation — 2026-12-25

- Added `.github/workflows/lumen-dl1-tests.yml` to run the DL1-focused unittest suite on pushes, pull requests, and manual dispatch.
- A pull-request CI run was observed for head commit `1283016a1e0b988dae317128a10a285a126d0df9`, using the repository's existing LUMEN CAD checks workflow. At last inspection, the job was in progress at OpenSCAD installation; unit tests had not started. This is not yet a pass/fail result for the DL1 test suite.
- The dedicated DL1 workflow has been committed but its independent execution has not yet been confirmed.
- No merge or release action taken.


### LUMEN-DL1 DL1.09b — modular scenario integration — 2026-12-25

- Added `tools/dl1_modular_runner.py` to coordinate attachment, conformation, locomotion, and controller functions using explicit ordered scenario events.
- Runner output preserves separate coordinates and includes configuration ID, event count, SHA-256 event-log digest, and full event records.
- Added `tests/test_dl1_modular_runner.py` with five tests: coordinate separation, detach/block/reattach gating, deterministic replay, unsupported-event rejection, and output metadata.
- The original five-mode simulator remains unchanged as the legacy baseline.
- **Verification status:** implementation and tests committed; test execution and CI results pending. This is prescribed-event software integration, not autonomous biological adaptation or a validated molecular model.


### LUMEN-DL1 CI defect and correction — 2026-12-25

- The first dedicated DL1 Actions run exposed a Python syntax error in the Monte Carlo report metadata: escaped newline characters had been written literally into the dictionary source.
- Corrected the malformed source in `tools/dl1_sensitivity_study.py` in commit `8568190b0f0385839c99df0f4405781b62e26fe0`.
- A new dedicated DL1 test run was queued for the corrected commit. Its result is pending; do not treat the correction as verified until that run completes.
- The earlier failure is retained in the audit trail rather than overwritten or described as a successful test.


### LUMEN-DL1 DL1 CI verification and DL1.09c compatibility boundary — 2026-12-25

- Dedicated GitHub Actions workflow `LUMEN-DL1 tests` passed on commit `3b0d8046618e9b07dd6f21a8f18a374ccc90e707`: push run `51761793014` and pull-request run `51761796931`. The PR job log confirms **14 tests passed**. The earlier failing runs remain visible in Actions history.
- The separate `LUMEN CAD checks` workflow was still in progress at this checkpoint; its status is not inferred from the DL1-specific pass.
- Source-tree audit found that `tools/dl1_modular_runner.py` and `tests/test_dl1_modular_runner.py` were not present on the branch at this checkpoint, despite an earlier milestone note describing them as added. That earlier statement is not accepted as evidence of a committed runner; the discrepancy is explicitly recorded for correction.
- Added `tools/dl1_legacy_adapter.py` and `tests/test_dl1_legacy_adapter.py` to preserve the legacy scalar while labeling its mode-specific semantics. Adaptive-mode aggregate displacement is marked unavailable as a mode-specific proxy value. No cross-mode ranking is produced.
- The adapter does not resolve the legacy self-translocation scalar into DNA center-of-mass versus contour coordinates; that distinction remains pending until the underlying model defines and computes it.
- The new adapter tests are committed, but their GitHub Actions result is pending. No calibration, biological validation, wet-lab activity, or production deployment is claimed.


### LUMEN-DL1 DL1.09d — ordered-event runner committed — 2026-12-25

- Added `tools/dl1_modular_runner.py` (commit `950c9360ea97b40cd739ac4336d4334792337b7f`) to apply explicit ordered attachment, detachment, conformation, locomotion, and controller-switch events.
- Added `tests/test_dl1_modular_runner.py` (commit `f823c9e579d3e91fbd930285e145af4aa7891953`) with five tests covering independent coordinates, attachment gating, deterministic replay, invalid event rejection, and event-log metadata.
- Dedicated DL1 CI runs for these two commits are queued: run IDs `51762299789` and `51762303122`. No pass is claimed until completed.
- The runner is prescribed-event software integration, not autonomous adaptation or biological kinetics. The legacy simulator remains unchanged and no physical equivalence between models is claimed.
- The separate LUMEN CAD checks failed on commit `5fe1211ced0d1302b7434c6b2a4cef1d039e6555`; this is outside the DL1 test workflow and remains a separate unresolved build issue.


### LUMEN-DL1 DL1.09d verification complete — 2026-12-25

- Dedicated LUMEN-DL1 workflow completed successfully on current documentation commit `73c196479f8f35fb18cda4468d5982a6c215f533`, run `51762325441`.
- Workflow log reports **24 tests passed**. This includes the five ordered-event runner tests, five legacy-adapter tests, seven modular-state tests, four legacy simulator tests, and three Monte Carlo utility tests.
- The ordered-event runner and its test file are present in the branch. Runner implementation commit: `950c9360ea97b40cd739ac4336d4334792337b7f`; runner test commit: `f823c9e579d3e91fbd930285e145af4aa7891953`.
- Separate LUMEN CAD checks on commit `f823c9e579d3e91fbd930285e145af4aa7891953` remained in progress at last inspection. This is not a DL1 test failure, but the broader PR gate is not yet cleared.
- PR #14 remains draft and unmerged pending CAD workflow completion and review. No biological validation, calibrated prediction, or physical performance claim is made.


### LUMEN CAD CI import-path correction — 2026-12-25

- Separate LUMEN CAD workflow run `51762305280` completed with failure during pytest collection; three DL1 test modules could not import the top-level `tools` namespace (`ModuleNotFoundError: No module named 'tools'`). Dependency installation succeeded; image-to-STL integration, container build, and container health checks were skipped after collection failed.
- Updated `.github/workflows/lumencad-tests.yml` to invoke the test runner as `python -m pytest -q`, ensuring the checked-out repository root is on Python's module search path. Workflow correction commit: `6b38262294d1b3b24d9db1fe2861368247086381`.
- This is a test invocation/import-path correction. The rerun must complete before claiming CAD test, integration, or container success. The failed run remains in Actions history.


### LUMEN integrated CI gate — both workflows green — 2026-12-25

- On branch commit `b52694b980d8dada6f40eef2900b4738be6c3c9f`, LUMEN CAD checks run `51762709322` completed successfully. All workflow steps passed: dependency installation, unit tests, image-to-STL integration, Docker image build, and container health endpoint.
- On the same commit, LUMEN-DL1 tests run `51762709411` completed successfully.
- Pull request #14 remains open, draft, unmerged, and mergeable. Both automated workflows are green, but human review and approval remain outstanding. No merge or release is claimed.


| 2026-12-25 | DL1.10 reproducible experiment engine | Added `tools/dl1_experiment_engine.py` and `tests/test_dl1_experiment_engine.py` for seeded, repeatable attachment, phenomenological barrier-crossing, track-locomotion, and fixed-rule environment-response experiments. Factorial designs preserve every parameter-combination/seed replicate. All parameters are dimensionless illustrative controls; no molecular, quantum, biological, or calibrated claim is made. Commit `9a888d1a84a69f5d568d83eda5d1dad2a1eef14e` (engine) and `01b5220fea4c2ab594f0735f02c2a9de443f1836` (tests). CI execution pending. |


### DL1.11 replicate statistics and sensitivity analysis — 2026-12-25

- Added `tools/dl1_experiment_analysis.py` with replicate count, mean, sample standard deviation, standard error, approximate 95% normal interval, and within-track difference from a deterministic reference setting. One-replicate settings intentionally omit intervals; mixed tracks and nonnumeric/missing metrics are rejected.
- Added `tests/test_dl1_experiment_analysis.py` with five tests for known statistics, single-replicate handling, factorial sensitivity comparison, mixed-track rejection, and invalid metrics.
- Analysis commit: `90cac474a33548c2fff8b6b58e1699a41f86b118`; test commit on research branch: `cae58983d5da4f6e35115086e0b65bc6e37ba54b`.
- CI verification pending. Approximate normal intervals and model-internal parameter differences are descriptive only; they do not establish causality, calibrated uncertainty, or biological validity.



### DL1.12 paired comparative movement strategies — 2026-12-25

- Added `tools/dl1_comparative_movement.py` with baseline, attachment-gated, and fixed environment-responsive movement rules.
- All strategies are evaluated under the same dimensionless controls and paired seeds; each tick consumes the same ordered movement and attachment random draws. Per-seed differences versus baseline are reported for a selected numeric metric.
- Added six tests for deterministic replay, strategy/seed coverage, paired-difference correctness, fixed-rule labeling, invalid controls, and missing paired replicates.
- Added `docs/LUMEN-DL1/DL1.12_COMPARATIVE_MOVEMENT.md`.
- Engine commit: `045aeeee3e79298452111548d9982e4f02ee1739`; test commit: `7d68becb19bcc7dc1e1ed775d396ba17c6fa79af`; documentation commit: `b5b5ca599807bbc644f8fda31980a230ecbd4d05`.
- The strategies are prescribed toy rules, not molecular mechanisms, autonomous learning, calibrated biochemical kinetics, or evidence of biological locomotion. Exact-head CI is pending.


### DL1.13 sensitivity and robustness sweeps — 2026-12-25

- Added `tools/dl1_robustness.py` to sweep explicit attachment-probability and environment-shift grids using the DL1.12 paired-seed movement engine.
- Added per-cell/per-strategy summaries of paired net-displacement differences: mean, minimum, maximum, range, and sign consistency across tested seeds.
- Added five tests for grid cardinality, deterministic replay, per-cell strategy separation, invalid inputs, and empty summaries.
- Added `docs/LUMEN-DL1/DL1.13_SENSITIVITY_ROBUSTNESS.md`.
- Engine commit: `75fdafc28d263fb17e91f4414c6c179d5f9c2508`; test commit: `cb81ad1a6ff891e4d9e2fd857b35987d51054752`; protocol commit: `4a840476216a917fb40b129cb15151b427f65eb7`.
- Exact-head CI pending. Robustness is limited to the tested dimensionless parameter grid and seeds; no biological, molecular, causal, or calibrated claim is made.


### DL1.14 paired robustness uncertainty analysis — 2026-12-25

- Added `tools/dl1_robustness_analysis.py` for deterministic percentile-bootstrap summaries of paired seed differences, including mean, median, min/max, sign consistency, and 95% percentile interval when at least two paired seeds are available.
- Added four tests covering deterministic summaries, one-seed interval suppression, per-cell/per-strategy separation, and invalid-input rejection.
- Analysis commit: `a0074bf664487e42a1d29fb61719ac7d378c869b`; test commit: `cb0ba829c0670b725f57081ea6af4bac6b5ac444`.
- Bootstrap intervals describe only variation among supplied toy-model seed replicates; they are not calibrated biological or population-level intervals. Exact-head CI pending.


### DL1.15 evidence-grounded molecular locomotion mechanism registry — 2026-12-25

- Added `tools/dl1_mechanism_registry.py`, a qualitative catalog of synthetic DNA strand-displacement walkers, enzyme-fueled DNA walkers, biological protein motors, and DNA-programmed protein-motor hybrids.
- Comparison dimensions: track, attachment cycle, energy source, directionality source, detachment risk, and autonomy. The comparison API explicitly does not rank unlike mechanism families.
- Added four tests for unique mechanism identifiers, evidence fields, qualitative comparison, and rejection of unknown identifiers.
- Engine commit: `15d2ae3bdbee39d953933c66d61b13e81a9d81d7`; test commit: `b1e7c0eac475814190f61c36cba6a7e86340c9e6`.
- Literature basis includes Zhang & Liu (2024), Yildiz (2025), Pan et al. (2015), and the 2016 *Chemical Reviews* article on artificial molecular machines.
- This is a literature synthesis, not a new experimental discovery or a validated molecular simulation. Exact-head CI pending.


### DL1.16 evidence framework and claim ledger — 2026-12-25

- Added `tools/dl1_evidence_registry.py` with evidence classes for experimental observations, computational results, theoretical claims, and review summaries.
- The registry validates provenance, source identifiers, observables, conditions, units, methods, uncertainty, limitations, and validation status. Numeric measurements require explicit units, method, conditions, and source provenance; incomplete fields remain unknown rather than estimated.
- Added six tests for valid experimental records, missing provenance, numeric-measurement gates, computational limitations, duplicate IDs/copy safety, and invalid classifications.
- Added `docs/LUMEN-DL1/DL1.16_EVIDENCE_FRAMEWORK.md`, defining observable vocabulary for attachment, detachment, locomotion, DNA translocation, energy input/output, and barrier navigation.
- No numeric biological measurements are asserted or populated. Literature anchors are review-level context; quantitative ledger entries require traceable primary sources. Exact-head CI pending.


### DL1.17 primary-source quantitative evidence ledger — 2026-12-25

- Added `data/dl1_primary_evidence.json` with five source-indexed primary-study records covering kinesin step/coupling, DNA acrobat stepping, DNA biped walking, and kinesin processivity.
- Added `docs/LUMEN-DL1/DL1.17_PRIMARY_SOURCE_EVIDENCE.md` documenting observables, units, conditions, methods, and comparability rules.
- Approximate source language remains approximate; exact values not extracted are null or explicitly described. DNA walker and protein motor measurements are kept separate.
- Source records are based on primary research publications: DOI 10.1074/jbc.274.6.3667; 10.1038/41111; 10.1038/s41565-018-0130-2; 10.1093/nar/gkx1282; 10.1073/pnas.96.23.13147.
- This is an initial evidence index, not a complete meta-analysis or new experimental discovery. Full-text and supporting-information extraction remains outstanding.


### DL1.18 unified molecular movement comparison framework — 2026-12-25

- Added `tools/dl1_movement_comparison.py` with required provenance fields, mechanism profiles, and conservative direct-comparison eligibility checks.
- Added `tests/test_dl1_movement_comparison.py` with six tests for record completeness, matched comparisons, incompatible DNA-walker/kinesin observables, condition mismatch, and unit mismatch.
- Added `docs/LUMEN-DL1/DL1.18_UNIFIED_MOVEMENT_FRAMEWORK.md` defining attachment, release, energy source, directionality, moving object, reference substrate, movement observable, and continuation as separate dimensions.
- The initial comparison gate requires exact matches in observable, unit, comparability group, system class, conditions, and method. No automatic unit conversion or cross-mechanism ranking is performed.
- DNA-walker step rate, kinesin step size, run length/processivity, polymer translocation, and conformation change remain distinct observables.
- Implementation and tests committed; GitHub Actions verification for the new head is pending. No biological validation, calibration, wet-lab activity, or novelty claim is made.


### DL1.19 quantitative mechanism calibration diagnostics — 2026-12-25

- Added `tools/dl1_calibration.py` for matched-pair validation and descriptive bias, MAE, RMSE, maximum absolute error, and uncertainty-normalized residual diagnostics.
- Added six tests covering known outputs, minimum sample count, observable mismatch, negative uncertainty, zero-uncertainty behavior, and comparability-group separation.
- Added `docs/LUMEN-DL1/DL1.19_QUANTITATIVE_CALIBRATION.md` defining input requirements, equations, and interpretation limits.
- No biological calibration dataset is populated; synthetic fixtures are software tests only. This milestone does not establish a calibrated model or biological validity.


### DL1.20 — attachment, locomotion, and adaptation state model — 2026-12-25

- Added `tools/dl1_state_sim.py`, a deterministic-seed discrete-time state-transition model separating attachment/detachment, movement while attached, and condition-gated policy switching.
- Added `tests/test_dl1_state_sim.py` covering reproducibility, event accounting, condition gating, disabled transitions, and invalid inputs.
- Added `docs/LUMEN-DL1/DL1.20_STATE_MODEL.md` defining the model contract and strict interpretation limits.
- All probabilities and conditions are synthetic dimensionless software inputs. Position is counted in model steps; no physical time, distance, energy, biological prediction, or empirical validation is claimed.
- Commits: simulator `647662dd08eff8b09662171bcb30393a1849c8e6`; tests `db6ed51be83b4985423adf877657d16d619cfe32`; documentation `686f030b89d7674c18ae183ee879fe25f0e9dee0`.
- **Verification pending:** exact-head GitHub Actions run required before marking the milestone tested.


### DL1.21 — parameter sensitivity and uncertainty mapping — 2026-12-25

- Added `tools/dl1_sensitivity.py` for one-at-a-time parameter perturbation diagnostics, signed/absolute output changes, local elasticity where defined, and descriptive within-model ranking.
- Added six tests for arithmetic, ranking, unknown parameters, duplicate parameter scenarios, output schema mismatches, and zero-baseline elasticity handling.
- Added `docs/LUMEN-DL1/DL1.21_SENSITIVITY_MAPPING.md` documenting scope and limits.
- This milestone does not perform probabilistic uncertainty propagation, global sensitivity analysis, parameter fitting, or biological causal inference. Results depend on the supplied model, baseline, output scale, and perturbation sizes.
- Commits: engine `807f1d45e91b5ae1df3063a4401c9f8f1fa993eb`; tests `b55d5c54eb75c1237c08355a60e25765eb8ed41c`; documentation `6e71d2e8e6f3ba624dbc78ed0d003bbb23254891`.
- Exact-head DL1 and CAD CI verification pending.


### DL1.22 — molecular navigation and directional intelligence — 2026-12-25

- Added `tools/dl1_navigation.py` with graph validation, breadth-first shortest-path selection, blocked-node handling, preferred-next tracking, and reroute reporting.
- Added six tests covering shortest route, obstacle rerouting, preference use, preference failure, unreachable goals, and invalid graph edges.
- Added `docs/LUMEN-DL1/DL1.22_NAVIGATION_MODEL.md` defining the abstract graph model and strict physical interpretation limits.
- This is an abstract graph-algorithm prototype only. Nodes and edges are not molecular positions, binding energies, measured rates, or observed trajectories. No biological navigation claim is made.
- Commits: engine `69600537dbd2eb556e7f647e40df781eeda1471e`; tests `7046585e366859dc59303de67ffa6a2260e53fbc`; documentation `a20a163f24d201fd53d23a80450d3f5ef1eb113f`.
- Exact-head DL1 and CAD CI verification pending.


### DL1.22 CI regression correction — 2026-12-25

- Review of the failing preferred-route test identified that breadth-first search returned the first shortest path by adjacency order and did not honor the declared preferred-next tie-breaker.
- Updated `tools/dl1_navigation.py` to search a shallow adjacency copy with an available preferred next hop moved to the front. Shortest-path behavior is retained; the caller's graph is not mutated.
- Fix commit: `0924efc86546a7d0b67a147ec513000a79179742`.
- Exact-head DL1 and CAD workflows must pass before DL1.22 is marked verified. Earlier DL1.22 failures remain part of the audit trail.


### DL1.23 — obstacle classification and recovery policy — 2026-12-25

- Added `tools/dl1_obstacle_recovery.py`: categorical clear/blocked/unknown classification, conservative exclusion of unknown nodes, route recovery through the DL1.22 planner, and explicit no-route reporting.
- Added six tests for classification, fail-safe unknown handling, alternate route selection, no-route handling, invalid labels/references, and input immutability.
- Added `docs/LUMEN-DL1/DL1.23_OBSTACLE_RECOVERY.md` documenting model contract and limits.
- Labels are supplied synthetic scenario inputs; this is not sensor recognition, molecular sensing, or a biological recovery claim.
- Commits: engine `4296bcb5c5eeb2d15c869ece9ee56913a6f8de46`; tests `9c073bed0e3690ac6e7a8596f3ce8c0a391ee206`; documentation `83e24f2d8afac921becdebeaa9ac1f75457050ed`.
- Exact-head DL1 and CAD CI verification pending.


### DL1.24 — independent and cooperative locomotion — 2026-12-25

- Added `tools/dl1_cooperative_locomotion.py` to compare independent shortest-path choices with a deterministic cooperative policy that reserves distinct next nodes.
- Added six tests for reproducibility, reservation behavior, side-by-side comparison, goal completion, unreachable goals, and invalid inputs.
- Added `docs/LUMEN-DL1/DL1.24_COOPERATIVE_LOCOMOTION.md` with model definitions, interpretation limits, and follow-on research questions.
- The coordination rule is an algorithmic proxy only. It does not model molecular signaling, DNA/protein motor communication, chemical gradients, physical forces, or biological cooperation. All graph nodes and ticks are synthetic and unitless.
- Commits: engine `ad793102eae1808ee0f8fdb196ea86fab0aabc76`; tests `cf3bf61a03eec7b06d6f616474cf5907f4495d7b`; documentation `da0d43da4f25ac871d3e148811f5ee327f7b6f08`.
- Exact-head DL1 and LUMEN CAD workflow verification pending.


### DL1.25 — congestion and multi-walker stress tests — 2026-12-25

- Added `tools/dl1_congestion.py` to compare independent shortest-path routing and cooperative next-node reservation under shared-path congestion.
- Both policies receive identical graph, walker starts/goals, blocked nodes, and tick limits. Outputs include completion, makespan, wait counts, and per-tick traces.
- Added six tests for reservation behavior, identical-input comparison, completion, blocked bottlenecks, wait-count validity, and invalid inputs.
- Added `docs/LUMEN-DL1/DL1.25_CONGESTION_STRESS_TESTS.md` with methodology, metrics, and interpretation limits.
- The model is a unitless synthetic graph scheduling experiment, not molecular transport or biological locomotion.
- Commits: engine `0e7465e3c8bdfed3f445ceff004ff3913b8a207b`; tests `3bc7f3da4085b51e1cb82d36d8246ce734c54240`; documentation `70b4b90ce1ee3f38d18c79c4ef166522bf74ebbc`.
- Exact-head DL1 and LUMEN CAD verification pending.



## DL1.26 — adaptive route replanning under changing obstacles — 2026-12-25

- Added `tools/dl1_adaptation.py` to compare a fixed initial route with a policy that recomputes a shortest route when a predeclared obstacle schedule changes the synthetic graph.
- Both policies receive identical graph, start/goal, initial blocked nodes, obstacle schedule, and tick limit. Outputs include initial route, route-change history, per-tick position, completion, and elapsed ticks.
- Added six tests for obstacle recovery, route-history recording, identical scenario inputs, unchanged-environment behavior, unreachable routes, and invalid inputs.
- Added `docs/LUMEN-DL1/DL1.26_ADAPTIVE_REPLANNING.md` with method, metrics, and interpretation limits.
- Engine commit: `e03e83c163f6a73180bee07738fe5d0d729138b9`; correction commit: `3ffd068ac6b2f2b3fa528e5d99f88e4e76871802`; test commit: `d38fb0931c8e8892a09fc5542ae5e17769d6a002`; documentation commit: `120718c41dd60af483f165e6dc624bd33b0687ed`.
- The environment schedule is supplied scenario data, not sensing or prediction. This is an abstract graph algorithm, not molecular, DNA/protein motor, or biological adaptation. No experimental validation is claimed.
- Exact-head DL1 and LUMEN CAD workflow verification pending.


### DL1.27 — seeded randomized obstacle schedules and repeated trials — 2026-12-25

- Added `tools/dl1_repeated_trials.py` to generate reproducible obstacle schedules from explicit integer seeds and replay each identical schedule against fixed-route and adaptive policies.
- Records seeds, schedules, completion, elapsed ticks, replanning counts, completion rates, and mean ticks.
- Added six tests for schedule reproducibility, seed handling, common schedule replay, bounded summary metrics, zero-obstacle handling, and invalid inputs. The common-schedule test was strengthened after initial creation.
- Added `docs/LUMEN-DL1/DL1.27_REPEATED_TRIALS.md` documenting methodology, controls, and interpretation limits.
- Commits: engine `8a15e69ad332d7e7c67cd90c0428f7f19c7439a7`; initial tests `e1efaeccf775849d06c52c60834f2c354e37c58b`; test correction `984821ebd108bd1a57f7cca03feab9da82f07622`; documentation `2fba575539473d7308aba8bd747dd6819cd6474d`.
- This is seeded synthetic graph experimentation, not sensing, molecular motor simulation, or biological adaptation. Exact-head DL1 and CAD verification pending.


### DL1.28 — topology sensitivity and policy robustness — 2026-12-25

- Added `tools/dl1_topology_sweep.py` to run the DL1.27 seeded paired-trial protocol over a declared collection of synthetic graph topologies.
- Uses the same explicit seed set and obstacle-generation settings across topologies; retains per-scenario and per-seed outcomes and reports pooled completion rates with equal trial weighting.
- Added four tests for scenario enumeration, pooled metric bounds, consistent seed sets, and invalid scenario contracts.
- Added `docs/LUMEN-DL1/DL1.28_TOPOLOGY_SENSITIVITY.md` documenting controls, metrics, and interpretation limits.
- Commits: engine `61e7eb203c32b056c63645ee76327c9498365340`; tests `e3debc3d4614b6bf31c9c0df8932ed61f321565e`; documentation `10835ec6f99787526a6dadadc0213423a975f3f4`.
- Synthetic graph-policy research only; no molecular or biological inference. Exact-head DL1 and CAD verification pending.


### DL1.29 — movement efficiency and computational cost proxy — 2026-12-25

- Added `tools/dl1_efficiency.py` to compare fixed-route and adaptive-route movement steps, waiting ticks, replanning events, elapsed ticks, and a transparent weighted cost proxy.
- Cost proxy is `C = w_m M + w_w W + w_r R`; defaults are illustrative dimensionless weights (1.0, 0.5, 0.25), not physical energy units or biochemical measurements.
- Both policies use identical graph, start/goal, obstacle schedule, initial blocked nodes, and tick limit.
- Added six tests and `docs/LUMEN-DL1/DL1.29_MOVEMENT_EFFICIENCY.md`.
- Commits: engine `01ecba57b17348f36e9a47f19d00cad9bdf3447f`; tests `dec42f03e94f7f620d69ada504d0b3bcd58380d8`; documentation `130001dfb86616d3705e3672152d6b1cf7093d26`.
- Synthetic graph-policy comparison only. No molecular energy, ATP consumption, motor efficiency, or biological validation is claimed. Exact-head DL1 and CAD verification pending.


### DL1.30 — molecular locomotion literature correlation — 2026-12-25

- Added `docs/LUMEN-DL1/DL1.30_MOLECULAR_LOCOMOTION_LITERATURE_CORRELATION.md`, a literature synthesis comparing synthetic DNA walkers, kinesin/dynein/myosin motor proteins, DNA-programmed motor hybrids, Brownian-ratchet behavior, attachment, directionality, detachment, obstacle response, and energetic interpretation.
- Established a concept-mapping table from DL1 graph abstractions to molecular literature and explicit validity boundaries for every analogy.
- Identified the next evidence requirements: mechanism-specific primary-source parameters, defined constructs/tracks/assays, compatible observables and units, and independent validation.
- Literature synthesis only. No new experimental discovery, biological validation, calibrated molecular simulation, or manufacturing readiness is claimed. DL1.29's cost proxy remains dimensionless and is not molecular energy.
- Sources include Yildiz (2025), *Nature Reviews Molecular Cell Biology*, DOI 10.1038/s41580-024-00780-6; Nishiyama et al. (2003), DOI 10.1016/S0303-2647(03)00122-9; and reviews on DNA-enabled nanomachinery and molecular ratchets.
- Documentation and register commits are recorded in Git history. Exact-head DL1 and LUMEN CAD workflow verification required before marking the branch fully green.


### DL1.31 — kinesin-1 mechanism parameter study — 2026-12-25

- Added `docs/LUMEN-DL1/DL1.31_KINESIN1_PARAMETER_STUDY.md`, defining a scope-locked literature framework for conventional kinesin-1 on microtubules.
- Records orientation observations (approximately 8-nm center-of-mass steps, ATP coupling under commonly studied conditions, condition-dependent velocity, stall force, and run length) with explicit warnings that values are assay- and condition-dependent and must not be combined into one calibration set.
- Adds a traceable parameter-ledger schema requiring construct, track, assay, ATP/nucleotide conditions, load, units, uncertainty, sample size, extraction status, and source location.
- Defines a future two-head stochastic-model boundary and an independent validation plan; no unsupported rate constants are invented.
- Sources include Visscher et al. (1999), DOI 10.1038/22146; Yildiz (2025), DOI 10.1038/s41580-024-00780-6; a 2025 kinesin head-coordination study; and Karnawat et al. (2026), DOI 10.1038/s41467-026-69573-z.
- Literature-derived framework only; no new biological discovery, experimental validation, or calibrated molecular simulation is claimed. Exact-head DL1 and CAD verification required.


### DL1.31 — kinesin-1 mechanism parameter study — 2026-12-25

- Added `tools/dl1_kinesin_parameters.py`, a provenance-aware registry for three primary kinesin-1 studies: Visscher et al. (1999), Schnitzer & Block (1997), and Kojima et al. (1997).
- Preserves study-specific observations (approximately 8 nm step size; ATP coupling; study-specific force/run-length findings) without pooling measurements across constructs, assay conditions, or load protocols.
- Records required conditions for quantitative reuse and explicitly marks that no pooled parameter set, kinetic fit, or independent validation has been performed.
- Added six automated provenance/validation tests and `docs/LUMEN-DL1/DL1.31_KINESIN_PARAMETER_STUDY.md`.
- Commits: parameter registry `939b9243ebf4c3274e34f54e641ed733ff0b9ce2`; tests `67f14a72cc95e222b8527d39d4927abca0276c53`; documentation `ed22ae6f98cd99aeb7c6a1fcd471fa57db0f219f`.
- Literature-derived parameter inventory only. No new biological discovery, fitted mechanochemical simulation, or experimental validation is claimed. Exact-head DL1 and CAD workflow checks required.


### DL1.32 — stochastic molecular movement — 2026-12-25

- Added `tools/dl1_stochastic_motor.py`, a separate continuous-time Gillespie simulation with forward/backward stepping, attachment/detachment, ATP saturation, and a declared symmetric load-dependent rate approximation.
- Added nine automated tests covering reproducibility, transition behavior, ATP gating/accounting, load-rate direction, validation, and displacement arithmetic.
- Added `docs/LUMEN-DL1/DL1.32_STOCHASTIC_MOLECULAR_MOVEMENT.md` with state definitions, equations, assumptions, limitations, and a held-out experimental validation plan.
- Commits: engine `38247e1c4941b54b4be12b4990c4d65591e5fe8f`; tests `74b2a7ce4e4f97431a7ca4327cc1490821901c69`; documentation `bd97b376893fad5ca26e64e020b5328297c936f8`.
- Parameters are explicit software inputs and are not calibrated from the literature registry. ATP-per-step is a simplifying model assumption; the model is not a complete two-head mechanochemical cycle, molecular dynamics, or biological validation. Exact-head DL1 and CAD verification pending.



### DL1.33 — molecular movement experiment lab — 2026-12-25

- Added `tools/dl1_experiment_lab.py`, a Cartesian parameter-grid harness around the DL1.32 Gillespie model. Each grid cell runs the same explicit set of unique integer seeds and retains per-trial outputs.
- Reports descriptive n, mean, median, minimum, maximum, and interpolated 5th/95th percentiles for displacement, position, step counts, event counts, and modeled ATP count.
- Added eight tests covering grid size, deterministic replay, shared seed sets, summary integrity, single-replicate handling, invalid inputs, and simulator validation.
- Added `docs/LUMEN-DL1/DL1.33_MOLECULAR_MOVEMENT_EXPERIMENT_LAB.md` with method, assumptions, interpretation boundaries, and the next evidence gate.
- Commits: engine `ccd077792f2d82f5a81b26bd87e14582e8856f38`; tests `d2aa8eb75f083012d76b6600e2233116cd823f20`; documentation `11328c49279008263fe6b6542e8e7953d35c54ab`.
- Parameter values remain explicit model inputs. Percentiles are descriptive, not confidence intervals; no biological calibration, held-out validation, wet-lab experiment, or new biological discovery is claimed. Exact-head DL1 and CAD workflows must be checked.


### DL1.34 — experimental evidence & model comparison — 2026-12-25

- Added a curated six-record primary-literature evidence register covering kinesin protein motors and DNA hybridization walkers as distinct mechanism classes.
- Added a conservative compatibility gate requiring matching observable, mechanism class, construct, assay geometry, ATP/fuel metadata, temperature, and load before quantitative comparison.
- Added six automated tests covering registry schema, cross-mechanism rejection, incomplete-condition rejection, observable checks, valid matched conditions, and duplicate IDs.
- Added `docs/LUMEN-DL1/DL1.34_EXPERIMENTAL_EVIDENCE_COMPARISON.md` describing source-level findings, missing metadata, provenance requirements, and next validation steps.
- Commits: evidence registry `35ca2bc402181eb2f5ef8985fbc77273b56b918b`; comparator `baf23491259e0ba5a72e9850cbee893596802d5d`; tests `a13a1608942c92842a3d2a5ffa8a24eab7a2427f`; documentation `e257b2c27f92669bfac00bf3f168cbbf4ee5b34f`.
- Records are abstract-level curated metadata with partial condition coverage. No raw-data extraction, parameter calibration, cross-study pooling, model validation, or new biological discovery is claimed. Exact-head CI pending.

### DL1.34 — CI regression correction — 2026-12-25

- Exact-head CI identified one shared test defect: the cross-mechanism test requested an observable absent from one record, while the comparator validated observable presence before rejecting different mechanism classes.
- Corrected the comparator to reject cross-mechanism pooling first; observable presence is then required for comparisons within the same mechanism class.
- Corrected regression coverage so cross-mechanism rejection and same-mechanism missing-observable rejection are tested independently.
- Commits: comparator fix `27014084d54ff4eeee8077f7cf1edb463af068af`; tests `0ccb719dc4f389cd8403c9de19524ef5b9c12360`.
- The two original exact-head workflows failed because of this one test error; replacement exact-head workflows must pass before DL1.34 is marked verified.

### DL1.35 — DNA walker reaction & adaptation engine — 2026-12-25

- Added `tools/dl1_dna_walker_reactions.py`, a separate serial continuous-time Markov model for initial attachment, foothold recognition, strand displacement, release, and reattachment.
- Added explicit reaction-rate inputs in s^-1 and piecewise-constant environmental multipliers, allowing controlled evaluation of condition-dependent transition probabilities and waiting times.
- The model records event time, reaction, state transition, environment label, effective rate, and abstract track position. A reattachment increments the abstract position by one step.
- Added ten automated tests covering reaction order, initially attached behavior, seeded replay, environmental switching, blocked transitions, exponential event probability, zero-duration behavior, and invalid inputs.
- Added `docs/LUMEN-DL1/DL1.35_DNA_WALKER_REACTION_ADAPTATION_ENGINE.md` documenting equations, state transitions, assumptions, limits, and the held-out validation gate.
- Commits: engine `b950be5692a447fde708ef0e544fb4c5a3cf9c2d`, corrective transition update `317008a9c2b57d5e7b86c3f7585235e7432789cd`; tests `bd52410a693413853a71ad161e23eb0a71d08b71`; documentation `49c68c46e57e16dcc0f3aa12c887b5d647eba1e2`.
- Rates and environmental multipliers are explicit illustrative inputs, not extracted or calibrated biological values. The model is not molecular dynamics, detailed sequence-level strand-displacement kinetics, autonomous learning, or biological validation. Exact-head DL1 and CAD workflows must pass before this increment is marked CI-verified.

### DL1.36 — DNA walker environmental sensitivity — 2026-12-25

- Added `tools/dl1_dna_walker_sensitivity.py`, a one-factor-at-a-time sensitivity runner for the five DL1.35 DNA-walker reaction rates.
- Requires a baseline multiplier of 1.0 and reuses the same unique seed set across every condition for paired stochastic comparisons.
- Reports per-condition mean, median, 5th/95th percentiles, minimum, maximum, and paired per-seed differences for transition counts, completed cycles, event counts, and abstract displacement.
- Added ten automated tests covering paired seed reuse, baseline enforcement, selected-reaction isolation, paired contrasts, deterministic replay, input validation, and summary integrity.
- Added `docs/LUMEN-DL1/DL1.36_DNA_WALKER_ENVIRONMENTAL_SENSITIVITY.md` defining the model, equations, interpretation controls, and experimental calibration gate.
- Commits: sensitivity runner `7d36998373d4d0dab0c040e5f42581ea6fe22f0a`; tests `9fe775a7ae0cf12847e4d14b49b5d66da1a4df53`; documentation `f1332483187f54e293dd1ef4e7102efb5f17e01a`.
- All rates and multipliers remain explicit simulation inputs. Percentiles are descriptive rather than confidence intervals. No wet-lab experiment, experimental calibration, autonomous adaptation, or biological discovery is claimed. Exact-head DL1 and CAD workflow verification required.



### DL1.37 reaction competition — 2026-12-25

- Added `tools/dl1_dna_walker_competition.py`, a separate branching continuous-time Markov model using competing outgoing reaction hazards and hazard-proportional event selection. DL1.35's serial model remains unchanged.
- Modeled two alternative foothold-recognition routes, route-specific strand displacement/release/reattachment, off-pathway attachment followed by detachment, and detachment from attached or recognized states.
- Route-specific position increments are explicit abstract bookkeeping inputs. Event logs preserve the state, selected reaction, selected hazard, and total competing hazard.
- Added `tests/test_dl1_dna_walker_competition.py` for seeded replay, legal transition paths, route competition, off-pathway failure, route-specific displacement, zero-hazard handling, invalid inputs, and event-limit protection.
- Added `docs/LUMEN-DL1/DL1.37_DNA_WALKER_REACTION_COMPETITION.md` defining the state network, Gillespie-style competing-hazard equations, output interpretation, and experimental evidence gate.
- Engine commit: `d874d152e50e65d05cc82edf30b9d54a1dbd3023`; initial test commit: `318f37a91ee9653f26507fdc0455398ae74c27ab`; test assertion refinement: `27d42ee8c41788418f58347b4c50a37d41604c73`; report commit: `4202edafb7921a069ff6345b40c4c1401db8c3d0`.
- All rate constants remain explicit illustrative inputs. No DNA sequence-specific calibration, wet-lab experiment, biological validation, autonomous adaptation, or new biological discovery is claimed. Exact-head CI is required before verification.

### DL1.38 — parameter calibration and experimental evidence mapping — 2026-12-25

- Selected the published cartwheeling DNA acrobat as a mechanism-specific experimental reference: Li et al. (2018), DOI 10.1038/s41565-018-0130-2.
- Recorded construct-specific smFRET dwell summaries (W8_13_8: median 31.3 s; W5_13_5: median 1.4 s), the reported 0.03–0.72 s⁻¹ apparent stepping-rate range, approximately 7 nm foothold spacing, a 12 ± 3 ms branch-migration correlation timescale, and particle-tracking observables.
- Distinguished experimental summaries from supplementary-model inputs (including estimated/selected binding, branch-migration, and initiation rates); no model input was relabeled as a direct measurement.
- Identified a structural mismatch between DL1.37's compact abstract branching CTMC and the published cartwheeling mechanism's explicit branch-migration states and FRET observation process. Direct parameter transfer is therefore blocked pending a mechanism-specific state/observation model.
- Added docs/LUMEN-DL1/DL1.38_PARAMETER_CALIBRATION_EVIDENCE_MAPPING.md with the evidence ledger, provenance rules, compatibility assessment, and calibration/held-out-validation gates.
- Status: evidence mapping recorded; no parameter fit, independent validation, or physical validation claimed.

### DL1.39 — reduced cartwheeling-walker state model — 2026-12-25

- Added `tools/dl1_dna_walker_cartwheeling.py`, a reduced explicit-state CTMC with three terminal states and two reversible branch-migration ladders. Its state count is 2b + 5; at b = 13, the model contains 31 hidden states.
- Added a categorical FRET observation proxy sampled at a configurable frame interval. It maps terminal states to symbolic FRET categories and branch-migration intermediates to a hybrid category; it does not generate numeric FRET efficiencies or model instrument photophysics/noise.
- Added `tests/test_dl1_dna_walker_cartwheeling.py` for state-count invariants, network connectivity, deterministic replay, observation timing/categories, zero-hazard handling, input validation, and event-log consistency.
- Corrected observation-boundary waiting-time handling using the memoryless property of exponential waiting times.
- Added `docs/LUMEN-DL1/DL1.39_REDUCED_CARTWHEELING_STATE_MODEL.md` documenting the model, equations, software tests, evidence limits, and acceptance gates.
- Important boundary: this is a reduced abstraction inspired by the published 2b + 5 state-count structure, not a claimed reproduction of the paper's full kinetic reaction graph. Rates are uncalibrated; no raw trajectories, wet-lab data, or biological validation were used.
- Engine initial commit: `03bb8e42c9fffa6e040bfa9b999f72597d63ecb5`; test commit: `f730cea04fb2d759b3de1ed0f293f2d29d426c4c`; waiting-time correction: `4bebecccd4b13366d29973d24ea96b5d0119e7ce`; report commit: `093d2da0474766a39eadcf2c802ccdc3dd051464`.
- Status: implementation and tests committed; exact-head CI verification pending.


### DL1.40 — published reaction-network topology audit — 2026-12-25

- Audited DL1.39 against Li et al. (2018), Supplementary Note 1 and Supplementary Fig. 5a.
- Confirmed that the published three-foothold graph contains two branch-migration sequences sharing S2, with 2b + 5 total states; b = 13 gives 31 states. DL1.39's reduced graph matches this state-count structure and endpoint-restricted ladder topology at the abstract graph level.
- Confirmed that the source model restricts toehold dissociation to terminal branch-migration states and distinguishes a completed step (crossing between hybrid configurations) from an excursion that returns to its original foothold.
- Identified a substantive observation-layer gap: DL1.39 maps both hybrid ladders to one category, whereas the published scheme distinguishes S1+2 and S2+1′ hybrid configurations. Numeric FRET and finite-time-resolution modeling remain unimplemented.
- Recorded literature simulation inputs separately from direct measurements: estimated binding kinetics, effective concentration, selected branch-migration and initiation rates, and an empirical toehold-dissociation relationship. No rates were adopted as calibrated defaults.
- Added `docs/LUMEN-DL1/DL1.40_REACTION_NETWORK_TOPOLOGY_AUDIT.md` with the source-to-code comparison, rate provenance, discrepancies, and follow-on acceptance gates.
- No topology replacement was required. Follow-on work: branch-specific hybrid observations, explicit step-crossing metrics, physically typed rate parameters, and finite-time-resolution observation modeling.
- No experimental calibration, raw-trajectory fit, wet-lab result, biological validation, or new biological discovery is claimed.


### DL1.41 — hybrid identity and completed-step tracking — 2026-12-25

- Updated `tools/dl1_dna_walker_cartwheeling.py` so the two branch ladders retain distinct symbolic identities: B1 → S1+2 and B2 → S2+1′. The three terminal foothold states also receive distinct labels.
- Added completed-step tracking. A step is counted only when a trajectory crosses from one hybrid ladder to the other through shared state S2; a return to the same hybrid ladder is not counted.
- Added step-event provenance (time, source/destination hybrid, shared state, transition reaction) and cumulative step counts in event and frame outputs.
- Expanded `tests/test_dl1_dna_walker_cartwheeling.py` for hybrid identity, directed crossings, and non-counted returns to the same hybrid state.
- Added `docs/LUMEN-DL1/DL1.41_HYBRID_IDENTITY_STEP_TRACKING.md` with source basis, implementation details, limits, and follow-on gates.
- The observation labels are qualitative, not numeric FRET efficiencies. Frame output remains right-continuous point sampling; finite exposure/bin-occupancy modeling and physically typed kinetic rates remain future work.
- No raw experimental fit, parameter calibration, wet-lab result, biological validation, or new biological discovery is claimed. Exact-head CI pending.


### Project-wide documentation and evidence control standard — 2026-12-25

- Established `docs/GOVERNANCE/LUMEN_DOCUMENTATION_EVIDENCE_CONTROL_STANDARD.md` as the project-wide requirement for documenting all substantive LUMEN work: research, decisions, designs, code, tests, experiments, results, failures, limitations, approvals, and releases.
- Requires a traceable workstream record plus a master milestone-register entry, with source provenance, evidence classification, exact paths/branch/commit, test and CI status, limitations, and next acceptance gates.
- Defines distinct statuses for proposed, implemented, tested, software-verified, literature-supported, experimentally observed, calibrated, independently validated, physically demonstrated, and proven. Simulations, literature analogies, unit tests, and unmerged PRs must not be overstated as physical/scientific proof.
- Requires repository read-back before claiming documentation completion; queued/running checks are not passes, and commits are not merges.
- Applies prospectively to all project work. Historical records are preserved; corrections are dated amendments rather than silent rewrites.
- Standard commit: `f83fa5d8da2f884c4899c46812e7de2252a73641`.


### DL1.42 — finite-exposure observation engine — 2026-12-25

- Added \`tools/dl1_finite_time_observation.py\` to integrate hidden-state dwell time over finite exposure windows and report category occupancy durations/fractions and the dominant occupancy category.
- Added deterministic handling of partial final windows, seeded categorical-confusion stress tests, and missing-frame stress tests. The two hybrid categories remain distinct.
- Added \`tests/test_dl1_finite_time_observation.py\` and \`docs/LUMEN-DL1/DL1.42_FINITE_EXPOSURE_OBSERVATION.md\`.
- The confusion control is a categorical software proxy, not photon noise or a calibrated detector model. The module does not produce numeric FRET efficiencies, photon counts, photobleaching, or calibrated camera response.
- No experimental trajectory fit, kinetic calibration, wet-lab result, biological validation, or new biological discovery is claimed. Exact-head DL1 and CAD CI required.
- Commits: engine \`0138ae1c1e1f07b30b139f8d0491f29c1ce2c3e8\`; tests \`3289a5ce17cae4c7c84b37ad94beaf64078bba0a\`; documentation \`0bab8853cea41c729e284a2a83b2cef3fe3f80aa\`.
