# DL1-Q1-A — Literature review and reference model

**Status:** exploratory literature assessment + numerical reference fixture  
**Owner/originator:** Jemeill Llamar Jones  
**Branch:** research/lumen-dl1-q1-quantum-layer

## Evidence separation

### Direct DNA-walker evidence (classical kinetics)
The cartwheeling DNA acrobat study reports a toehold-exchange stepping rate approaching 1 s^-1 and tracks motion over hundreds of nanometres. This is direct experimental DNA-walker evidence and a suitable classical locomotion baseline. It does not demonstrate quantum coherence or tunneling in walker locomotion.
Source: Srinivas et al., “Exploring the speed limit of toehold exchange with a cartwheeling DNA acrobat,” Nature Nanotechnology (2018), DOI 10.1038/s41565-018-0130-2; PMID 29736034.

### DNA proton-transfer quantum candidate (not walker locomotion)
Slocombe, Sacchi and Al-Khalili (2022) present an open-quantum-system theoretical treatment of proton tunneling in G-C DNA base-pair hydrogen bonds, including environmental decoherence and dissipation. This is a theoretical model for base-pair proton transfer and tautomerization, not an experimental demonstration of quantum-assisted DNA-walker stepping.
Source: Communications Physics 5, 109 (2022), DOI 10.1038/s42005-022-00881-8.

### Environmental decoherence
Experimental coherent-control work on a solvated dye molecule reports that solvent fluctuations limit coherence/control and correlate with dephasing time. This supports treating environmental coupling as an explicit modeling concern; it is not a DNA-walker experiment.
Source: “Quantum control experiment reveals solvation-induced decoherence,” PNAS (2009), PMC2683126.

### Classical strand-displacement baseline
The toehold-mediated strand-displacement biophysics study uses energy-landscape random walks, secondary-structure kinetics and coarse-grained molecular modeling, and reports an initiation thermodynamic penalty. These are relevant classical explanations for walker kinetics.
Source: Srinivas et al., “On the biophysics and kinetics of toehold-mediated DNA strand displacement,” Nucleic Acids Research (2013), PMC3905871.

## Q1-A conclusion
The most defensible first quantum candidate is proton transfer within a specifically identified DNA base-pair hydrogen-bond subsystem, because a published open-system theoretical model exists. It must remain separate from the walker locomotion graph until a physical coupling mechanism and matching measurements are identified. Direct walker literature supplies a classical benchmark, not quantum evidence.

## Reference implementation
tools/dl1_q1_reference.py implements a dimensionless two-level verification fixture:
- H=(hbar*omega/2) sigma_x.
- Markovian pure dephasing with rate gamma.
- Bloch equations x'=-gamma*x, y'=-gamma*y-omega*z, z'=omega*y.
- Fourth-order Runge-Kutta integration and Bloch-ball/purity diagnostics.

tests/test_dl1_q1_reference.py checks closed-system purity, dephasing, stationary limits, physicality, invalid input rejection and timestep convergence.

This fixture verifies numerical plumbing only. It is not parameterized to DNA, does not model a proton-transfer coordinate or barrier, and makes no claim of biological quantum coherence, walker tunneling, experimental agreement or quantum advantage.

## Next gate Q1-B
Select one explicit base-pair proton-transfer coordinate and extract geometry, potential-energy surface, effective mass, solvent/temperature assumptions and uncertainty from a primary source. Only then specify a physically parameterized Hamiltonian/open-system model. Do not guess missing values.
