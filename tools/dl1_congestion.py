"""DL1.25 congestion-aware multi-walker graph scenarios.

Deterministic synthetic graph experiment. It models node reservations and
route-choice policies, not molecular-scale forces or biological walkers.
"""
from __future__ import annotations

from collections import deque
from typing import Any


def _validate(graph: dict[str, list[str]], walkers: dict[str, dict[str, str]],
              blocked_nodes: set[str], max_ticks: int) -> None:
    if not isinstance(graph, dict) or not graph:
        raise ValueError("graph must be non-empty")
    for node, neighbors in graph.items():
        if not isinstance(node, str) or not node or not isinstance(neighbors, list):
            raise ValueError("invalid graph")
        if any(n not in graph for n in neighbors):
            raise ValueError(f"unknown neighbor from {node}")
    if not isinstance(walkers, dict) or not walkers:
        raise ValueError("walkers must be non-empty")
    if not blocked_nodes.issubset(graph):
        raise ValueError("blocked nodes must exist in graph")
    starts = []
    for name, spec in walkers.items():
        if not isinstance(spec, dict) or set(spec) != {"start", "goal"}:
            raise ValueError("each walker needs start and goal")
        if spec["start"] not in graph or spec["goal"] not in graph:
            raise ValueError("start and goal must exist")
        if spec["start"] in blocked_nodes or spec["goal"] in blocked_nodes:
            raise ValueError("start and goal cannot be blocked")
        starts.append(spec["start"])
    if len(starts) != len(set(starts)):
        raise ValueError("walker starts must be distinct")
    if isinstance(max_ticks, bool) or not isinstance(max_ticks, int) or max_ticks < 1:
        raise ValueError("max_ticks must be a positive integer")


def _shortest_paths(graph: dict[str, list[str]], start: str, goal: str,
                    blocked: set[str]) -> list[list[str]]:
    if start == goal:
        return [[start]]
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in graph[node]:
            if nxt not in blocked and nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    if goal not in dist:
        return []
    paths = []
    def visit(node: str, path: list[str]) -> None:
        if node == goal:
            paths.append(path)
            return
        for nxt in graph[node]:
            if nxt not in blocked and dist.get(nxt) == dist[node] + 1:
                visit(nxt, path + [nxt])
    visit(start, [start])
    return paths


def simulate_congestion(graph: dict[str, list[str]],
                        walkers: dict[str, dict[str, str]], *,
                        cooperative: bool = False,
                        blocked_nodes: set[str] | None = None,
                        max_ticks: int = 50) -> dict[str, Any]:
    blocked = set(blocked_nodes or ())
    _validate(graph, walkers, blocked, max_ticks)
    positions = {w: s["start"] for w, s in walkers.items()}
    goals = {w: s["goal"] for w, s in walkers.items()}
    completed = {w: 0 for w in positions if positions[w] == goals[w]}
    waits = {w: 0 for w in positions}
    trace = []

    for tick in range(1, max_ticks + 1):
        reserved = set(positions.values())
        moves = {}
        for name in sorted(positions):
            here, goal = positions[name], goals[name]
            if here == goal:
                continue
            paths = _shortest_paths(graph, here, goal, blocked)
            if not paths:
                waits[name] += 1
                continue
            if cooperative:
                # Prefer a shortest route whose next node is not occupied/reserved.
                available = [p for p in paths if len(p) > 1 and p[1] not in reserved]
                chosen = min(available, key=tuple) if available else min(paths, key=tuple)
            else:
                chosen = min(paths, key=tuple)
            if len(chosen) < 2 or chosen[1] in reserved:
                waits[name] += 1
                continue
            moves[name] = chosen[1]
            reserved.add(chosen[1])

        for name, dest in moves.items():
            reserved.discard(positions[name])
            positions[name] = dest
            if positions[name] == goals[name]:
                completed.setdefault(name, tick)
        trace.append({"tick": tick, "moves": dict(moves),
                      "positions": dict(positions), "waiters": sorted(
                          name for name in positions if name not in moves and name not in completed)})
        if len(completed) == len(positions):
            break

    return {
        "model": "DL1.25_synthetic_congestion",
        "cooperative": cooperative,
        "initial_positions": {w: s["start"] for w, s in walkers.items()},
        "final_positions": positions,
        "goals": goals,
        "completed_at_tick": completed,
        "all_completed": len(completed) == len(positions),
        "ticks_executed": len(trace),
        "wait_counts": waits,
        "total_waits": sum(waits.values()),
        "trace": trace,
        "blocked_nodes": sorted(blocked),
        "synthetic_only": True,
        "biological_validation": False,
    }


def compare_congestion(graph: dict[str, list[str]],
                       walkers: dict[str, dict[str, str]], *,
                       blocked_nodes: set[str] | None = None,
                       max_ticks: int = 50) -> dict[str, Any]:
    independent = simulate_congestion(graph, walkers, blocked_nodes=blocked_nodes,
                                       max_ticks=max_ticks)
    cooperative = simulate_congestion(graph, walkers, cooperative=True,
                                       blocked_nodes=blocked_nodes, max_ticks=max_ticks)
    return {
        "milestone": "DL1.25",
        "independent": independent,
        "cooperative": cooperative,
        "comparison": {
            "independent_total_waits": independent["total_waits"],
            "cooperative_total_waits": cooperative["total_waits"],
            "independent_ticks": independent["ticks_executed"],
            "cooperative_ticks": cooperative["ticks_executed"],
            "wait_difference_independent_minus_cooperative":
                independent["total_waits"] - cooperative["total_waits"],
        },
        "synthetic_only": True,
        "biological_validation": False,
    }
