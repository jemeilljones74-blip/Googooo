# DL1.28 — Topology Sensitivity and Policy Robustness

**Owner / program originator:** Jemeill Llamar Jones  
**Date:** 2026-12-25  
**Status:** Computational experiment; synthetic graph scenarios only.

## Objective
Extend DL1.27 beyond one graph by running the same seeded obstacle-trial
protocol over a declared set of graph topologies. The purpose is to expose
whether results depend strongly on route redundancy and bottleneck structure.

## Experimental controls
- Each topology is declared with a graph, start, and goal.
- The same explicit seed set and obstacle-generation settings are used for
  every topology.
- Within each seed, DL1.27 replays the exact same schedule for fixed-route
  and adaptive policies.
- Per-topology trial results are retained, not just pooled.
- Pooled completion rates weight every trial equally; per-topology summaries
  remain available to reveal topology-specific behavior.

## Metrics
Completion rates, mean ticks, adaptive replanning counts, topology node/edge
counts, and full per-seed outcomes.

## Interpretation
This is a sensitivity analysis over selected synthetic graph families, not a
random sample of real molecular environments. Pooled averages can conceal
topology-specific failures; inspect every scenario and trial. Results do not
establish universal superiority.

## Limits
No physical geometry, DNA/protein motors, molecular forces, chemistry,
energetics, or biological sensing is represented. The experiment is an
algorithmic graph-policy comparison only.

## Verification
Four tests cover scenario enumeration, pooled metric bounds, consistent seed
sets, and input-contract validation. Both required GitHub workflows must pass
on the exact final branch head.
