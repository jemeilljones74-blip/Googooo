# LUMEN-DL1 Q1B — Proton–Photon–Resonance Coupling

**Program owner / originator:** Jemeill Llamar Jones  
**Status:** Research design specification; not an experimentally validated mechanism.  
**Parent:** DL1-Q1 quantum research layer.

## 1. Research objective

Construct a falsifiable, open-quantum-system model that tests whether optical excitation and molecular vibrational resonance alter proton-transfer dynamics, and whether measurable coherence is correlated with any change in transfer probability.

Do not assume that resonance implies long-lived coherence, that coherence necessarily accelerates transfer, or that a result in a model chromophore transfers directly to DNA or a DNA walker.

## 2. Model hierarchy

### Tier A — Proton coordinate on electronic surfaces

Let q be the proton-transfer coordinate along a selected hydrogen bond and R the remaining molecular geometry. Obtain ground- and excited-state potential-energy surfaces from a documented quantum-chemical workflow:

\[
H_{q,e}=\frac{\hat p_q^2}{2m_X}
+V_g(q;R)|g\rangle\langle g|
+V_e(q;R)|e\rangle\langle e|
+W_{ge}(q;R)(|g\rangle\langle e|+|e\rangle\langle g|)
\]

Here X is H or D for isotope comparison. The potentials, couplings, geometries, and uncertainty must be traceable to calculations or measurements. No guessed barrier heights or fitted constants without provenance.

### Tier B — Vibrational coordinate and proton–vibration coupling

For a selected molecular mode Q:

\[
H_v=\frac{\hat P_Q^2}{2M}
+\frac12 M\omega_v^2\hat Q^2
\]

\[
H_{qv}=g_{qv}\hat q\hat Q
\]

This is a first-order local coupling ansatz. Replace it with a calculated multidimensional potential when anharmonicity or mode mixing makes the harmonic approximation inadequate.

### Tier C — Optical drive

For an externally applied, phase-defined pulse, begin with the semiclassical dipole interaction:

\[
H_{\mathrm{drive}}(t)=-\hat{\boldsymbol\mu}\cdot\mathbf E(t)
\]

For a selected electronic transition, define detuning:

\[
\Delta=\omega_L-\omega_{eg}
\]

and the transition Rabi frequency under the chosen field convention:

\[
\Omega_R(t)=\frac{\boldsymbol\mu_{eg}\cdot\mathbf E_0(t)}{\hbar}
\]

A quantized optical mode is a separate optional model tier:

\[
H_{\mathrm{field}}=\hbar\omega_c(\hat a^\dagger\hat a+1/2)
\]

\[
H_{\mathrm{cav}}=\hbar g_c(\hat\sigma_+\hat a+\hat\sigma_-\hat a^\dagger)
\]

Do not include both descriptions for the same field mode. Use the quantized mode only when a cavity or nonclassical-light question is explicitly being studied.

### Tier D — Open-system dynamics

\[
H_S=H_{q,e}+H_v+H_{qv}+H_{\mathrm{drive}}(t)
\]

\[
\dot\rho=-\frac{i}{\hbar}[H_S,\rho]
+\sum_k\gamma_k\left(L_k\rho L_k^\dagger
-\frac12\{L_k^\dagger L_k,\rho\}\right)
\]

The dissipators must be selected from a physical bath model or clearly labelled as phenomenological. Test sensitivity to bath spectral density, temperature, and dephasing assumptions. A Markovian Lindblad model is a baseline, not automatically a valid description of every molecular solvent.

## 3. Required observables

1. **Proton transfer probability**
\[
P_R(t)=\mathrm{Tr}[\rho(t)\Pi_R]
\]
where \(\Pi_R\) projects onto a defined product-side region of the proton coordinate.

2. **Localized-state coherence**
\[
C_{LR}(t)=|\langle L|\rho_q(t)|R\rangle|
\]
Report normalization and basis construction; this quantity is basis-dependent.

3. **Electronic population**
\[
P_e(t)=\mathrm{Tr}[\rho(t)|e\rangle\langle e|]
\]

4. **Vibrational coherence** — report the time-domain oscillatory component and its Fourier spectrum, with windowing and uncertainty stated.

5. **Optical response** — calculate absorption or transient-absorption observables from the dipole response / appropriate correlation functions; do not equate raw population oscillations with a measured optical signal.

