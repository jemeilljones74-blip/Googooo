# LUMEN-DL1 Modular Adaptive Movement Architecture — DL1.09

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / software architecture proposal  
**Scope:** Computational modeling and literature analysis only. No wet-lab activity or biological validation is claimed.

## 1. Purpose

Separate the current five-mode illustrative simulator into independently testable responsibilities. The architecture must preserve the distinction between (a) DNA polymer displacement, (b) a walker or protein moving along a DNA track, and (c) DNA changing shape without necessarily translating.

This is an architecture specification, not a claim of a new biological mechanism. The modular approach is consistent with established multilevel modeling of molecular machines, where mechanochemical state transitions, movement, and coupled modules are represented at explicitly stated levels of detail (Kolomeisky et al., Physics Reports, 2013; Hwang & Lang, 2009). References are listed below.

## 2. Module boundaries

### A. Attachment module

**Owns:** bound/unbound state, attachment occupancy, detachment and reattachment event counters.

**Does not own:** spatial displacement, DNA conformation, environmental policy.

**Contract:** receives an attachment event proposal and current abstract conditions; returns next attachment state and an event record. It must not directly modify any position coordinate.

### B. Locomotion module

**Owns:** the active mover's coordinate and step outcome for the selected mechanism.

**Coordinate frames must remain separate:**
- dna_center_of_mass: DNA polymer translation.
- motor_track_position: protein or artificial walker position along DNA.
- dna_contour_coordinate: DNA contour movement through a pore or motor.
- shape_state: conformation descriptor; not a position coordinate.

A mode may update only the coordinate it physically represents. For example, a protein motor stepping along DNA updates motor_track_position; it does not automatically imply equal DNA center-of-mass displacement.

### C. Conformation module

**Owns:** abstract DNA shape state and transitions between named conformational classes.

**Does not own:** net translation. A conformation transition may emit a coupling event, but locomotion decides whether a separately defined, justified coupling rule changes a position coordinate.

### D. Environment and controller module

**Owns:** the externally specified scenario and the policy selecting which modules are active.

The first implementation must use transparent, prescribed scenario changes. It must not label these changes as biological adaptation, learning, or autonomous intelligence. Controller decisions and locomotion outcomes are logged separately.

### E. Observation and metrics module

**Owns:** immutable event log and derived outputs. It reads module state; it does not change it.

Required output fields:
- DNA center-of-mass displacement;
- motor position along track;
- DNA contour displacement, when modeled;
- conformation transition count;
- attachment/detachment counts;
- forward/backward/pause counts by mover;
- controller switches;
- run seed and model configuration identifier.

No single aggregate distance-moved field may combine unlike coordinate frames.

## 3. Event contract

Each simulation tick follows this order:

1. Read the current immutable state snapshot.
2. Apply the environment scenario for the tick.
3. Evaluate attachment-state transition.
4. Evaluate conformation-state transition.
5. Evaluate locomotion only if its required attachment/condition gates are satisfied.
6. Apply only explicitly declared coupling events.
7. Record an event row and emit a new state snapshot.
8. Let the controller choose the next tick's active modules.

Events must identify tick, module, event_type, coordinate_frame, delta, prior_state, next_state, seed, and configuration_id. Unused coordinate deltas are zero or null by schema, never silently inferred.

## 4. Mechanism mapping

| Existing mode | Attachment | Locomotion coordinate | Conformation | Interpretation |
|---|---|---|---|---|
| self_translocation | pore/capture state (future explicit model) | DNA center-of-mass or contour coordinate, selected explicitly | polymer shape | externally driven polymer transport abstraction |
| surface_walker | walker foothold state | walker position along track | optional track/DNA state | engineered walker abstraction |
| protein_motor | motor-DNA bound state | motor position along DNA | optional DNA loop/shape state | protein is mover; DNA is track/substrate |
| shape_coupled | optional constraint state | none unless a separate coupling rule is declared | shape state | conformation change is not automatically locomotion |
| adaptive_toy | delegated to active mechanism | delegated coordinate | delegated state | software policy over modules, not biological adaptation |

## 5. Verification gates

Before implementation is considered complete, tests must demonstrate:

1. Coordinate isolation: a protein motor step changes motor position, not DNA center-of-mass position, unless a named coupling rule is enabled.
2. Attachment gating: a detached walker cannot take a track step in the same tick.
3. Conformation isolation: shape-only transitions do not create net translation.
4. State persistence: inactive modules retain state across controller switches.
5. Determinism: identical seed and configuration produce identical event logs.
6. Event accounting: per-tick deltas reconcile exactly with final coordinates and counters.
7. Baseline comparability: each mechanism is compared only on its own defined coordinate and metric.
8. No false calibration: synthetic/default probabilities remain labelled illustrative until traceable, condition-matched evidence is mapped.

## 6. Implementation sequence

- DL1.09a: define typed state and event schemas; no change to transition probabilities.
- DL1.09b: split attachment, locomotion, and conformation state updates behind module interfaces.
- DL1.09c: add coordinate-isolation and event-reconciliation tests.
- DL1.09d: retain the existing five modes as compatibility adapters and compare deterministic outputs against the pre-refactor baseline.
- DL1.09e: only after tests pass, plan a true parameter sensitivity study using a traceable parameter ledger.

