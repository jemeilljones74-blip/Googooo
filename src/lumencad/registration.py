from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np


def register_corresponding_points(
    correspondence_path: str | Path,
    output_dir: str | Path,
) -> dict:
    """Rigidly register source points to reference points using known pairs.

    Input JSON: {"coordinate_units":"mm","source_points":[[x,y,z],...],
    "reference_points":[[x,y,z],...]}. At least three non-collinear
    corresponding points are required. No scale change is estimated.
    """
    path = Path(correspondence_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Correspondence input must be readable JSON.") from exc
    units = data.get("coordinate_units")
    if units not in {"mm", "cm", "m", "in", "ft"}:
        raise ValueError("coordinate_units must be explicitly declared.")
    try:
        source = np.asarray(data["source_points"], dtype=np.float64)
        target = np.asarray(data["reference_points"], dtype=np.float64)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("source_points and reference_points must be numeric Nx3 arrays.") from exc
    if source.ndim != 2 or target.ndim != 2 or source.shape != target.shape or source.shape[1:] != (3,):
        raise ValueError("source_points and reference_points must have identical Nx3 shapes.")
    if len(source) < 3:
        raise ValueError("At least three corresponding points are required.")
    if not np.isfinite(source).all() or not np.isfinite(target).all():
        raise ValueError("Correspondence coordinates must be finite.")
    src_center = source.mean(axis=0)
    dst_center = target.mean(axis=0)
    src_zero = source - src_center
    dst_zero = target - dst_center
    if np.linalg.matrix_rank(src_zero, tol=1e-10) < 2 or np.linalg.matrix_rank(dst_zero, tol=1e-10) < 2:
        raise ValueError("Corresponding points must span at least a plane; collinear sets are degenerate.")
    covariance = src_zero.T @ dst_zero
    u, _singular, vt = np.linalg.svd(covariance)
    correction = np.eye(3)
    correction[2, 2] = np.linalg.det(u @ vt)
    rotation = u @ correction @ vt
    translation = dst_center - rotation @ src_center
    transformed = (rotation @ source.T).T + translation
    residuals = np.linalg.norm(transformed - target, axis=1)
    rms = float(np.sqrt(np.mean(residuals ** 2)))
    transform = np.eye(4)
    transform[:3, :3] = rotation
    transform[:3, 3] = translation
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "registered_correspondences.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["point_index", "registered_x", "registered_y", "registered_z",
                         "reference_x", "reference_y", "reference_z", "residual"])
        for i, (p, q, err) in enumerate(zip(transformed, target, residuals)):
            writer.writerow([i, *p.tolist(), *q.tolist(), float(err)])
    result = {
        "method": "rigid_known_correspondence_kabsch_svd",
        "coordinate_units": units,
        "correspondence_count": int(len(source)),
        "scale_estimated": False,
        "transformation_source_to_reference": transform.tolist(),
        "rotation_determinant": float(np.linalg.det(rotation)),
        "translation": translation.tolist(),
        "residuals": residuals.tolist(),
        "rms_residual": rms,
        "maximum_residual": float(residuals.max()),
        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "outputs": ["registered_correspondences.csv", "registration_report.json"],
        "status": "registered_from_operator_supplied_correspondences_requires_control_point_review",
        "limitations": [
            "Correspondence identity and survey quality are supplied by the operator and are not independently verified.",
            "Rigid transform assumes both datasets share scale and units; no scale correction is estimated.",
            "Three non-collinear points are the mathematical minimum; more well-distributed control points improve redundancy.",
            "Residuals measure fit to supplied pairs, not global scan accuracy or construction tolerance.",
        ],
    }
    (out / "registration_report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
