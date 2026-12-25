# DL1.27 — Seeded Randomized Obstacle Schedules and Repeated Trials

**Owner / program originator:** Jemeill Llamar Jones  
**Date:** 2026-12-25  
**Status:** Computational experiment; synthetic graph scenarios only.

## Objective
Assess whether DL1.26 adaptive replanning behaves consistently across a set of
reproducible, randomized obstacle schedules rather than one hand-picked case.

## Experimental design
- Generate a predeclared set of schedules from explicit integer random seeds.
- Each schedule selects a fixed number of intermediate graph nodes as blocked
  at each scheduled tick. Start and goal are never selected.
- Replay the exact same schedule for the fixed-route and adaptive policies.
- Record every seed and schedule, completion, elapsed ticks, and adaptive
  replanning count.
- Summarize completion rates and mean ticks over the supplied seed set.

## Interpretation and controls
A result applies only to the graph, obstacle sampling rule, seed set, and run
limits used. It is descriptive, not proof of universal superiority. Meaningful
follow-up comparisons should predeclare graph families and seed sets, vary
walker order where applicable, report all trials including failures, and avoid
selecting only favorable scenarios.

## Limits
This is a seeded synthetic graph experiment. Random obstacles are scenario
inputs, not sensed environmental events. No molecular geometry, DNA/protein
motor stepping, chemical kinetics, energy coupling, thermal fluctuations, or
biological observations are modeled. No biological adaptation claim is made.

## Verification
Six unit tests cover deterministic schedules, seed recording, common schedule
replay, bounded summary metrics, zero-obstacle handling, and invalid inputs.
Both required GitHub Actions workflows must pass on the exact final branch head.
