"""CAD-mesh to reconstructed-point-cloud deviation analysis.

Requires the optional Open3D geometry dependency. Distances are calculated from
scan points to the closest triangle surface on the reference CAD mesh.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence

import numpy as np


def summarize_deviation_distances(distances_mm: Sequence[float], tolerance_mm: float) -> dict:
    """Summarize finite non-negative point-to-surface distances in millimetres."""
    values = np.asarray(distances_mm, dtype=np.float64)
    if values.ndim != 1 or values.size == 0:
        raise ValueError("At least one point-to-surface distance is required")
    if not np.isfinite(values).all() or np.any(values < 0):
        raise ValueError("Deviation distances must be finite and non-negative")
    if isinstance(tolerance_mm, bool) or not math.isfinite(float(tolerance_mm)) or float(tolerance_mm) < 0:
        raise ValueError("tolerance_mm must be finite and non-negative")
    tolerance = float(tolerance_mm)
    outside = values > tolerance
    return {
        "schema": "LUMEN-CAD-scan-deviation-v1",
        "unit": "mm",
        "point_count": int(values.size),
        "mean_absolute_deviation_mm": float(np.mean(values)),
        "rms_deviation_mm": float(np.sqrt(np.mean(np.square(values)))),
        "p95_deviation_mm": float(np.percentile(values, 95)),
        "maximum_deviation_mm": float(np.max(values)),
        "tolerance_mm": tolerance,
        "points_within_tolerance": int(np.count_nonzero(~outside)),
        "points_outside_tolerance": int(np.count_nonzero(outside)),
        "within_tolerance_fraction": float(np.mean(~outside)),
        "status": "WITHIN_ENTERED_DEVIATION_LIMIT" if not np.any(outside) else "DEVIATION_LIMIT_EXCEEDED",
        "comparison_direction": "scan_points_to_reference_cad_mesh_surface",
        "limitations": [
            "The result is a geometric proximity comparison, not instrument-traceable metrology.",
            "Scan registration, scale, coverage, mesh tessellation, and reconstruction quality affect results.",
            "A point-to-surface comparison does not establish hidden geometry or certify manufacturing fitness.",
        ],
    }


def compare_scan_to_cad_mesh(
    scan_path: str | Path,
    mesh_path: str | Path,
    output_ply_path: str | Path,
    tolerance_mm: float,
    coordinate_unit: str = "mm",
) -> dict:
    """Compute closest-surface deviations and write a colored scan PLY.

    Scan and CAD mesh must already share a registered coordinate frame and the
    same declared coordinate unit. Supported units are mm, cm, m, and in.
    """
    factors = {"mm": 1.0, "cm": 10.0, "m": 1000.0, "in": 25.4}
    if coordinate_unit not in factors:
        raise ValueError("coordinate_unit must be one of: mm, cm, m, in")
    try:
        import open3d as o3d
    except ImportError as exc:
        raise RuntimeError("Install the optional geometry dependency: pip install 'lumencad[geometry]'") from exc

    scan_path, mesh_path = Path(scan_path), Path(mesh_path)
    scan = o3d.io.read_point_cloud(str(scan_path))
    mesh = o3d.io.read_triangle_mesh(str(mesh_path))
    if scan.is_empty() or len(scan.points) == 0:
        raise ValueError("The scan file contains no readable points")
    if mesh.is_empty() or len(mesh.triangles) == 0:
        raise ValueError("The reference CAD mesh contains no triangles")
    if not mesh.is_watertight():
        mesh_status = "open_or_non_watertight_mesh"
    else:
        mesh_status = "watertight_mesh"

    points = np.asarray(scan.points, dtype=np.float64)
    if not np.isfinite(points).all():
        raise ValueError("Scan contains non-finite coordinates")
    mesh_t = o3d.t.geometry.TriangleMesh.from_legacy(mesh)
    scene = o3d.t.geometry.RaycastingScene()
    scene.add_triangles(mesh_t)
    query_points = o3d.core.Tensor(points.astype(np.float32), dtype=o3d.core.Dtype.Float32)
    closest = scene.compute_closest_points(query_points)["points"].numpy().astype(np.float64)
    distances = np.linalg.norm(points - closest, axis=1) * factors[coordinate_unit]
    report = summarize_deviation_distances(distances, tolerance_mm)
    threshold = float(tolerance_mm)
    normalized = np.clip(distances / max(threshold, 1e-12), 0.0, 1.0)
    colors = np.column_stack((normalized, 1.0 - normalized, np.zeros_like(normalized)))
    colored = o3d.geometry.PointCloud()
    colored.points = o3d.utility.Vector3dVector(points)
    colored.colors = o3d.utility.Vector3dVector(colors)
    output = Path(output_ply_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    if not o3d.io.write_point_cloud(str(output), colored):
        raise RuntimeError("Open3D could not write the deviation-colored PLY")
    report.update({
        "scan_point_count": int(len(points)),
        "reference_mesh_triangle_count": int(len(mesh.triangles)),
        "reference_mesh_topology": mesh_status,
        "coordinate_unit_input": coordinate_unit,
        "scan_and_mesh_must_share_registered_frame": True,
        "colored_deviation_ply": output.name,
        "manufacturing_release_authorized": False,
    })
    return report
