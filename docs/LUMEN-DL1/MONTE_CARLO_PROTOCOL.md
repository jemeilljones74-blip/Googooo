# LUMEN-DL1 Monte Carlo comparison protocol

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** Exploratory computational study; not experimental validation.

## Purpose

Compare the five abstract simulator modes under a repeatable run budget:
self-translocation, surface walker, protein motor, shape-coupled motion, and
the adaptive toy controller. The study reports mean, sample standard
deviation, minimum, and maximum for displacement, velocity, directionality,
detachment count, illustrative energy units, and controller switches.

## Reproducibility

Run from the repository root:

```bash
python tools/dl1_sensitivity_study.py --replicates 100 --steps 1000 --seed 20261225
```

Each replicate uses seed + replicate-index. Each mode starts from the same
replicate seed, but the modes consume random draws differently; this is
repeatable initialization, not a statistically paired physical experiment.
The JSON report records the seed, run count, step budget, and interpretation
limits.

## Interpretation rules

- All values are dimensionless simulator outputs. The `energy_units` field is
  an arbitrary model cost proxy, not joules, ATP consumption, or free energy.
- Directionality is the model's normalized forward-minus-backward step count.
- Detachments are only represented in the surface-walker/adaptive submodels.
- Adaptive switches are prescribed by the toy environment schedule; they are
  not evidence of autonomous biological adaptation.
- Differences between modes are properties of the chosen illustrative
  transition probabilities. They do not establish which real molecular
  mechanism is faster, more efficient, or more robust.
- Calibration requires compatible published or experimental trajectories,
  measurement definitions, and uncertainty estimates before physical
  interpretation.

## Next validation gates

1. Verify transition rules and state definitions against the model specification.
2. Obtain a documented parameter table tied to compatible literature data.
3. Test whether conclusions persist across plausible parameter ranges.
4. Compare predicted observables with independent measurements before making
   biological claims.
