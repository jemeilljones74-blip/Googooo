"""Deterministic scenario runner for the LUMEN-DL1 modular state prototype.

This runner applies prescribed software events. It is not a biological kinetics
model and makes no calibrated or predictive claims.
"""
from __future__ import annotations

from dataclasses import asdict
import json
from typing import Any

from tools.dl1_modular_state import (
    DL1State, EventLog, attachment_transition, conformation_transition,
    controller_switch, configuration_id, locomotion_step,
)


def run_scenario(
    events: list[dict[str, Any]], *, seed: int = 1,
    initial_state: DL1State | None = None,
) -> dict[str, Any]:
    """Run ordered event dictionaries and return separated coordinates.

    Supported event types: attach, detach, shape, move, switch.
    A move event requires mover (dna/protein_motor/walker) and direction
    (-1/0/1); optional step_size defaults to 1.0.
    """
    config = {"runner": "dl1.09b", "events": events}
    config_id = configuration_id(config)
    log = EventLog(seed, config_id)
    state = initial_state or DL1State()

    for tick, item in enumerate(events):
        kind = item.get("type")
        if kind == "attach":
            state = attachment_transition(
                state, attached=True, tick=tick, seed=seed,
                config_id=config_id, log=log,
            )
        elif kind == "detach":
            state = attachment_transition(
                state, attached=False, tick=tick, seed=seed,
                config_id=config_id, log=log,
            )
        elif kind == "shape":
            state = conformation_transition(
                state, shape_state=item["shape"], tick=tick, seed=seed,
                config_id=config_id, log=log,
            )
        elif kind == "move":
            state = locomotion_step(
                state, mover=item["mover"], direction=item["direction"],
                step_size=item.get("step_size", 1.0), tick=tick, seed=seed,
                config_id=config_id, log=log,
            )
        elif kind == "switch":
            state = controller_switch(
                state, prior_mode=item["from"], next_mode=item["to"],
                tick=tick, seed=seed, config_id=config_id, log=log,
            )
        else:
            raise ValueError(f"unsupported event at tick {tick}: {kind!r}")

    return {
        "seed": seed,
        "configuration_id": config_id,
        "state": asdict(state),
        "event_count": len(log.events),
        "event_log_sha256": log.digest,
        "event_log": json.loads(log.to_json())["events"],
        "interpretation": "prescribed-event software scenario; not biological prediction",
    }
