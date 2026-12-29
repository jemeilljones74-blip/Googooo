"""DL1.24 independent and cooperative walkers on an abstract graph.

The model compares independent shortest-path choices with deterministic,
reservation-based coordination. Nodes are synthetic labels, not molecules.
"""
from __future__ import annotations

from collections import deque
from typing import Any


def _validate(graph: dict[str, list[str]], walkers: dict[str, dict[str, str]],
              max_steps: int) -> None:
    if not isinstance(graph, dict) or not graph:
        raise ValueError("graph must be a non-empty adjacency mapping")
    for node, neighbors in graph.items():
        if not isinstance(node, str) or not node or not isinstance(neighbors, list):
            raise ValueError("graph nodes and adjacency lists are invalid")
        if any(n not in graph for n in neighbors):
            raise ValueError(f"graph contains an edge from {node} to an unknown node")
    if not isinstance(walkers, dict) or not walkers:
        raise ValueError("walkers must be a non-empty mapping")
    starts = []
    for name, spec in walkers.items():
        if not isinstance(name, str) or not name or not isinstance(spec, dict):
            raise ValueError("walker identifiers and specifications are invalid")
        if set(spec) != {"start", "goal"}:
            raise ValueError("each walker requires exactly start and goal")
        if spec["start"] not in graph or spec["goal"] not in graph:
            raise ValueError("walker start and goal must exist in graph")
        starts.append(spec["start"])
    if len(starts) != len(set(starts)):
        raise ValueError("walkers must begin at distinct nodes")
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps < 1:
        raise ValueError("max_steps must be a positive integer")


def _shortest_paths(graph: dict[str, list[str]], start: str, goal: str) -> list[list[str]]:
    if start == goal:
        return [[start]]
    distance = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if neighbor not in distance:
                distance[neighbor] = distance[node] + 1
                queue.append(neighbor)
    if goal not in distance:
        return []
    target = distance[goal]
    paths: list[list[str]] = []

    def visit(node: str, path: list[str]) -> None:
        if node == goal:
            paths.append(path)
            return
        for neighbor in graph[node]:
            if distance.get(neighbor) == distance[node] + 1 and distance[neighbor] <= target:
                visit(neighbor, path + [neighbor])

    visit(start, [start])
    return [path for path in paths if len(path) - 1 == target]


def simulate_walkers(graph: dict[str, list[str]],
                     walkers: dict[str, dict[str, str]], *,
                     cooperative: bool = False, max_steps: int = 20) -> dict[str, Any]:
    """Run walkers in deterministic ticks; cooperative mode reserves next nodes."""
    _validate(graph, walkers, max_steps)
    positions = {name: spec["start"] for name, spec in walkers.items()}
    goals = {name: spec["goal"] for name, spec in walkers.items()}
    initial = dict(positions)
    traces = []
    completed_at: dict[str, int] = {
        name: 0 for name in positions if positions[name] == goals[name]
    }

    for tick in range(1, max_steps + 1):
        reservations: set[str] = set()
        moves: dict[str, str] = {}
        for name in sorted(positions):
            current, goal = positions[name], goals[name]
            if current == goal:
                continue
            candidates = _shortest_paths(graph, current, goal)
            if not candidates:
                continue
            if cooperative:
                available = [p for p in candidates
                             if len(p) == 1 or p[1] not in reservations]
                chosen = min(available or candidates,
                             key=lambda p: (p[1] in reservations if len(p) > 1 else False,
                                            tuple(p)))
                if len(chosen) > 1:
                    reservations.add(chosen[1])
            else:
                chosen = candidates[0]
            moves[name] = chosen[1] if len(chosen) > 1 else current

        for name, destination in moves.items():
            positions[name] = destination
            if positions[name] == goals[name] and name not in completed_at:
                completed_at[name] = tick
        traces.append({"tick": tick, "moves": dict(moves), "positions": dict(positions)})
        if len(completed_at) == len(positions):
            break

    return {
        "model": "DL1.24_abstract_cooperative_locomotion",
        "synthetic_graph": True,
        "cooperative": cooperative,
        "initial_positions": initial,
        "goals": goals,
        "final_positions": positions,
        "completed_at_tick": completed_at,
        "all_completed": len(completed_at) == len(positions),
        "ticks_executed": len(traces),
        "trace": traces,
        "interpretation": (
            "Deterministic graph-policy comparison only. Coordination is modeled "
            "as next-node reservation, not molecular communication, motor physics, "
            "biochemical signaling, or experimentally observed cooperation."
        ),
    }


def compare_walkers(graph: dict[str, list[str]],
                    walkers: dict[str, dict[str, str]], *,
                    max_steps: int = 20) -> dict[str, Any]:
    independent = simulate_walkers(graph, walkers, max_steps=max_steps)
    cooperative = simulate_walkers(graph, walkers, cooperative=True, max_steps=max_steps)
    return {
        "milestone": "DL1.24",
        "independent": independent,
        "cooperative": cooperative,
        "completion_comparison": {
            "independent_all_completed": independent["all_completed"],
            "cooperative_all_completed": cooperative["all_completed"],
        },
        "synthetic_only": True,
        "biological_validation": False,
    }
