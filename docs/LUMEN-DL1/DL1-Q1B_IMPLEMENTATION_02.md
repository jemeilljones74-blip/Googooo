# LUMEN-DL1 Q1B-02 — Coupled Optical / Proton–Vibration Model

**Program owner / originator:** Jemeill Llamar Jones  
**Status:** Implemented research fixture; numerical tests authored, execution/CI status pending.  
**Branch:** `research/lumen-dl1-q1b-proton-photon-coupling`

## Purpose

This increment extends the earlier two-coordinate proton–vibration model with two electronic surfaces and a time-dependent, semiclassical optical drive. It is the first explicit computational bridge between the Q1B optical-drive specification and the nuclear wavepacket model.

## Implemented Hamiltonian

With `hbar = 1`, the two-component wavefunction is `Psi=(psi_g, psi_e)^T` and

\[
i\frac{\partial}{\partial t}
\begin{pmatrix}\psi_g\\\psi_e\end{pmatrix}
=
\begin{pmatrix}
T_q+T_Q+V_g(q,Q) & -\mu E(t)\\
-\mu E(t) & T_q+T_Q+V_e(q,Q)
\end{pmatrix}
\begin{pmatrix}\psi_g\\\psi_e\end{pmatrix}.
\]

The optical field is a Gaussian-envelope carrier:

\[
E(t)=E_0\exp\left[-\frac{(t-t_0)^2}{2\sigma^2}\right]
\cos[\omega_L(t-t_0)+\phi].
\]

The nuclear kinetic operator is

\[
T_q=-\frac{1}{2m_q}\frac{\partial^2}{\partial q^2},
\qquad
T_Q=-\frac{1}{2m_Q}\frac{\partial^2}{\partial Q^2}.
\]

The ground surface retains a double-well proton coordinate and harmonic vibrational coordinate with bilinear coupling. The excited surface is an explicitly analytic shifted toy surface. The optical interaction is off-diagonal in the electronic basis. The implementation uses a full carrier field, not a rotating-wave approximation.

## Outputs

- ground- and excited-surface populations;
- total norm and norm drift;
- left/right proton-coordinate probability;
- pulse field at its center;
- all dimensionless parameters and declared limitations.

## Numerical safeguards

- rejects non-finite parameters and invalid masses/grid sizes;
- rejects an under-resolved carrier when `omega_L * dt > 0.1`;
- uses a bounded finite-difference grid and RK4 propagation;
- includes tests for zero-field population behavior, pulse-driven excited-state population, norm drift, probability partition, invalid carrier resolution, and invalid parameters.

## Interpretation limits

This is a dimensionless toy model. The excited-state potential, dipole, pulse, and nuclear parameters are not fitted to a measured molecule. It does not include solvent, decoherence, temperature, a quantized photon mode, realistic DNA geometry, or experimental observables. It therefore does not establish proton tunneling in DNA, quantum coherence in a DNA walker, or improved locomotion.

The next numerical gates are to execute the tests, verify grid/time-step/box convergence, compare against an independent propagation method, and replace toy surfaces with documented molecular calculations before making molecular claims.

## Ownership and provenance

This implementation is part of the LUMEN-DL1 research program, with Jemeill Llamar Jones identified as program owner and originator. Model-generated test cases are synthetic numerical fixtures, not experimental measurements.
