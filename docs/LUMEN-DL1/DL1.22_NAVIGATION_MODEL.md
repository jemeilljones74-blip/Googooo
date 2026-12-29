# DL1.22 — Molecular Navigation and Directional Intelligence (Abstract Graph Model)

**Program owner and originator:** Jemeill Llamar Jones  
**Status:** DRAFT / graph-algorithm prototype; abstract synthetic graph only.

## Purpose
Represent route choice, preferred direction, blocked pathways, and alternate-route selection using an explicit graph. This milestone tests navigation logic as software, not molecular recognition or physical movement.

## Model
- Nodes represent abstract locations or states.
- Directed edges represent permitted transitions.
- A blocked-node set removes unavailable states from route search.
- Breadth-first search returns a shortest route in an unweighted graph.
- An optional preferred next node records a directional preference; if unavailable, the route may be recalculated and rerouting is reported.

## Research questions this can help structure
1. Can an abstract agent reach a goal under a changing set of permitted transitions?
2. Does a preferred direction remain available?
3. Can a route be recovered when a node is blocked?
4. How does graph topology affect reachability and route length?

## Explicit limits
The graph contains no molecular coordinates, chemical bonds, binding free energies, diffusion constants, kinetic rates, thermal noise, or experimental observations. A graph edge is not proof that a molecular transition is physically possible. The model is not molecular dynamics, a DNA-walker design, or a biological navigation prediction.

## Artifacts
- `tools/dl1_navigation.py`: graph validation, shortest-path search, preferred-direction tracking, and rerouting report.
- `tests/test_dl1_navigation.py`: six tests for route choice, obstacles, preference, rerouting, unreachable goals, and invalid edges.

## Next evidence gate
A physical navigation model would require system-specific structural coordinates, measured transition rates, experimentally grounded obstacle and binding definitions, and independent trajectory data. Such evidence must be kept separate for synthetic DNA walkers, protein motors, and DNA polymer translocation.
