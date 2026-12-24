from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


def compare_registered_point_clouds(
    source_path: str | Path,
    reference_path: str | Path,
    output_dir: str | Path,
    max_correspondence_distance: float,
    coordinate_units: str,
    project_tolerance: float | None = None,
    voxel_size: float | None = None,
) -> dict:
    """Register source to reference and report surface deviation metrics.

    Both inputs must already use the same declared metric units. ICP is an
    alignment aid, not proof of correct survey control or construction compliance.
    """
    source = Path(source_path).expanduser().resolve()
    reference = Path(reference_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if not reference.is_file():
        raise FileNotFoundError(reference)
    if coordinate_units not in {"mm", "cm", "m", "in", "ft"}:
        raise ValueError("coordinate_units must be one of mm, cm, m, in, ft.")
    if not np.isfinite(max_correspondence_distance) or max_correspondence_distance <= 0:
        raise ValueError("max_correspondence_distance must be positive and finite.")
    if project_tolerance is not None and (not np.isfinite(project_tolerance) or project_tolerance <= 0):
        raise ValueError("project_tolerance must be positive and finite when supplied.")
    if voxel_size is not None and (not np.isfinite(voxel_size) or voxel_size <= 0):
        raise ValueError("voxel_size must be positive and finite when supplied.")
    try:
        import open3d as o3d
    except ImportError as exc:
        raise RuntimeError("Point-cloud comparison requires Open3D; install lumencad[geometry].") from exc

    src = o3d.io.read_point_cloud(str(source))
    ref = o3d.io.read_point_cloud(str(reference))
    if src.is_empty() or ref.is_empty():
        raise ValueError("Both point clouds must contain points.")
    if voxel_size:
        src = src.voxel_down_sample(float(voxel_size))
        ref = ref.voxel_down_sample(float(voxel_size))
    if src.is_empty() or ref.is_empty():
        raise ValueError("Point clouds are empty after downsampling.")

    result = o3d.pipelines.registration.registration_icp(
        src, ref, float(max_correspondence_distance), np.eye(4),
        o3d.pipelines.registration.TransformationEstimationPointToPoint(),
    )
    aligned = src.transform(result.transformation.copy())
    distances = np.asarray(aligned.compute_point_cloud_distance(ref), dtype=np.float64)
    if distances.size == 0 or not np.isfinite(distances).all():
        raise ValueError("Surface distance calculation produced no finite results.")
    stats = {
        "mean_absolute_deviation": float(np.mean(np.abs(distances))),
        "root_mean_square_deviation": float(np.sqrt(np.mean(np.square(distances)))),
        "p95_absolute_deviation": float(np.percentile(np.abs(distances), 95)),
        "maximum_absolute_deviation": float(np.max(np.abs(distances))),
        "evaluated_source_points": int(distances.size),
    }
    fitness = float(result.fitness)
    report = {
        "source": {"filename": source.name, "sha256": hashlib.sha256(source.read_bytes()).hexdigest()},
        "reference": {"filename": reference.name, "sha256": hashlib.sha256(reference.read_bytes()).hexdigest()},
        "coordinate_units": coordinate_units,
        "registration": {
            "algorithm": "Open3D point-to-point ICP",
            "transformation_source_to_reference": np.asarray(result.transformation).tolist(),
            "fitness": fitness,
            "inlier_rmse": float(result.inlier_rmse),
            "max_correspondence_distance": float(max_correspondence_distance),
            "voxel_size": float(voxel_size) if voxel_size else None,
        },
        "surface_deviation_source_to_reference": stats,
        "project_tolerance": float(project_tolerance) if project_tolerance is not None else None,
        "conformance_status": "not_assessed_no_project_tolerance" if project_tolerance is None else "requires_qualified_review_and_registration_acceptance",
        "limitations": [
            "ICP can converge to a locally plausible but incorrect alignment; survey control and overlap must be reviewed.",
            "Distances are one-way source-to-reference nearest-neighbor distances, not symmetric Hausdorff distance.",
            "Point density, occlusion, outliers, and capture coverage affect results.",
            "No building-code, structural-safety, or construction-acceptance determination is made.",
        ],
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "deviation_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report