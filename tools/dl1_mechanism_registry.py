"""DL1.15 evidence-grounded molecular locomotion mechanism registry.

This module classifies published mechanism families. It is not a molecular
simulation, wet-lab protocol, sequence designer, or biological predictor.
"""
from __future__ import annotations

from typing import Any

MECHANISMS: tuple[dict[str, Any], ...] = (
    {
        "id": "DNA_STRAND_DISPLACEMENT",
        "class": "synthetic DNA walker",
        "track": "nucleic-acid footholds",
        "attachment_cycle": "hybridization and toehold-mediated strand displacement",
        "energy_source": "chemical free-energy change from fuel-strand hybridization",
        "directionality_source": "track asymmetry and ordered fuel/strand-displacement steps",
        "detachment_risk": "loss of all track contacts can release walker from track",
        "autonomy": "depends on design; externally fueled and autonomous variants exist",
        "evidence_level": "published experimental mechanism family",
        "source_ids": ["doi:10.1016/j.isci.2024.109453", "doi:10.1021/acs.chemrev.5b00146"],
    },
    {
        "id": "DNA_ENZYME_FUELED_WALKER",
        "class": "synthetic DNA walker",
        "track": "sequence-defined nucleic-acid footholds",
        "attachment_cycle": "selective foot release and reattachment coupled to enzymatic fuel processing",
        "energy_source": "chemical free energy from fuel-strand reaction/hydrolysis",
        "directionality_source": "kinetic gating, track design, and irreversible fuel processing",
        "detachment_risk": "loss of all simultaneous foothold contacts",
        "autonomy": "autonomous operation demonstrated in selected designs",
        "evidence_level": "published experimental mechanism family",
        "source_ids": ["doi:10.1002/anie.202400495", "doi:10.1016/j.isci.2024.109453"],
    },
    {
        "id": "PROTEIN_MOTOR",
        "class": "biological motor protein",
        "track": "polar microtubule or actin filament",
        "attachment_cycle": "regulated motor-domain binding and unbinding",
        "energy_source": "ATP hydrolysis coupled to conformational transitions",
        "directionality_source": "track polarity, mechanochemical cycle, and coordinated motor domains",
        "detachment_risk": "finite processivity; dissociation competes with forward stepping",
        "autonomy": "cellular motor cycle operates without externally added instruction strands",
        "evidence_level": "established biological mechanism family",
        "source_ids": ["doi:10.1038/s41580-024-00780-6", "doi:10.1016/j.ceb.2008.12.002"],
    },
    {
        "id": "DNA_PROGRAMMED_MOTOR_HYBRID",
        "class": "DNA-regulated protein motor assembly",
        "track": "microtubule network",
        "attachment_cycle": "DNA strand displacement regulates coupling/organization of motor complexes",
        "energy_source": "ATP hydrolysis by motor proteins",
        "directionality_source": "motor polarity and DNA-programmed network connectivity",
        "detachment_risk": "depends on motor-track and DNA-linker lifetimes",
        "autonomy": "hybrid system; DNA inputs can externally regulate assembly",
        "evidence_level": "published experimental mechanism family",
        "source_ids": ["pmid:25586498"],
    },
)


def list_mechanisms() -> dict[str, Any]:
    """Return a copy-safe catalog and explicit comparison dimensions."""
    return {
        "milestone": "DL1.15",
        "mechanisms": [dict(item) for item in MECHANISMS],
        "comparison_dimensions": [
            "track", "attachment_cycle", "energy_source",
            "directionality_source", "detachment_risk", "autonomy",
        ],
        "scope": (
            "Evidence-grounded qualitative taxonomy only. Entries are mechanism "
            "families, not parameterized simulations or build instructions."
        ),
    }


def compare_mechanisms(first_id: str, second_id: str) -> dict[str, Any]:
    """Compare two known mechanism families without ranking unlike systems."""
    by_id = {item["id"]: item for item in MECHANISMS}
    if first_id not in by_id or second_id not in by_id:
        raise ValueError("unknown mechanism identifier")
    fields = (
        "class", "track", "attachment_cycle", "energy_source",
        "directionality_source", "detachment_risk", "autonomy",
    )
    a, b = by_id[first_id], by_id[second_id]
    return {
        "first": first_id,
        "second": second_id,
        "comparison": {
            field: {"first": a[field], "second": b[field], "same": a[field] == b[field]}
            for field in fields
        },
        "ranking": None,
        "note": "Qualitative distinctions only; no universal best mechanism is implied.",
    }
