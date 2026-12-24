from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


def analyze_mesh_geometry(
    mesh_path: str | Path,
    output_dir: str | Path,
    plane_distance: float = 0.01,
    min_plane_points: int = 100,
    max_planes: int = 12,
) -> dict:
    """Measure mesh extents/PCA axes and find candidate planar regions.

    Distances are expressed in the mesh's existing coordinate units.
    PCA axes are descriptive, not guaranteed engineering datums.
    """
    source = Path(mesh_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if not np.isfinite(plane_distance) or plane_distance <= 0:
        raise ValueError("plane_distance must be positive and finite.")
    if min_plane_points < 3 or max_planes < 1:
        raise ValueError("min_plane_points must be >= 3 and max_planes >= 1.")
    try:
        import open3d as o3d
    except ImportError as exc:
        raise RuntimeError(
            "Geometry analysis requires Open3D. Install with: pip install -e '.[geometry]'"
        ) from exc

    mesh = o3d.io.read_triangle_mesh(str(source), enable_post_processing=True)
    if mesh.is_empty() or len(mesh.vertices) < 3 or len(mesh.triangles) == 0:
        raise ValueError(f"Mesh is empty or has insufficient geometry: {source}")
    vertices = np.asarray(mesh.vertices, dtype=np.float64)
    if not np.isfinite(vertices).all():
        raise ValueError("Mesh contains non-finite vertex coordinates.")

    center = vertices.mean(axis=0)
    centered = vertices - center
    covariance = np.cov(centered, rowvar=False)
    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    order = np.argsort(eigenvalues)[::-1]
    eigenvalues = eigenvalues[order]
    axes = eigenvectors[:, order]
    if np.linalg.det(axes) < 0:
        axes[:, -1] *= -1
    projected = centered @ axes
    pca_min = projected.min(axis=0)
    pca_max = projected.max(axis=0)

    cloud = o3d.geometry.PointCloud()
    cloud.points = o3d.utility.Vector3dVector(vertices)
    remaining = cloud
    planes = []
    for index in range(max_planes):
        if len(remaining.points) < min_plane_points:
            break
        model, inliers = remaining.segment_plane(
            distance_threshold=float(plane_distance),
            ransac_n=3,
            num_iterations=1000,
        )
        if len(inliers) < min_plane_points:
            break
        a, b, c, d = [float(v) for v in model]
        norm = float(np.linalg.norm([a, b, c]))
        planes.append({
            "candidate_id": index,
            "normal_unit": [a / norm, b / norm, c / norm],
            "offset_model_units": d / norm,
            "inlier_vertex_count": int(len(inliers)),
            "inlier_fraction_of_remaining": float(len(inliers)) / len(remaining.points),
        })
        remaining = remaining.select_by_index(inliers, invert=True)

    report = {
        "source_mesh": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "vertex_count": int(len(vertices)),
        "triangle_count": int(len(mesh.triangles)),
        "coordinate_units": "inherited_unknown_unless_calibrated",
        "axis_aligned_bounds": {
            "minimum": vertices.min(axis=0).tolist(),
            "maximum": vertices.max(axis=0).tolist(),
            "extent": (vertices.max(axis=0) - vertices.min(axis=0)).tolist(),
        },
        "pca_principal_axes": axes.tolist(),
        "pca_variances": eigenvalues.tolist(),
        "pca_oriented_bounds": {
            "minimum": pca_min.tolist(),
            "maximum": pca_max.tolist(),
            "extent": (pca_max - pca_min).tolist(),
        },
        "planar_region_candidates": planes,
        "plane_detection": {
            "distance_threshold_model_units": float(plane_distance),
            "minimum_inlier_vertices": int(min_plane_points),
            "algorithm": "Open3D RANSAC plane segmentation",
        },
        "engineering_interpretation": "candidate measurements only; not semantic feature recognition or parametric CAD",
        "limitations": [
            "PCA axes depend on the sampled geometry and may not align with vehicle design datums.",
            "RANSAC planes are geometric candidates and are not identified as specific vehicle features.",
            "Mesh noise, occlusion, missing surfaces, and tessellation affect measurements.",
            "No physical scale is inferred; dimensions inherit source mesh units.",
        ],
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "geometry_analysis.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
