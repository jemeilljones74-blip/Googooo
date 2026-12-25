"""DL1.29 movement efficiency and transparent computational cost proxy.

All coefficients are user-specified dimensionless modeling weights. They are
not joules, ATP counts, biochemical energy, or experimentally calibrated values.
"""
from __future__ import annotations

from typing import Any

from tools.dl1_adaptation import compare_adaptation


def _metrics(run: dict[str, Any], *, move_cost: float,
             wait_cost: float, replan_cost: float) -> dict[str, Any]:
    trace = run["trace"]
    moves = sum(bool(item["moved"]) for item in trace)
    waits = sum(not bool(item["moved"]) and item["position"] != run["goal"]
                for item in trace)
    replans = len(run["route_history"])
    distance_steps = moves
    proxy = moves * move_cost + waits * wait_cost + replans * replan_cost
    return {
        "movement_steps": moves,
        "waiting_ticks": waits,
        "replans": replans,
        "elapsed_ticks": len(trace),
        "completed": run["completed"],
        "distance_steps": distance_steps,
        "cost_proxy": proxy,
        "cost_proxy_per_movement_step": proxy / moves if moves else None,
    }


def compare_efficiency(graph: dict[str, list[str]], start: str, goal: str, *,
                       blocked_schedule: dict[int, set[str]] | None = None,
                       initial_blocked: set[str] | None = None,
                       max_ticks: int = 30,
                       move_cost: float = 1.0,
                       wait_cost: float = 0.5,
                       replan_cost: float = 0.25) -> dict[str, Any]:
    weights = (move_cost, wait_cost, replan_cost)
    if any(isinstance(x, bool) or not isinstance(x, (int, float)) or x < 0
           for x in weights):
        raise ValueError("cost weights must be non-negative numbers")
    comparison = compare_adaptation(
        graph, start, goal, blocked_schedule=blocked_schedule,
        initial_blocked=initial_blocked, max_ticks=max_ticks)
    fixed = _metrics(comparison["fixed_route"], move_cost=move_cost,
                     wait_cost=wait_cost, replan_cost=replan_cost)
    adaptive = _metrics(comparison["adaptive_replanning"], move_cost=move_cost,
                        wait_cost=wait_cost, replan_cost=replan_cost)
    return {
        "milestone": "DL1.29",
        "fixed_route": fixed,
        "adaptive_replanning": adaptive,
        "cost_weights": {
            "movement_step": move_cost,
            "waiting_tick": wait_cost,
            "replanning_event": replan_cost,
        },
        "comparison": {
            "movement_step_difference_adaptive_minus_fixed":
                adaptive["movement_steps"] - fixed["movement_steps"],
            "waiting_tick_difference_adaptive_minus_fixed":
                adaptive["waiting_ticks"] - fixed["waiting_ticks"],
            "cost_proxy_difference_adaptive_minus_fixed":
                adaptive["cost_proxy"] - fixed["cost_proxy"],
        },
        "same_scenario_inputs": True,
        "cost_proxy_is_physical_energy": False,
        "synthetic_only": True,
        "biological_validation": False,
    }
