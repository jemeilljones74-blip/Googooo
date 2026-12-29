"""LUMEN-DL1 abstract molecular locomotion simulator.

Pedagogical stochastic model only: NOT molecular dynamics, biochemical kinetics,
or a quantitative predictor of real DNA/protein behavior. Parameters are illustrative.
Run: python tools/dl1_locomotion_sim.py --steps 10000 --seed 7
"""
from __future__ import annotations

import argparse
import random
from dataclasses import dataclass


@dataclass
class Result:
    mode: str
    steps: int
    displacement: float
    velocity: float
    directionality: float
    forward_steps: int
    backward_steps: int
    detachments: int
    energy_units: float
    switches: int = 0


def _step(mode: str, rng: random.Random, state: dict) -> tuple[float, int, int, int, float]:
    """Advance one tick while retaining mode-specific state between ticks."""
    dx = fwd = back = detach = 0
    energy = 0.0

    if mode == "self_translocation":
        # Biased polymer displacement under an abstract external drive.
        draw = rng.random()
        if draw < 0.58:
            dx, fwd = 1.0, 1
        elif draw < 0.90:
            dx, back = -1.0, 1
        energy = 1.0

    elif mode == "surface_walker":
        # Simplified two-foot walker; q persists across simulation ticks.
        if not state.get("attached", True):
            state["attached"] = rng.random() < 0.82
        elif rng.random() < 0.035:
            state["attached"] = False
            detach = 1
        else:
            draw = rng.random()
            if draw < 0.66:
                dx, fwd = 1.0, 1
            elif draw < 0.78:
                dx, back = -1.0, 1
            energy = 1.2

    elif mode == "protein_motor":
        # Abstract motor forward/back/pause outcomes; no ATP chemistry modeled.
        draw = rng.random()
        if draw < 0.72:
            dx, fwd, energy = 1.0, 1, 1.0
        elif draw < 0.84:
            dx, back, energy = -1.0, 1, 0.25
        else:
            energy = 0.4

    elif mode == "shape_coupled":
        # Persistent two-state conformation; selected transitions couple to dx.
        if rng.random() < 0.5:
            state["shape"] = -state.get("shape", 1)
            energy = 0.8
            if state["shape"] == 1 and rng.random() < 0.62:
                dx, fwd = 1.0, 1
            elif state["shape"] == -1 and rng.random() < 0.18:
                dx, back = -1.0, 1
    else:
        raise ValueError(f"Unknown mode: {mode}")

    return dx, fwd, back, detach, energy


def _result(mode: str, steps: int, x: float, forward: int, backward: int,
            detachments: int, energy: float, switches: int = 0) -> Result:
    directionality = (forward - backward) / max(1, forward + backward)
    return Result(mode, steps, x, x / max(1, steps), directionality,
                  forward, backward, detachments, energy, switches)


def simulate(mode: str, steps: int, rng: random.Random) -> Result:
    state = {"attached": True, "shape": 1}
    x = energy = 0.0
    forward = backward = detachments = 0
    for _ in range(steps):
        dx, fwd, back, detach, cost = _step(mode, rng, state)
        x += dx
        forward += fwd
        backward += back
        detachments += detach
        energy += cost
    return _result(mode, steps, x, forward, backward, detachments, energy)


def simulate_adaptive(steps: int, rng: random.Random) -> Result:
    """Toy controller switches between track and confined environments."""
    states = {
        "surface_walker": {"attached": True, "shape": 1},
        "shape_coupled": {"attached": True, "shape": 1},
    }
    x = energy = 0.0
    forward = backward = detachments = switches = 0
    current = None

    for tick in range(steps):
        environment = "track" if (tick // 250) % 2 == 0 else "confined"
        desired = "surface_walker" if environment == "track" else "shape_coupled"
        if desired != current:
            current = desired
            switches += 1
        dx, fwd, back, detach, cost = _step(current, rng, states[current])
        x += dx
        forward += fwd
        backward += back
        detachments += detach
        energy += cost

    return _result("adaptive_toy", steps, x, forward, backward,
                   detachments, energy, switches)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    if args.steps <= 0:
        parser.error("--steps must be positive")
    rng = random.Random(args.seed)
    for mode in ("self_translocation", "surface_walker",
                 "protein_motor", "shape_coupled"):
        print(simulate(mode, args.steps, rng))
    print(simulate_adaptive(args.steps, rng))


if __name__ == "__main__":
    main()
