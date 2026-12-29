"""DL1.31 evidence-graded kinesin-1 parameter registry.

Values are kept study-specific: do not merge results from different constructs,
assays, ATP concentrations, or loading conditions into one synthetic motor.
This module stores reported observations, not a calibrated kinetic model.
"""
from __future__ import annotations

from typing import Any


KINESIN1_STUDIES: list[dict[str, Any]] = [
    {
        "study_id": "Visscher_Schnitzer_Block_1999",
        "doi": "10.1038/22146",
        "construct": "single kinesin motor; study-specific preparation",
        "assay": "single-molecule optical-trap force clamp",
        "reported_step_nm": 8.0,
        "reported_atp_per_step": 1.0,
        "load_dependence": "increased load reduced maximum velocity and increased apparent Michaelis-Menten constant; stall force depended on ATP concentration",
        "conditions_required_for_reuse": [
            "ATP concentration", "applied load", "construct/preparation",
            "temperature", "buffer", "assay geometry"
        ],
        "not_reported_as_universal_constant": True,
    },
    {
        "study_id": "Schnitzer_Block_1997",
        "doi": "10.1038/41111",
        "construct": "single kinesin molecules; in-vitro motility",
        "assay": "single-molecule stepping and ATP-coupling analysis",
        "reported_step_nm": 8.0,
        "reported_atp_per_step": 1.0,
        "reported_typical_steps_before_release": 100,
        "conditions_required_for_reuse": [
            "ATP concentration", "motor construct", "track preparation",
            "temperature", "buffer", "run-length definition"
        ],
        "not_reported_as_universal_constant": True,
    },
    {
        "study_id": "Kojima_et_al_1997",
        "doi": "10.1016/S0006-3495(97)78231-6",
        "construct": "individual kinesin molecules",
        "assay": "optical-trapping nanometry",
        "reported_step_nm": 8.0,
        "reported_force_pN_approx": 7.0,
        "force_context": "maximum force reported in this study; not directly interchangeable with other assay estimates",
        "conditions_required_for_reuse": [
            "ATP concentration", "load protocol", "linkage compliance correction",
            "temperature", "buffer", "construct"
        ],
        "not_reported_as_universal_constant": True,
    },
]


def validate_study_registry(studies: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Check provenance and prevent unsupported cross-study pooling."""
    records = KINESIN1_STUDIES if studies is None else studies
    if not isinstance(records, list) or not records:
        raise ValueError("at least one study record is required")
    seen: set[str] = set()
    for item in records:
        required = {"study_id", "doi", "construct", "assay",
                    "conditions_required_for_reuse"}
        if not isinstance(item, dict) or not required.issubset(item):
            raise ValueError("study record is missing provenance fields")
        if item["study_id"] in seen:
            raise ValueError("duplicate study_id")
        seen.add(item["study_id"])
        if not item["doi"] or not item["construct"] or not item["assay"]:
            raise ValueError("study provenance fields cannot be blank")
        if not item["conditions_required_for_reuse"]:
            raise ValueError("reuse conditions must be listed")
    return {
        "study_count": len(records),
        "study_ids": sorted(seen),
        "cross_study_pooling_performed": False,
        "kinetic_model_fitted": False,
        "independent_validation_performed": False,
    }
