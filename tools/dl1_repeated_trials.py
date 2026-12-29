"""DL1.27 seeded repeated trials for adaptive route replanning.

Randomized obstacle schedules are generated reproducibly and replayed unchanged
for fixed-route and adaptive policies. This is synthetic graph research only.
"""
from __future__ import annotations

import random
from statistics import mean
from typing import Any

from tools.dl1_adaptation import compare_adaptation


def generate_schedules(graph: dict[str, list[str]], start: str, goal: str, *,
                       seeds: list[int], ticks: int = 8,
                       obstacles_per_tick: int = 1) -> dict[int, dict[int, set[str]]]:
    if start not in graph or goal not in graph:
        raise ValueError("start and goal must exist")
    if not isinstance(seeds, list) or not seeds or any(
        isinstance(seed, bool) or not isinstance(seed, int) for seed in seeds
    ):
        raise ValueError("seeds must be a non-empty list of integers")
    if len(seeds) != len(set(seeds)):
        raise ValueError("seeds must be unique")
    if isinstance(ticks, bool) or not isinstance(ticks, int) or ticks < 1:
        raise ValueError("ticks must be a positive integer")
    candidates = sorted(set(graph) - {start, goal})
    if isinstance(obstacles_per_tick, bool) or not isinstance(obstacles_per_tick, int):
        raise ValueError("obstacles_per_tick must be an integer")
    if obstacles_per_tick < 0 or obstacles_per_tick > len(candidates):
        raise ValueError("obstacles_per_tick exceeds available intermediate nodes")
    schedules = {}
    for seed in seeds:
        rng = random.Random(seed)
        schedule = {}
        for tick in range(1, ticks + 1):
            if obstacles_per_tick:
                schedule[tick] = set(rng.sample(candidates, obstacles_per_tick))
        schedules[seed] = schedule
    return schedules


def run_repeated_trials(graph: dict[str, list[str]], start: str, goal: str, *,
                        seeds: list[int], ticks: int = 8,
                        obstacles_per_tick: int = 1,
                        max_ticks: int = 30) -> dict[str, Any]:
    schedules = generate_schedules(
        graph, start, goal, seeds=seeds, ticks=ticks,
        obstacles_per_tick=obstacles_per_tick)
    trials = []
    for seed in seeds:
        schedule = schedules[seed]
        result = compare_adaptation(
            graph, start, goal, blocked_schedule=schedule, max_ticks=max_ticks)
        fixed = result["fixed_route"]
        adaptive = result["adaptive_replanning"]
        trials.append({
            "seed": seed,
            "schedule": {t: sorted(nodes) for t, nodes in schedule.items()},
            "fixed_completed": fixed["completed"],
            "adaptive_completed": adaptive["completed"],
            "fixed_ticks": fixed["ticks_executed"],
            "adaptive_ticks": adaptive["ticks_executed"],
            "adaptive_replans": len(adaptive["route_history"]),
        })
    count = len(trials)
    fixed_rate = sum(t["fixed_completed"] for t in trials) / count
    adaptive_rate = sum(t["adaptive_completed"] for t in trials) / count
    return {
        "milestone": "DL1.27",
        "seeded_repeated_trials": True,
        "trials": trials,
        "summary": {
            "trial_count": count,
            "fixed_completion_rate": fixed_rate,
            "adaptive_completion_rate": adaptive_rate,
            "fixed_mean_ticks": mean(t["fixed_ticks"] for t in trials),
            "adaptive_mean_ticks": mean(t["adaptive_ticks"] for t in trials),
            "adaptive_mean_replans": mean(t["adaptive_replans"] for t in trials),
            "adaptive_completion_rate_minus_fixed": adaptive_rate - fixed_rate,
        },
        "same_schedule_replayed_for_both_policies": True,
        "synthetic_only": True,
        "biological_validation": False,
        "interpretation": (
            "Descriptive results for the selected graph, seeds, and obstacle "
            "generation rule. They do not establish universal superiority or "
            "biological adaptation."
        ),
    }
