# DL1.29 — Movement Efficiency and Computational Cost Proxy

**Owner / program originator:** Jemeill Llamar Jones  
**Date:** 2026-12-25  
**Status:** Computational comparison; synthetic graph scenarios only.

## Objective
Extend fixed-route versus adaptive-route comparison beyond completion and elapsed
ticks by counting movement steps, waiting ticks, and replanning events.

## Defined proxy
For declared non-negative weights:
- movement-step weight (w_m)
- waiting-tick weight (w_w)
- replanning-event weight (w_r)

the dimensionless cost proxy is:

[
C = w_m M + w_w W + w_r R
]

where (M) is movement steps, (W) is waiting ticks, and (R) is replanning
events. The default weights are 1.0, 0.5, and 0.25 respectively. They are
illustrative modeling choices, not calibrated physical constants.

## Controls and outputs
Both policies receive the same graph, start/goal, obstacle schedule, initial
blocked nodes, and tick limit. Report movement steps, waiting ticks, replans,
elapsed ticks, completion, cost proxy, and proxy per movement step where defined.
Weights are returned with every result so the calculation can be reproduced.

## Interpretation limits
The proxy is not joules, ATP consumption, biochemical energy, motor efficiency,
or a thermodynamic measurement. Graph edges have no physical length and ticks
have no physical duration. A meaningful physical energy model would require a
specified molecular mechanism, experimentally supported parameters, and
validation against compatible measurements.

## Verification
Six tests cover route recovery, weighted-sum arithmetic, shared scenario
controls, zero weights, invalid weights, and invalid graph inputs. Both required
GitHub workflows must pass on the exact final branch head.
