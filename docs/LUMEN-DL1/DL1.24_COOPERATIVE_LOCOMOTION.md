# DL1.24 — Independent and cooperative locomotion

**Owner / program originator:** Jemeill Llamar Jones  
**Date:** 2026-12-25  
**Status:** Computational prototype; synthetic scenarios only.

## Objective
Compare independent shortest-path decisions with a simple cooperative policy in
which agents reserve distinct next nodes during each discrete tick. This provides
a controlled software test of route coordination and shared-path congestion.

## Model
- Input: a directed adjacency graph and named walkers with start and goal nodes.
- Independent policy: choose the first shortest path under the graph's declared
  adjacency order.
- Cooperative policy: choose among shortest paths while preferring an unreserved
  next node; deterministic name ordering resolves simultaneous decisions.
- Output: per-tick moves, positions, completion tick, and aggregate completion
  status. The comparison runs both policies on identical inputs.

## Interpretation
The coordination rule is a deliberately small algorithmic proxy. It does not
represent molecular signaling, DNA strand displacement, protein motor
communication, chemical gradients, binding kinetics, steric forces, or
thermodynamic coupling. Nodes and ticks have no physical units. The results
cannot establish that real molecular walkers coordinate or that cooperation
improves biological transport.

## Next research questions
1. Test sensitivity to walker count, branching, graph bottlenecks, and goal
   assignments using predeclared synthetic graph families.
2. Compare reservation policies against congestion penalties and randomized
   tie-breaking while preserving equal graph and seed conditions.
3. Before any biological interpretation, define experimentally measurable
   coordination observables and obtain traceable primary-study data.

## Verification
Six unit tests cover deterministic replay, reservation behavior, policy
comparison, completion, unreachable goals, and invalid inputs. GitHub Actions
must pass on the exact final branch head before this milestone is marked verified.
