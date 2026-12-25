"""Coordinate-semantic adapter for the legacy LUMEN-DL1 simulator.

The legacy simulator's scalar displacement is dimensionless and mode-dependent.
This adapter preserves that value without asserting that unlike modes share a
physical coordinate or that any output is a calibrated biological observable.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

try:  # package import in tests; script-style fallback for direct execution
    from .dl1_locomotion_sim import Result
except ImportError:  # pragma: no cover - exercised by script-style environments
    from dl1_locomotion_sim import Result

LegacySemantic = Literal[
    "polymer_displacement_proxy",
    "walker_track_displacement_proxy",
    "motor_track_displacement_proxy",
    "shape_coupled_displacement_proxy",
    "mixed_adaptive_displacement_proxy",
]


@dataclass(frozen=True)
class LegacyObservation:
    mode: str
    steps: int
    legacy_displacement: float
    semantic: LegacySemantic
    coordinate_specific_displacement: float | None
    velocity_proxy: float
    directionality: float
    energy_cost_proxy: float
    comparable_with_other_modes: bool
    interpretation: str


_SEMANTICS: dict[str, tuple[LegacySemantic, bool, str]] = {
    "self_translocation": (
        "polymer_displacement_proxy", True,
        "Legacy polymer displacement proxy; not resolved into DNA center-of-mass versus contour coordinates.",
    ),
    "surface_walker": (
        "walker_track_displacement_proxy", True,
        "Legacy walker track-position proxy; not DNA translation.",
    ),
    "protein_motor": (
        "motor_track_displacement_proxy", True,
        "Legacy protein-motor track-position proxy; not DNA translation.",
    ),
    "shape_coupled": (
        "shape_coupled_displacement_proxy", True,
        "Legacy shape-coupled displacement proxy; coupling rule is illustrative and uncalibrated.",
    ),
    "adaptive_toy": (
        "mixed_adaptive_displacement_proxy", False,
        "Aggregates walker and shape-coupled ticks; no single coordinate interpretation is valid.",
    ),
}


def adapt_legacy_result(result: Result) -> LegacyObservation:
    """Name the legacy scalar's mode-specific meaning without cross-mode ranking."""
    try:
        semantic, within_mode_comparable, interpretation = _SEMANTICS[result.mode]
    except KeyError as exc:
        raise ValueError(f"unsupported legacy mode: {result.mode}") from exc

    coordinate_value = None if result.mode == "adaptive_toy" else result.displacement
    return LegacyObservation(
        mode=result.mode,
        steps=result.steps,
        legacy_displacement=result.displacement,
        semantic=semantic,
        coordinate_specific_displacement=coordinate_value,
        velocity_proxy=result.velocity,
        directionality=result.directionality,
        energy_cost_proxy=result.energy_units,
        comparable_with_other_modes=False,
        interpretation=interpretation,
    )


def adapt_legacy_results(results: list[Result]) -> list[LegacyObservation]:
    """Adapt a batch; deliberately provides no cross-mode ranking or sorting."""
    return [adapt_legacy_result(result) for result in results]
