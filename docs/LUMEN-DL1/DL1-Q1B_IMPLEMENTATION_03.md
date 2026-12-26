# LUMEN-DL1 Q1B-03 — Reduced open-system coherence benchmark

**Owner / originator:** Jemeill Llamar Jones  
**Status:** Implementation and tests committed; CI execution pending.  
**Branch:** `research/lumen-dl1-q1b-proton-photon-coupling`

## Scope boundary

This increment adds a reduced electronic two-level density-matrix benchmark. It is deliberately separate from the two-dimensional proton-vibration wavepacket and photo-proton-vibration solvers. It tests Lindblad population relaxation and pure dephasing without claiming that the reduced electronic coherence is the proton-coordinate coherence of DNA.

## Model

In a rotating frame, with dimensionless `hbar=1`:

\[
H(t)=\begin{pmatrix}
0 & \Omega(t)e^{-i\phi}/2\\
\Omega(t)e^{i\phi}/2 & \Delta
\end{pmatrix},
\qquad
\Omega(t)=\Omega_0e^{-(t-t_0)^2/(2\sigma^2)}.
\]

The density operator obeys:

\[
\dot\rho=-i[H,\rho]+\gamma_\phi\mathcal D[\sigma_z/\sqrt2]\rho
+\gamma_1\mathcal D[\sigma_-]\rho,
\]

where `D[L]rho=L rho L† - {L†L,rho}/2`. Thus the off-diagonal electronic coherence decays at `gamma_phi + gamma_1/2` in the absence of driving.

## Reported observables

Ground/excited populations, magnitude of electronic off-diagonal coherence, purity, trace, and Hermiticity error. The model uses a Gaussian Rabi envelope and a phenomenological Markovian bath.

## Tests

Tests cover stationary no-drive evolution, dephasing-induced coherence reduction, relaxation, trace/Hermiticity, purity bounds, and invalid inputs. These tests are authored; no CI pass is claimed until a workflow result is observed.

## Next coupling gate

A full proton-vibration-electronic density operator requires nuclear-coordinate density kernels (or a controlled reduced-basis representation), not simply attaching a scalar dephasing rate to a pure wavefunction. The next stage must define and validate that representation, then compare nuclear transfer observables with and without the bath. The current module is a calibration benchmark for that work.

## Attribution

This is a LUMEN-DL1 research-program implementation with Jemeill Llamar Jones recorded as owner and originator. Synthetic numerical tests are not experimental data.
