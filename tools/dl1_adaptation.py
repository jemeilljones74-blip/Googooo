"""DL1.26 adaptive route replanning under changing synthetic obstacles.

A deterministic single-walker graph experiment. Environment changes are
predeclared blocked-node schedules; this is not sensing or biological adaptation.
"""
from __future__ import annotations

from collections import deque
from typing import Any


def _validate(graph: dict[str, list[str]], start: str, goal: str,
              initial_blocked: set[str], changes: dict[int, set[str]],
              max_ticks: int) -> None:
    if not isinstance(graph, dict) or not graph:
        raise ValueError("graph must be a non-empty adjacency mapping")
    for node, neighbors in graph.items():
        if not isinstance(node, str) or not node or not isinstance(neighbors, list):
            raise ValueError("invalid graph")
        if any(neighbor not in graph for neighbor in neighbors):
            raise ValueError(f"unknown neighbor from {node}")
    if start not in graph or goal not in graph:
        raise ValueError("start and goal must exist in graph")
    if not initial_blocked.issubset(graph):
        raise ValueError("initial blocked nodes must exist in graph")
    if start in initial_blocked or goal in initial_blocked:
        raise ValueError("start and goal cannot be initially blocked")
    if isinstance(max_ticks, bool) or not isinstance(max_ticks, int) or max_ticks < 1:
        raise ValueError("max_ticks must be a positive integer")
    if not isinstance(changes, dict):
        raise ValueError("blocked schedule must be a mapping")
    for tick, nodes in changes.items():
        if isinstance(tick, bool) or not isinstance(tick, int) or tick < 1 or tick > max_ticks:
            raise ValueError("schedule ticks must be integers within the run")
        if not isinstance(nodes, set) or not nodes.issubset(graph):
            raise ValueError("scheduled blocked nodes must be a set of known nodes")
        if start in nodes or goal in nodes:
            raise ValueError("schedule cannot block the start or goal")


def _shortest_path(graph: dict[str, list[str]], start: str, goal: str,
                   blocked: set[str]) -> list[str] | None:
    if start in blocked or goal in blocked:
        return None
    queue = deque([(start, [start])])
    visited = {start}
    while queue:
        node, path = queue.popleft()
        if node == goal:
            return path
        for nxt in graph[node]:
            if nxt not in visited and nxt not in blocked:
                visited.add(nxt)
                queue.append((nxt, path + [nxt]))
    return None


def simulate_adaptation(graph: dict[str, list[str]], start: str, goal: str, *,
                        blocked_schedule: dict[int, set[str]] | None = None,
                        initial_blocked: set[str] | None = None,
                        adaptive: bool = True,
                        max_ticks: int = 30) -> dict[str, Any]:
    """Run a fixed initial route or replan each tick after scheduled changes."""
    schedule = dict(blocked_schedule or {})
    blocked = set(initial_blocked or ())
    _validate(graph, start, goal, blocked, schedule, max_ticks)
    position = start
    initial_route = _shortest_path(graph, start, goal, blocked)
    planned_route = list(initial_route) if initial_route else None
    route_history = []
    trace = []
    completed_at = 0 if start == goal else None
    for tick in range(1, max_ticks + 1):
        blocked.update(schedule.get(tick, set()))
        replanned = False
        environment_changed = bool(schedule.get(tick, set()))
        if adaptive and environment_changed:
            new_route = _shortest_path(graph, position, goal, blocked)
            if new_route != planned_route:
                planned_route = list(new_route) if new_route else None
                replanned = True
        next_node = None
        moved = False
        if position != goal and planned_route:
            try:
                index = planned_route.index(position)
            except ValueError:
                index = -1
            if index >= 0 and index + 1 < len(planned_route):
                candidate = planned_route[index + 1]
                if candidate not in blocked:
                    next_node = candidate
                    position = candidate
                    moved = True
        if moved and position == goal:
            completed_at = tick
        if replanned:
            route_history.append({"tick": tick, "route": list(planned_route) if planned_route else None})
        trace.append({
            "tick": tick, "position": position, "blocked_nodes": sorted(blocked),
            "next_node": next_node, "moved": moved, "replanned": replanned,
        })
        if position == goal:
            break
    return {
        "model": "DL1.26_synthetic_adaptive_replanning",
        "adaptive": adaptive,
        "start": start, "goal": goal,
        "initial_route": initial_route,
        "final_position": position,
        "completed": position == goal,
        "completed_at_tick": completed_at,
        "ticks_executed": len(trace),
        "route_history": route_history,
        "trace": trace,
        "synthetic_environment_schedule": {
            tick: sorted(nodes) for tick, nodes in sorted(schedule.items())
        },
        "synthetic_only": True,
        "environment_sensing": False,
        "biological_validation": False,
    }


def compare_adaptation(graph: dict[str, list[str]], start: str, goal: str, *,
                       blocked_schedule: dict[int, set[str]] | None = None,
                       initial_blocked: set[str] | None = None,
                       max_ticks: int = 30) -> dict[str, Any]:
    fixed = simulate_adaptation(
        graph, start, goal, blocked_schedule=blocked_schedule,
        initial_blocked=initial_blocked, adaptive=False, max_ticks=max_ticks)
    adaptive = simulate_adaptation(
        graph, start, goal, blocked_schedule=blocked_schedule,
        initial_blocked=initial_blocked, adaptive=True, max_ticks=max_ticks)
    return {
        "milestone": "DL1.26",
        "fixed_route": fixed,
        "adaptive_replanning": adaptive,
        "comparison": {
            "fixed_completed": fixed["completed"],
            "adaptive_completed": adaptive["completed"],
            "fixed_ticks": fixed["ticks_executed"],
            "adaptive_ticks": adaptive["ticks_executed"],
            "adaptive_replans": len(adaptive["route_history"]),
        },
        "same_scenario_inputs": True,
        "synthetic_only": True,
        "biological_validation": False,
    }
