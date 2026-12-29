"""DL1.21 one-at-a-time parameter sensitivity diagnostics.

Consumes externally generated baseline and perturbed model outputs. It does not
run a physical model, infer causal biology, or convert synthetic data to evidence.
"""
from __future__ import annotations

from typing import Any


def analyze_sensitivity(
    baseline_parameters: dict[str, float],
    baseline_outputs: dict[str, float],
    perturbations: list[dict[str, Any]],
) -> dict[str, Any]:
    if not baseline_parameters or not baseline_outputs:
        raise ValueError("baseline parameters and outputs are required")
    for group_name, values in (("baseline_parameters", baseline_parameters),
                               ("baseline_outputs", baseline_outputs)):
        for key, value in values.items():
            if not isinstance(key, str) or not key:
                raise ValueError(f"{group_name} keys must be nonempty strings")
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{group_name}.{key} must be numeric")
    if not perturbations:
        raise ValueError("at least one perturbation is required")

    results = []
    seen = set()
    for index, item in enumerate(perturbations):
        required = ("parameter", "perturbed_value", "outputs", "scenario_id")
        missing = [key for key in required if key not in item]
        if missing:
            raise ValueError(f"perturbation {index} missing: {', '.join(missing)}")
        parameter = item["parameter"]
        if parameter not in baseline_parameters:
            raise ValueError(f"unknown parameter: {parameter}")
        if parameter in seen:
            raise ValueError(f"one-at-a-time input repeats parameter: {parameter}")
        seen.add(parameter)
        new_value = item["perturbed_value"]
        if isinstance(new_value, bool) or not isinstance(new_value, (int, float)):
            raise ValueError("perturbed_value must be numeric")
        old_value = baseline_parameters[parameter]
        delta = float(new_value) - float(old_value)
        if delta == 0:
            raise ValueError("perturbed parameter must differ from baseline")
        outputs = item["outputs"]
        if set(outputs) != set(baseline_outputs):
            raise ValueError("perturbed outputs must match baseline output keys")
        for key, value in outputs.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"output {key} must be numeric")
            base = float(baseline_outputs[key])
            change = float(value) - base
            elasticity = None
            if base != 0 and old_value != 0:
                elasticity = (change / base) / (delta / float(old_value))
            results.append({
                "scenario_id": item["scenario_id"],
                "parameter": parameter,
                "output": key,
                "baseline_parameter": float(old_value),
                "perturbed_parameter": float(new_value),
                "parameter_change": delta,
                "baseline_output": base,
                "perturbed_output": float(value),
                "output_change": change,
                "absolute_output_change": abs(change),
                "local_elasticity": elasticity,
            })
    ranking = sorted(
        ({"parameter": p, "total_absolute_output_change": sum(
            x["absolute_output_change"] for x in results if x["parameter"] == p)}
         for p in seen),
        key=lambda x: x["total_absolute_output_change"], reverse=True,
    )
    return {
        "model": "DL1.21_one_at_a_time_sensitivity",
        "synthetic_or_external_inputs": True,
        "causal_biological_inference": False,
        "results": results,
        "descriptive_parameter_ranking": ranking,
        "interpretation": (
            "Ranking describes supplied perturbation scenarios only. It depends on "
            "the chosen perturbation sizes, output scales, and baseline; it is not "
            "a universal or causal importance ranking."
        ),
    }
