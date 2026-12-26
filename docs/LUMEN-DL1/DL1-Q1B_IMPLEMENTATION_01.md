# Q1B Implementation 01 — Coupled proton–vibration wavepacket

This increment implements a dimensionless two-coordinate time-dependent Schrodinger equation reference solver. It is deliberately not described as a DNA or measured proton-transfer model.

## Model
With hbar=1:
i dpsi/dt = [-(1/(2 m_q)) d²/dq² -(1/(2 m_Q)) d²/dQ² + V(q,Q)] psi

V(q,Q)=B(q²-a²)²/(4a⁴) + (m_Q omega_v² Q²)/2 + g q Q.

The proton coordinate q uses a symmetric double-well potential; Q is a harmonic vibrational coordinate; g couples them. All inputs are dimensionless and user-scaled. The initial state is a normalized separable Gaussian centered in the left well. Propagation uses a two-dimensional finite-difference Laplacian, Dirichlet edges and fourth-order Runge-Kutta.

## Outputs
- total probability norm and norm drift;
- integrated probability on q<0 and q>=0;
- full parameter record and actual timestep.

## Verification required
Tests cover norm conservation over a short run, probability partition, coupling metadata, and input validation. Before scientific interpretation, perform systematic grid and timestep convergence, box-size sensitivity, energy conservation checks for the field-free Hamiltonian, and compare against an independent solver.

## Scope limits
No optical field, electronic excited state, solvent bath, Lindblad dephasing, measured potential surface, isotope-specific parameter set, or DNA geometry is included yet. This module does not establish tunneling or coherence in DNA. The next increment should add a sourced proton potential-energy surface, then optical coupling and bath dynamics as separately validated modules.
