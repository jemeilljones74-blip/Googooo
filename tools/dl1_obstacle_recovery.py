"""DL1.23 abstract obstacle classification and recovery policy.

Inputs are graph-node labels supplied by a synthetic scenario. This module is
not a sensor model, chemical detector, or biological obstacle-response claim.
"""
from __future__ import annotations

from typing import Any

from tools.dl1_navigation import navigate


def classify_obstacles(graph: dict[str, list[str]],
                       observations: dict[str, str]) -> dict[str, Any]:
    if not isinstance(observations, dict):
        raise ValueError("observations must be a mapping")
    known = set(graph)
    unknown_nodes = set(observations) - known
    if unknown_nodes:
        raise ValueError(f"observations reference unknown nodes: {sorted(unknown_nodes)}")
    allowed = {"clear", "blocked", "unknown"}
    invalid = {node: state for node, state in observations.items()
               if state not in allowed}
    if invalid:
        raise ValueError(f"invalid obstacle states: {invalid}")
    blocked = {node for node, state in observations.items() if state == "blocked"}
    uncertain = {node for node, state in observations.items() if state == "unknown"}
    return {
        "blocked_nodes": sorted(blocked),
        "uncertain_nodes": sorted(uncertain),
        "clear_nodes": sorted(node for node, state in observations.items()
                              if state == "clear"),
        "unknown_is_blocked_for_planning": True,
        "planning_blocklist": sorted(blocked | uncertain),
        "interpretation": "Categorical scenario labels only; no real sensing is modeled.",
    }


def recover_route(graph: dict[str, list[str]], start: str, goal: str,
                  observations: dict[str, str],
                  preferred_next: str | None = None) -> dict[str, Any]:
    """Plan once with uncertain/blocked nodes excluded; report recovery status."""
    classified = classify_obstacles(graph, observations)
    result = navigate(graph, start, goal,
                      set(classified["planning_blocklist"]), preferred_next)
    route = result["route"]
    if route is None:
        recovery = "no_route_available"
    elif result["rerouted"]:
        recovery = "alternate_route_selected"
    elif classified["uncertain_nodes"]:
        recovery = "route_found_with_uncertain_nodes_excluded"
    else:
        recovery = "preferred_or_shortest_route_available"
    return {
        "model": "DL1.23_abstract_obstacle_recovery",
        "synthetic_scenario": True,
        "sensor_or_biological_claim": False,
        "classification": classified,
        "navigation": result,
        "recovery_status": recovery,
        "requires_new_observation_after_failure": route is None,
        "interpretation": (
            "Deterministic graph planning from supplied categorical labels. "
            "No obstacle detection, molecular sensing, or physical recovery is simulated."
        ),
    }
