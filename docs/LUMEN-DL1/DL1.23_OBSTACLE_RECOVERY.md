# DL1.23 — Obstacle Classification and Recovery Policy

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / deterministic graph-policy prototype; synthetic categorical labels only.

## Objective
Add a conservative obstacle-handling layer to DL1.22 navigation. Given a graph and externally supplied node labels, classify nodes as clear, blocked, or unknown; exclude blocked and unknown nodes from route planning; report whether an alternate route exists.

## State labels
- `clear`: eligible for route planning.
- `blocked`: excluded from route planning.
- `unknown`: excluded conservatively until new information is supplied.

Unlabeled nodes remain available to the underlying graph planner. Callers should provide a complete observation map if they intend every node to be explicitly classified.

## Recovery behavior
1. Validate node references and categorical labels.
2. Construct a planning blocklist from blocked and unknown nodes.
3. Call the DL1.22 shortest-path planner with the blocklist.
4. Report alternate-route selection, route availability, or no-route status.
5. If no route exists, flag that a new observation or updated graph is required; do not invent a route.

## Validation
Six tests cover classification, conservative unknown handling, blocked preferred-route recovery, no-route behavior, invalid labels/node references, and input immutability.

## Limits
This is deterministic graph policy, not obstacle sensing, molecular recognition, physical motion, or a biological recovery mechanism. The labels are supplied by the scenario author; no sensor accuracy, chemical interaction, energetic cost, or real-world response is modeled. All results are computational outputs from an abstract graph.
