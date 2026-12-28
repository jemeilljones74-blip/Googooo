"""Deterministic state transitions for the LUMEN-DL1 software prototype.

This is an event-driven software model, not a biological kinetics predictor.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import hashlib
import json
from typing import Any


@dataclass(frozen=True)
class DL1State:
    motor_track_position: float = 0.0
    dna_contour_coordinate: float = 0.0
    dna_center_of_mass: float = 0.0
    shape_state: str = "straight"
    attached: bool = True
    detachment_events: int = 0
    attachment_events: int = 0
    controller_mode: str = "motor"


class EventLog:
    def __init__(self, seed: int, config_id: str):
        self.seed = int(seed)
        self.config_id = config_id
        self.events: list[dict[str, Any]] = []

    def append(self, event_type: str, **details: Any) -> None:
        self.events.append({"index": len(self.events), "event_type": event_type, **details})

    def to_json(self) -> str:
        return json.dumps({"seed": self.seed, "configuration_id": self.config_id,
                           "events": self.events}, sort_keys=True, separators=(",", ":"))

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.to_json().encode("utf-8")).hexdigest()


def configuration_id(config: dict[str, Any]) -> str:
    raw = json.dumps(config, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def attachment_transition(state: DL1State, *, attached: bool, tick: int,
                          seed: int, config_id: str, log: EventLog) -> DL1State:
    if attached == state.attached:
        log.append("attachment_unchanged", tick=tick, attached=attached)
        return state
    updated = replace(state, attached=attached,
                      attachment_events=state.attachment_events + int(attached),
                      detachment_events=state.detachment_events + int(not attached))
    log.append("attached" if attached else "detached", tick=tick, seed=seed,
               configuration_id=config_id)
    return updated


def conformation_transition(state: DL1State, *, shape_state: str, tick: int,
                            seed: int, config_id: str, log: EventLog) -> DL1State:
    if not isinstance(shape_state, str) or not shape_state.strip():
        raise ValueError("shape_state must be a non-empty string")
    updated = replace(state, shape_state=shape_state)
    log.append("shape_changed", tick=tick, shape_state=shape_state)
    return updated


def controller_switch(state: DL1State, *, prior_mode: str, next_mode: str,
                      tick: int, seed: int, config_id: str, log: EventLog) -> DL1State:
    if prior_mode != state.controller_mode:
        raise ValueError("prior controller mode does not match current state")
    if next_mode not in {"motor", "shape"}:
        raise ValueError("unsupported controller mode")
    updated = replace(state, controller_mode=next_mode)
    log.append("controller_switched", tick=tick, prior_mode=prior_mode, next_mode=next_mode)
    return updated


def locomotion_step(state: DL1State, *, mover: str, direction: int, step_size: float,
                    tick: int, seed: int, config_id: str, log: EventLog) -> DL1State:
    if mover not in {"dna", "protein_motor", "walker"}:
        raise ValueError("mover must be dna, protein_motor, or walker")
    if isinstance(direction, bool) or direction not in {-1, 0, 1}:
        raise ValueError("direction must be -1, 0, or 1")
    if isinstance(step_size, bool) or not isinstance(step_size, (int, float)) or step_size <= 0:
        raise ValueError("step_size must be a positive number")
    if mover in {"protein_motor", "walker"} and not state.attached:
        log.append("blocked_detached", tick=tick, mover=mover, direction=direction)
        return state
    delta = float(direction) * float(step_size)
    if mover == "dna":
        updated = replace(state, dna_contour_coordinate=state.dna_contour_coordinate + delta)
    else:
        updated = replace(state, motor_track_position=state.motor_track_position + delta)
    log.append("movement_step", tick=tick, mover=mover, direction=direction, step_size=float(step_size))
    return updated
