# DL1.37 — DNA Walker Reaction Competition

**Status:** DRAFT — branching computational model  
**Date:** 2026-12-25

## Objective

Represent competition among alternative synthetic DNA-walker pathways without changing the serial DL1.35 model. The new engine uses a branching continuous-time Markov chain with competing outgoing hazards.

## State network

- **Detached:** initial productive attachment competes with off-pathway attachment.
- **Attached:** route-A foothold recognition, route-B foothold recognition, and detachment compete.
- **Recognized route A/B:** the matching strand-displacement transition competes with detachment.
- **Displaced route A/B:** route-specific release proceeds.
- **Released route A/B:** route-specific reattachment completes a cycle and updates the abstract position.
- **Off-pathway:** off-pathway detachment returns the walker to the detached state.

This is an explicit abstract network. It is not a universal DNA-walker mechanism, and route labels do not imply a particular sequence, geometry, or experimentally observed pathway.

## Competing-hazard formulation

For state (s), let (E(s)) be its enabled outgoing reactions. Each reaction (j) has an explicitly supplied constant hazard (k_j) in s(^{-1}). The total hazard is

[
lambda_s=sum_{jin E(s)}k_j.
]

The waiting time to the next event is sampled as

[
Delta tsimoperatorname{Exponential}(lambda_s),
]

and reaction (j) is selected with probability

[
P(jmid s)=rac{k_j}{lambda_s}.
]

This is the standard direct-method stochastic simulation for a continuous-time reaction network with constant propensities within the current state. A zero total hazard produces no event during the remaining observation interval.

Route A and route B can use different recognition, displacement, release, and reattachment rates. Their position increments are separate positive-integer bookkeeping inputs; the default values are illustrative only.

## Failure and competition metrics

The output records:
- Event-by-event state, selected reaction, selected hazard, and total competing hazard.
- Counts of productive route-A and route-B transitions.
- Off-pathway attachment and return-to-detached events.
- Detachment from attached or recognized states.
- Completed reattachment cycles and abstract net position.

A higher route count is not, by itself, evidence of higher physical efficiency. Compare route counts with exposure time, detachment, off-pathway events, and the supplied rate assumptions.

## Validation

Automated tests cover deterministic seeded replay, alternative route selection, off-pathway binding and detachment, route-specific displacement increments, zero-hazard and zero-duration behavior, invalid inputs, and event-limit protection. Exact-head CI is required before marking this implementation verified.

## Scientific limits

- All rates are explicit inputs; no primary experimental data were fitted.
- No sequence, toehold design, branch-migration dynamics, diffusion, steric interactions, fuel accounting, or free-energy landscape is resolved.
- The model assumes constant hazards during a trial and a defined finite state network.
- Route step lengths are abstract bookkeeping parameters, not measured molecular distances.
- No wet-lab experiment, calibrated prediction, autonomous adaptation, or new biological discovery is claimed.
- Kinesin protein-motor parameters and observables are not reused.

## Next evidence gate

Choose one published DNA-walker design and extract its exact state definitions, sequence/track architecture, assay conditions, and time-resolved observables from primary data. Only then map model states to that design, estimate rates on a calibration subset, and test route probabilities and failure modes on held-out conditions.
