"""DL1.22 abstract molecular navigation policy over a supplied track graph.

This is a graph-search and state bookkeeping model. Nodes/edges are abstract,
not molecular coordinates, measured chemistry, or biological navigation.
"""
from __future__ import annotations

from collections import deque
from typing import Any


def validate_graph(graph: dict[str, list[str]]) -> None:
    if not isinstance(graph, dict) or not graph:
        raise ValueError("graph must be a non-empty adjacency mapping")
    for node, neighbors in graph.items():
        if not isinstance(node, str) or not node:
            raise ValueError("node names must be non-empty strings")
        if not isinstance(neighbors, list):
            raise ValueError(f"neighbors for {node} must be a list")
        for neighbor in neighbors:
            if neighbor not in graph:
                raise ValueError(f"edge {node}->{neighbor} points to unknown node")


def shortest_path(graph: dict[str, list[str]], start: str, goal: str,
                  blocked: set[str] | None = None) -> list[str] | None:
    validate_graph(graph)
    if start not in graph or goal not in graph:
        raise ValueError("start and goal must exist in graph")
    blocked = blocked or set()
    if start in blocked or goal in blocked:
        return None
    queue = deque([(start, [start])])
    visited = {start}
    while queue:
        node, path = queue.popleft()
        if node == goal:
            return path
        for neighbor in graph[node]:
            if neighbor not in visited and neighbor not in blocked:
                visited.add(neighbor)
                queue.append((neighbor, path + [neighbor]))
    return None


def navigate(graph: dict[str, list[str]], start: str, goal: str,
             blocked: set[str] | None = None,
             preferred_next: str | None = None) -> dict[str, Any]:
    """Choose a shortest available route; report rerouting if preferred edge fails."""
    validate_graph(graph)
    if start not in graph or goal not in graph:
        raise ValueError("start and goal must exist in graph")
    blocked = blocked or set()
    # Search a shallow copy with the preferred next hop ordered first.
    # BFS still returns a shortest path, while honoring the declared tie-breaker.
    search_graph = {node: list(neighbors) for node, neighbors in graph.items()}
    preferred_available = (
        preferred_next is not None
        and preferred_next in search_graph[start]
        and preferred_next not in blocked
    )
    if preferred_available:
        search_graph[start].remove(preferred_next)
        search_graph[start].insert(0, preferred_next)
    route = shortest_path(search_graph, start, goal, blocked)
    preferred_available = (
        preferred_next is not None
        and preferred_next in graph[start]
        and preferred_next not in blocked
    )
    used_preference = bool(route and len(route) > 1 and route[1] == preferred_next)
    return {
        "model": "DL1.22_abstract_graph_navigation",
        "synthetic_graph": True,
        "biological_navigation_claim": False,
        "start": start,
        "goal": goal,
        "blocked_nodes": sorted(blocked),
        "preferred_next": preferred_next,
        "preferred_available": preferred_available,
        "route": route,
        "rerouted": bool(route and preferred_next is not None and not used_preference),
        "reachable": route is not None,
        "interpretation": (
            "Graph route only. Nodes and edges are abstract choices, not molecular "
            "positions, binding energies, reaction rates, or observed trajectories."
        ),
    }