6. **Energy accounting** — report absorbed, transferred, and dissipated energy within numerical tolerance.

## 4. Falsifiable comparison matrix

Run matched simulations for:

- no optical drive;
- resonant drive;
- detuned drive on both sides of resonance;
- multiple pulse durations and fluences within the model's valid regime;
- proton H versus deuterium D;
- weak and stronger environmental dephasing;
- vibration–proton coupling enabled versus disabled;
- electronic–proton surface coupling enabled versus disabled.

Primary tests:

- Does resonance change \(P_R(t)\) beyond numerical and parameter uncertainty?
- Does any transfer change track a coherence observable, or can it be explained by altered excited-state population / heating alone?
- Does isotope substitution change the response in the predicted direction and magnitude?
- Does the effect survive plausible solvent-bath and geometry uncertainty?
- Does a simpler classical or incoherent kinetic model explain the same observables equally well?

A quantum-coherence contribution is not established merely by fitting oscillations. The model must outperform appropriate incoherent alternatives on independent observables.

## 5. Innovative design concepts

### Design 1 — Resonance-gated proton-transfer simulator

A parameter-sweep engine over optical detuning, pulse envelope, vibrational frequency, isotope mass, and bath coupling. Outputs transfer probability, coherence diagnostics, spectra, and uncertainty bands. This is the first software deliverable.

### Design 2 — Dual-observable light–proton readout

A simulated pump–probe workflow that predicts both a proton-coordinate observable and an optical/vibrational spectrum. Its purpose is to prevent an apparent transfer enhancement from being confused with simple excited-state population or thermal relaxation.

### Design 3 — Isotope-and-detuning discriminator

A controlled H/D and on/off-resonance comparison. A genuine proton-coordinate contribution should produce a consistent, model-predicted isotope signature; an optical heating artifact may show a different pattern. The predicted contrast must be generated before interpreting any future data.

### Design 4 — DNA applicability bridge

Only after validation on a well-characterized small hydrogen-bonded molecule, substitute a tractable DNA base-pair model. Include explicit solvent / electrostatic environment as resources permit. Do not connect this model to DNA-walker locomotion until a physical pathway and independently testable coupling are established.

## 6. Validation gates

- **Gate 1:** reproduce a published benchmark for the selected molecular system and its reported observables.
- **Gate 2:** demonstrate convergence with respect to coordinate grid / basis size, timestep, propagation method, and bath truncation.
- **Gate 3:** compare against an incoherent kinetic model and a classical nuclear-motion baseline.
- **Gate 4:** perform parameter and uncertainty sensitivity analysis.
- **Gate 5:** only then test transfer to a DNA base-pair environment.

No claim of quantum advantage, DNA-walker control, or biological protection is permitted before these gates are met.

## 7. Data schema for later experimental comparison

Each observation record should include: sample/system identity; molecular geometry provenance; isotope; solvent and temperature; pulse center frequency; pulse bandwidth and duration; polarization; fluence; time-zero calibration; instrument response function; measured channel; uncertainty; preprocessing; replicate identifier; and source DOI or dataset accession.

Never fabricate missing experimental values. Distinguish measured data, digitized literature data, calculated data, and synthetic test fixtures.

## 8. Research basis

- Slocombe, Sacchi & Al-Khalili (2022), *An open quantum systems approach to proton tunnelling in DNA*, Communications Physics 5, 109. DOI: 10.1038/s42005-022-00881-8.
- *The photoactivated dynamics of dGpdC and dCpdG sequences in DNA: a comprehensive quantum mechanical study* (2024), Chemical Science 15, 9676–9693. DOI: 10.1039/D4SC00910J.
- *Ultrafast solvent-to-solute proton transfer mediated by intermolecular coherent vibrations* (2026), Communications Chemistry 9, 111. DOI: 10.1038/s42004-026-01917-8. The study reports coherent vibrational signatures accompanying proton transfer, while noting that the precise causal role of the modes remains open.
- Zhang et al. (2015), *UV-Induced Proton Transfer between DNA Strands*, Journal of the American Chemical Society. DOI: 10.1021/jacs.5b03914.

These works concern different systems and methods. They motivate the model but do not jointly prove the proposed mechanism.
