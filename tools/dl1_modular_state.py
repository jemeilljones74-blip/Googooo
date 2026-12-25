"""Typed, coordinate-safe state primitives for LUMEN-DL1.

This module is a software architecture prototype. It does not model molecular
forces, chemistry, or calibrated biological kinetics.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
import hashlib
import json
from typing import Any, Literal

ModuleName = Literal["attachment", "locomotion", "conformation", "controller"]
CoordinateFrame = Literal[
    "dna_center_of_mass",
    "motor_track_position",
    "dna_contour_coordinate",
    "none",
]


@dataclass(frozen=True)
class DL1State:
    """Immutable state snapshot; unlike coordinate frames are never summed."""
    dna_center_of_mass: float = 0.0
    motor_track_position: float = 0.0
    dna_contour_coordinate: float = 0.0
    attached: bool = True
    shape_state: str = "relaxed"
    conformation_transitions: int = 0
    attachment_events: int = 0
    detachment_events: int = 0
    forward_steps: int = 0
    backward_steps: int = 0
    pauses: int = 0
    controller_switches: int = 0


@dataclass(frozen=True)
class Event:
    tick: int
    module: ModuleName
    event_type: str
    coordinate_frame: CoordinateFrame
    delta: float | None
    prior_state: str
    next_state: str
    seed: int
    configuration_id: str


@dataclass
class EventLog:
    seed: int
    configuration_id: str
    events: list[Event] = field(default_factory=list)

    def append(self, event: Event) -> None:
        if event.seed != self.seed or event.configuration_id != self.configuration_id:
            raise ValueError("event provenance does not match event log")
        if self.events and event.tick < self.events[-1].tick:
            raise ValueError("event ticks must be nondecreasing")
        self.events.append(event)

    def to_json(self) -> str:
        return json.dumps(
            {"seed": self.seed, "configuration_id": self.configuration_id,
             "events": [asdict(event) for event in self.events]},
            sort_keys=True,
        )

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.to_json().encode("utf-8")).hexdigest()


def configuration_id(config: dict[str, Any]) -> str:
    """Stable identifier for a JSON-compatible model configuration."""
    payload = json.dumps(config, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def attachment_transition(
    state: DL1State, *, attached: bool, tick: int, seed: int,
    config_id: str, log: EventLog,
) -> DL1State:
    """Change occupancy only; this module never changes a coordinate."""
    if attached == state.attached:
        return state
    event_type = "attach" if attached else "detach"
    event = Event(tick, "attachment", event_type, "none", None,
                  "attached" if state.attached else "detached",
                  "attached" if attached else "detached", seed, config_id)
    log.append(event)
    return DL1State(**{
        **asdict(state),
        "attached": attached,
        "attachment_events": state.attachment_events + int(attached),
        "detachment_events": state.detachment_events + int(not attached),
    })


def conformation_transition(
    state: DL1State, *, shape_state: str, tick: int, seed: int,
    config_id: str, log: EventLog,
) -> DL1State:
    """Change shape descriptor only; no translation is implied."""
    if not shape_state:
        raise ValueError("shape_state must be a non-empty label")
    if shape_state == state.shape_state:
        return state
    log.append(Event(tick, "conformation", "shape_transition", "none", None,
                     state.shape_state, shape_state, seed, config_id))
    return DL1State(**{
        **asdict(state),
        "shape_state": shape_state,
        "conformation_transitions": state.conformation_transitions + 1,
    })


def locomotion_step(
    state: DL1State, *, mover: Literal["dna", "protein_motor", "walker"],
    direction: Literal[-1, 0, 1], tick: int, seed: int,
    config_id: str, log: EventLog, step_size: float = 1.0,
) -> DL1State:
    """Move exactly one named object in its own coordinate frame.

    Protein motors and surface walkers require attachment. DNA polymer
    translocation is represented separately and does not use motor occupancy.
    """
    if direction not in (-1, 0, 1):
        raise ValueError("direction must be -1, 0, or 1")
    if step_size <= 0:
        raise ValueError("step_size must be positive")
    if mover in ("protein_motor", "walker") and not state.attached:
        log.append(Event(tick, "locomotion", "blocked_detached", "none", None,
                         "detached", "detached", seed, config_id))
        return state

    frame: CoordinateFrame
    if mover == "dna":
        frame = "dna_contour_coordinate"
        field_name = "dna_contour_coordinate"
    elif mover == "protein_motor" or mover == "walker":
        frame = "motor_track_position"
        field_name = "motor_track_position"
    else:
        raise ValueError(f"unknown mover: {mover}")

    delta = direction * step_size
    prior = getattr(state, field_name)
    event_type = "pause" if direction == 0 else ("forward_step" if direction > 0 else "backward_step")
    log.append(Event(tick, "locomotion", event_type, frame, delta,
                     str(prior), str(prior + delta), seed, config_id))
    changes = {field_name: prior + delta}
    if direction > 0:
        changes["forward_steps"] = state.forward_steps + 1
    elif direction < 0:
        changes["backward_steps"] = state.backward_steps + 1
    else:
        changes["pauses"] = state.pauses + 1
    return DL1State(**{**asdict(state), **changes})


def controller_switch(
    state: DL1State, *, prior_mode: str, next_mode: str, tick: int,
    seed: int, config_id: str, log: EventLog,
) -> DL1State:
    if prior_mode == next_mode:
        return state
    log.append(Event(tick, "controller", "mode_switch", "none", None,
                     prior_mode, next_mode, seed, config_id))
    return DL1State(**{
        **asdict(state),
        "controller_switches": state.controller_switches + 1,
    })
