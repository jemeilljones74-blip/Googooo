# DL1.25 — Congestion and Multi-Walker Stress Tests

**Owner / program originator:** Jemeill Llamar Jones  
**Date:** 2026-12-25  
**Status:** Computational experiment; synthetic graph scenarios only.

## Objective
Compare independent shortest-path choice and a cooperative next-node reservation
policy under shared-path congestion. Both policies receive identical graph,
walker starts/goals, blocked-node set, and tick limit.

## Method
- Each tick processes walkers in deterministic name order.
- A node already occupied or reserved for the current tick cannot be entered.
- Independent policy chooses the lexicographically first shortest path and waits
  if its next node is unavailable.
- Cooperative policy selects a shortest path whose next node is not occupied or
  reserved when one exists; otherwise it waits.
- Blocked nodes represent fixed scenario obstacles. They are not detected by a
  sensor or changed during a run.
- Report completion, elapsed ticks, per-walker waits, and trace.

## Metrics and caveats
Wait counts and makespan are descriptive for the supplied graph and ordering.
The deterministic processing order can influence results. A lower wait count in
one scenario is not proof of universal superiority. Future comparisons should
use predeclared graph families, randomized walker order with recorded seeds,
multiple replications, and normalized metrics.

## Limits
This is a discrete graph scheduling experiment. Nodes and ticks are unitless.
It does not model DNA, proteins, motor stepping, molecular communication,
binding, chemical energy, thermal noise, steric interactions, or biological
locomotion. No experimental or biological inference is warranted.

## Verification
Six tests cover next-node reservation, identical-input comparison, completion,
blocked bottlenecks, wait-count validity, and invalid inputs. Both required
GitHub workflows must pass on the exact final branch head before verification.