Do not tune probabilities during modularization. This isolates software-architecture effects from scientific-parameter changes.

## 7. Scientific grounding and limits

Stochastic molecular-motor models distinguish mechanochemical states, track interactions, and movement; models may operate at multiple levels of detail. The selected abstraction must state which level it represents and what it omits.

- Kolomeisky, A. B. (2013), “Motor proteins and molecular motors: how to operate machines at the nanoscale,” Journal of Physics: Condensed Matter. https://doi.org/10.1088/0953-8984/25/46/463101
- “Stochastic mechano-chemical kinetics of molecular motors: A multidisciplinary enterprise from a physicist’s perspective,” Physics Reports (2013). https://doi.org/10.1016/j.physrep.2013.03.005
- Hwang, W. & Lang, M. J. (2009), “Mechanical Design of Translocating Motor Proteins,” Cell Biochemistry and Biophysics. https://doi.org/10.1007/s12013-009-9049-4

These sources support modeling distinctions and modular treatment; they do not validate the LUMEN-DL1 simulator or the proposed integrated architecture.

## 8. Acceptance status

DL1.09 architecture specification drafted. Implementation, automated tests, calibration, independent review, and biological validation remain outstanding. No performance advantage or novel discovery is claimed.


## 9. Existing prototype audit finding

Source review of tools/dl1_locomotion_sim.py shows that the current Result object exposes one generic displacement field for all modes. Internally, that value represents different things by mode: polymer displacement for self_translocation, walker position for surface_walker, motor position for protein_motor, and an assumed coupled displacement for shape_coupled. These are not interchangeable physical observables.

Therefore, cross-mode ranking by the current generic displacement output is not a valid comparison of molecular performance. Preserve the old field only as a compatibility output during refactoring; add explicitly named coordinate fields and mark non-applicable fields as null. Re-baseline comparisons only after the coordinate-specific outputs and tests are implemented.


## 10. DL1.09a implementation checkpoint

Added `tools/dl1_modular_state.py` with immutable typed state snapshots, typed event records, deterministic configuration identifiers, a provenance-checked event log, and independent transition functions for attachment, locomotion, conformation, and controller switching.

Added `tests/test_dl1_modular_state.py` with seven invariant tests:
- protein motor movement changes motor-track position without changing DNA coordinates;
- detached walkers are blocked;
- shape transitions do not translate coordinates;
- controller switches preserve inactive module state;
- deterministic event serialization and coordinate reconciliation;
- invalid step sizes are rejected;
- event provenance mismatches are rejected.

The DNA mover currently updates a DNA contour coordinate, not center-of-mass translation. The distinction is explicit. This new module is a separate architecture prototype; the original five-mode simulator remains unchanged pending compatibility integration and baseline comparison.

**Status:** implementation committed; tests are authored but have not yet been executed in this checkpoint. No calibration, physical validation, or biological performance claim.


## 11. DL1.09b modular scenario runner

Added `tools/dl1_modular_runner.py`, a deterministic scenario runner that coordinates the existing attachment, conformation, locomotion, and controller functions through an ordered event list. It returns separate state coordinates, a configuration identifier, event count, event-log digest, and event records.

Added `tests/test_dl1_modular_runner.py` with five tests covering mixed coordinate separation, detach/block/reattach behavior, deterministic replay, invalid event rejection, and event-log metadata.

This is prescribed-event software integration. It does not implement autonomous biological adaptation, molecular dynamics, or biochemical kinetics. It does not change the original five-mode simulator. The DNA mover currently records contour displacement only; it does not infer center-of-mass translation.

**Status:** runner and tests committed; execution and CI results pending.


## 11. DL1.09c legacy compatibility boundary

The original five-mode simulator remains the legacy source of results. Its `Result.displacement` scalar has mode-dependent semantics and cannot be ranked across modes. The new `tools/dl1_legacy_adapter.py` preserves the original scalar as `legacy_displacement` while assigning an explicit semantic label:

- `self_translocation`: polymer displacement proxy; the legacy implementation does not resolve center-of-mass versus contour coordinates.
- `surface_walker`: walker track-position proxy.
- `protein_motor`: protein-motor track-position proxy.
- `shape_coupled`: illustrative shape-coupled displacement proxy.
- `adaptive_toy`: mixed aggregate; mode-specific displacement proxy is unavailable and represented as null.

The adapter does not calculate cross-mode rankings. It labels every adapted result as not cross-mode comparable. All values remain dimensionless model proxies, not measured biological quantities. The adapter is a compatibility boundary, not proof that the legacy mechanisms share a common coordinate system.


## DL1.09d — ordered-event modular runner

Added `tools/dl1_modular_runner.py` to apply caller-prescribed attach, detach, shape, movement, and controller-switch events to the typed state primitives. Output includes separate state fields, configuration ID, event count, ordered event records, and SHA-256 event-log digest.

Five tests cover coordinate separation, detached-walker gating, deterministic replay, unsupported-event rejection, and event-log integrity. This runner is a software integration harness; it does not implement stochastic molecular dynamics, autonomous adaptation, or biological prediction. The legacy simulator remains unchanged. The two systems are not treated as physically equivalent.
