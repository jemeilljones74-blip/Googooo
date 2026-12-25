"""DL1.32 continuous-time stochastic kinesin-inspired stepping model.

A deliberately minimal, parameter-explicit CTMC/Gillespie model. Rates are
inputs, not inferred from the DL1.31 literature registry. The load-sharing
factor is a phenomenological symmetric transition-state approximation.
ATP is counted per stepping event as an explicit model assumption.
"""
from __future__ import annotations

import math
import random
from typing import Any


def simulate_motor(*, duration_s: float, initial_position_nm: float = 0.0,
                   initially_attached: bool = True, step_nm: float = 8.0,
                   forward_rate_s: float = 20.0,
                   backward_rate_s: float = 1.0,
                   attach_rate_s: float = 0.0,
                   detach_rate_s: float = 0.1,
                   atp_uM: float = 1000.0,
                   atp_km_uM: float = 50.0,
                   load_pN: float = 0.0,
                   kbt_pN_nm: float = 4.114,
                   seed: int = 1,
                   max_events: int = 1_000_000) -> dict[str, Any]:
    vals = (duration_s, step_nm, forward_rate_s, backward_rate_s,
            attach_rate_s, detach_rate_s, atp_uM, atp_km_uM,
            load_pN, kbt_pN_nm)
    if any(isinstance(v, bool) or not isinstance(v, (int, float))
           or not math.isfinite(v) for v in vals):
        raise ValueError("all numeric inputs must be finite numbers")
    if duration_s < 0 or step_nm <= 0 or min(forward_rate_s,
            backward_rate_s, attach_rate_s, detach_rate_s, atp_uM,
            atp_km_uM, load_pN) < 0 or kbt_pN_nm <= 0:
        raise ValueError("invalid negative parameter or non-positive scale")
    if atp_km_uM <= 0 or max_events <= 0:
        raise ValueError("atp_km_uM and max_events must be positive")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")

    rng = random.Random(seed)
    t, x, attached, atp_used = 0.0, float(initial_position_nm), initially_attached, 0
    events: list[dict[str, Any]] = []
    saturation = atp_uM / (atp_km_uM + atp_uM)
    exponent = load_pN * step_nm / (2.0 * kbt_pN_nm)
    if exponent > 700:
        raise ValueError("load too large for stable rate calculation")
    k_forward = forward_rate_s * saturation * math.exp(-exponent)
    k_backward = backward_rate_s * saturation * math.exp(exponent)

    while t < duration_s and len(events) < max_events:
        rates = (("attach", attach_rate_s),) if not attached else (
            ("forward", k_forward), ("backward", k_backward),
            ("detach", detach_rate_s))
        total = sum(rate for _, rate in rates)
        if total <= 0:
            break
        dt = rng.expovariate(total)
        if t + dt > duration_s:
            t = duration_s
            break
        t += dt
        pick = rng.random() * total
        chosen = rates[-1][0]
        for name, rate in rates:
            pick -= rate
            if pick <= 0:
                chosen = name
                break
        if chosen == "attach":
            attached = True
        elif chosen == "detach":
            attached = False
        elif chosen == "forward":
            x += step_nm
            atp_used += 1
        elif chosen == "backward":
            x -= step_nm
            atp_used += 1
        events.append({"time_s": t, "event": chosen,
                       "position_nm": x, "attached": attached,
                       "atp_used": atp_used})

    if len(events) >= max_events and t < duration_s:
        raise RuntimeError("max_events reached before duration; increase safety limit")
    return {
        "milestone": "DL1.32",
        "duration_s": duration_s,
        "final_time_s": t,
        "final_position_nm": x,
        "net_displacement_nm": x - initial_position_nm,
        "attached_at_end": attached,
        "event_count": len(events),
        "forward_steps": sum(e["event"] == "forward" for e in events),
        "backward_steps": sum(e["event"] == "backward" for e in events),
        "attachment_events": sum(e["event"] == "attach" for e in events),
        "detachment_events": sum(e["event"] == "detach" for e in events),
        "atp_used_model_count": atp_used,
        "effective_forward_rate_s": k_forward,
        "effective_backward_rate_s": k_backward,
        "events": events,
        "assumptions": {
            "continuous_time_markov_process": True,
            "symmetric_transition_state_load_factor": True,
            "atp_consumed_per_step": True,
            "detached_motor_can_reattach": attach_rate_s > 0,
            "physical_parameter_calibration": False,
            "biological_validation": False,
        },
    }
