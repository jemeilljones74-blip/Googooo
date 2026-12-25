"""LUMEN-DL1 abstract molecular locomotion simulator.

Pedagogical stochastic model only; NOT molecular dynamics or a quantitative
predictor of real DNA/protein behavior. Parameters are illustrative.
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
    detachments: int
    energy_units: float
    switches: int = 0


def simulate(mode: str, steps: int, rng: random.Random) -> Result:
    x = 0.0
    forward = backward = detachments = switches = 0
    energy = 0.0
    attached = True
    shape = 1

    for _ in range(steps):
        if mode == "self_translocation":
            # Biased polymer displacement; abstract drive, not a molecular mechanism.
            draw = rng.random()
            if draw < 0.58:
                x += 1.0; forward += 1
            elif draw < 0.58 + 0.32:
                x -= 1.0; backward += 1
            energy += 1.0

        elif mode == "surface_walker":
            # Simplified two-foot track walker with temporary loss of attachment.
            if not attached:
                attached = rng.random() < 0.82
            elif rng.random() < 0.035:
                attached = False
                detachments += 1
            else:
                draw = rng.random()
                if draw < 0.66:
                    x += 1.0; forward += 1
                elif draw < 0.78:
                    x -= 1.0; backward += 1
                energy += 1.2

        elif mode == "protein_motor":
            # Energy-coupled stepping; probabilities are illustrative.
            draw = rng.random()
            if draw < 0.72:
                x += 1.0; forward += 1; energy += 1.0
            elif draw < 0.84:
                x -= 1.0; backward += 1; energy += 0.25
            else:
                energy += 0.4  # pause/stall attempt

        elif mode == "shape_coupled":
            # Alternating conformations; only some cycles couple to translation.
            if rng.random() < 0.5:
                shape *= -1
                energy += 0.8
                if shape == 1 and rng.random() < 0.62:
                    x += 1.0; forward += 1
                elif shape == -1 and rng.random() < 0.18:
                    x -= 1.0; backward += 1
        else:
            raise ValueError(f"Unknown mode: {mode}")

    directionality = (forward - backward) / max(1, forward + backward)
    return Result(mode, steps, x, x / max(1, steps), directionality,
                  detachments, energy, switches)


def simulate_adaptive(steps: int, rng: random.Random) -> Result:
    """Toy controller alternates modes in two abstract environmental regimes."""
    x = 0.0
    forward = backward = detachments = switches = 0
    energy = 0.0
    current = "surface_walker"
    for i in range(steps):
        environment = "track" if (i // 250) % 2 == 0 else "confined"
        desired = "surface_walker" if environment == "track" else "shape_coupled"
        if desired != current:
            current = desired
            switches += 1
        one = simulate(current, 1, rng)
        x += one.displacement
        energy += one.energy_units
        detachments += one.detachments
        if one.displacement > 0:
            forward += 1
        elif one.displacement < 0:
            backward += 1
    directionality = (forward - backward) / max(1, forward + backward)
    return Result("adaptive_toy", steps, x, x / max(1, steps),
                  directionality, detachments, energy, switches)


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
