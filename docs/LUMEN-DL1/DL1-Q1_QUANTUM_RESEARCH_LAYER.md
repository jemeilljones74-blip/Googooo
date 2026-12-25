# DL1-Q1 — Quantum Molecular Dynamics Research Layer

**Status:** DESIGN SPECIFICATION — not implemented; no quantum simulation results claimed  
**Program owner and originator:** Jemeill Llamar Jones  
**Parent baseline:** LUMEN-DL1 classical stochastic DNA-walker model  
**Development branch:** `research/lumen-dl1-q1-quantum-layer`

## 1. Purpose

DL1-Q1 is a separately versioned research layer for testing narrowly defined quantum-mechanical mechanisms that might affect a molecular transition in a DNA-walker system. It must not replace the established classical continuous-time Markov-chain (CTMC) engine by assumption.

The research question is comparative:

> For a specified molecular subsystem, do quantum-mechanical predictions explain independently measured observations better than a physically typed classical kinetic model, under the same experimental conditions and with comparable parameter discipline?

The existence of quantum mechanics at the molecular scale is not, by itself, evidence that a particular DNA-walker transition exhibits a measurable quantum advantage or long-lived coherence.

## 2. Architecture and separation of concerns

1. **DL1 classical baseline:** retains the existing state graph, event trajectories, typed kinetic inputs, and observation layer.
2. **DL1-Q1 quantum model:** an optional, isolated module for a clearly defined molecular subsystem and explicit quantum assumptions.
3. **Coupling adapter:** maps only documented, physically meaningful quantities between the quantum subsystem and the classical reaction network.
4. **Comparison and validation harness:** evaluates classical and quantum-enabled predictions against the same held-out observations.
5. **Evidence register:** records source, provenance, assumptions, parameter units, uncertainty, code version, and validation status for every result.

No quantum calculation may silently overwrite a classical rate, state identity, or observation result. Every coupled run must record whether it used a classical-only or quantum-enabled pathway.

## 3. Candidate physical mechanisms

Investigate these as separate testable candidates; do not combine them into one unsupported mechanism:

- **Electronic or vibrational state transitions:** only for a molecular subsystem whose relevant states and couplings can be specified from literature or measurement.
- **Tunneling:** only where a defined potential-energy barrier, effective mass, geometry, and temperature-dependent model are available.
- **Coherent dynamics:** only when a measurable coherence observable and a defensible coherence-time model are specified.
- **Decoherence and environmental coupling:** explicitly represent solvent, thermal, and other environmental interactions where the chosen model requires them.
- **Quantum-modified reaction rates:** permitted only through a derived and documented rate expression, with units and limiting behavior checked against the classical baseline.

A candidate mechanism is not an established property of the complete DNA walker. The modeled subsystem, conditions, and observable must be named in every result.

## 4. Mathematical model contract

### 4.1 State space and Hamiltonian

Define a finite basis for the selected subsystem and document what each basis state represents. A Hamiltonian (H) must be Hermitian, with all matrix elements expressed in consistent energy units. Record the origin and uncertainty of every diagonal energy and coupling term.

For a closed-system exploratory calculation:

\[
i\hbar\frac{d}{dt}|\psi(t)\rangle=H|\psi(t)\rangle.
\]

This equation is not a claim that the DNA walker as a whole is an isolated quantum system.

### 4.2 Open-system dynamics

Where environmental interaction matters, use a documented open-system formulation. A candidate Markovian master equation is:

\[
\frac{d\rho}{dt}=-\frac{i}{\hbar}[H,\rho]
+\sum_k\gamma_k\left(L_k\rho L_k^\dagger
-\frac{1}{2}\{L_k^\dagger L_k,\rho\}\right).
\]

Here \(\rho\) is the density matrix, \(L_k\) are explicitly defined collapse operators, and \(\gamma_k\) are non-negative rates with units of inverse time. The validity of the Markovian approximation must be justified for the chosen subsystem and conditions; otherwise the model must state that this approximation is not established.

### 4.3 Tunneling candidate

A tunneling model must declare the barrier profile, coordinate, effective mass, temperature assumptions, and approximation used. It must include dimensional checks and a classical limiting comparison. No tunneling probability or rate may be invented from geometry-free inputs.

### 4.4 Coupling to DL1

The adapter may pass a quantum-derived transition propensity into the classical CTMC only after:
- the transition corresponds to an identified edge in the DL1 reaction graph;
- the derived quantity has the correct units for that edge;
- concentration dependence is handled explicitly;
- the quantum model's assumptions and uncertainty are propagated;
- the adapter's output is tested against the same transition's classical rate representation.

If a mapping is not physically justified, retain the quantum result as a separate observable and do not inject it into the CTMC.

## 5. Numerical and software requirements

The implementation phase must include:

- explicit basis/state definitions and stable state ordering;
- Hermiticity checks for (H);
- density-matrix trace preservation and Hermiticity checks;
- positivity checks within numerical tolerance;
- convergence checks over integration step size and solver tolerances;
- reproducible random seeds for any stochastic sampling;
- unit-aware input validation and rejection of missing physical parameters;
- numerical stability tests for stiff and weak-coupling regimes;
- deterministic reference cases with analytically known outcomes;
- a classical-only mode that runs without quantum dependencies;
- clear separation between model parameters, measured inputs, and fitted parameters.

Every solver must report numerical tolerances and convergence diagnostics. A result that fails invariants or convergence gates must be marked invalid, not silently repaired.

## 6. Classical-versus-quantum evaluation

Both models must receive the same initial conditions, environmental conditions, observation model, and training data. Compare them on held-out observations, not only on fitted data.

Pre-register the primary observable and evaluation metric for each experiment. Depending on the data, candidate metrics may include held-out likelihood, predictive error, calibration, and uncertainty coverage. Information criteria may be supplementary when their assumptions apply. Account for model complexity and parameter count; a more complex quantum model does not win merely by fitting training data more closely.

Required baselines:
1. current classical DL1 model;
2. classical model with physically typed rates and concentrations;
3. quantum subsystem in isolation;
4. coupled quantum-classical model, only if the coupling adapter passes its physical contract.

## 7. Evidence and validation gates

### Gate Q1-A — Literature and mechanism definition
- Identify a primary source for the proposed mechanism in a chemically comparable system.
- Extract experimental conditions, measured observable, uncertainty, and limitations.
- State whether the source directly studies DNA walkers or only an analogous molecular system.
- Do not transfer parameters across systems without justification.

### Gate Q1-B — Mathematical specification
- Publish the basis, Hamiltonian, operators, units, parameter provenance, and assumptions.
- Complete dimensional analysis and limiting-case checks.
- Define the falsifiable prediction before fitting.

### Gate Q1-C — Numerical verification
- Pass mathematical invariants, convergence, reproducibility, and reference-case tests.
- Record software versions and numerical settings.

### Gate Q1-D — Data validation
- Use suitable primary experimental data with provenance and condition matching.
- Separate fitting from held-out validation.
- Compare against the strongest appropriate classical baseline.
- Report uncertainty and negative or inconclusive results.

### Gate Q1-E — Coupled model acceptance
- Enable coupling to DL1 only if Q1-A through Q1-D pass for the selected mechanism and the adapter's units and semantics are verified.
- Preserve the classical pathway and make quantum activation explicit in run metadata.

Passing a software test suite establishes implementation behavior, not physical truth. Literature plausibility establishes motivation, not validation. Only matched experimental validation can support a claim that a specified quantum mechanism improves prediction for the specified system.

## 8. Explicit non-claims

At this design stage:
- no quantum simulator has been implemented;
- no Hamiltonian has been parameterized for the user's DNA walker;
- no superposition, entanglement, tunneling, or coherence effect has been demonstrated in this system;
- no quantum advantage has been established;
- no biological or experimental validation is claimed;
- no existing DL1 classical result is reclassified as quantum.

## 9. Proposed implementation sequence

1. Create a dependency-free interface and typed schema for quantum subsystem definitions.
2. Add unit and invariant validation before selecting a numerical backend.
3. Implement one small reference subsystem with documented parameters and analytic test cases.
4. Add an open-system solver only after the closed-system reference cases pass.
5. Add candidate tunneling or other mechanisms as independent modules, each with its own evidence gate.
6. Build the common classical-versus-quantum evaluation harness.
7. Add a DL1 coupling adapter only after a validated mechanism produces a physically interpretable transition quantity.

**Immediate next deliverable:** Q1-A literature and mechanism review, followed by a parameterized toy/reference model. The toy model is a numerical verification fixture, not a biological representation or discovery.
