from __future__ import annotations

import hashlib
import json
from pathlib import Path


def validate_triangle_mesh(mesh_path: str | Path, output_dir: str | Path) -> dict:
    """Run topology and bounds checks on a mesh using optional Open3D."""
    source = Path(mesh_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    try:
        import open3d as o3d
    except ImportError as exc:
        raise RuntimeError(
            "Mesh validation requires the optional geometry dependencies. "
            "Install with: pip install -e '.[geometry]'"
        ) from exc
    mesh = o3d.io.read_triangle_mesh(str(source), enable_post_processing=True)
    if mesh.is_empty() or len(mesh.vertices) == 0 or len(mesh.triangles) == 0:
        raise ValueError(f"Mesh is empty or contains no triangles: {source}")
    bounds = mesh.get_axis_aligned_bounding_box()
    extent = bounds.get_extent()
    report = {
        "source_mesh": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "format": source.suffix.lower().lstrip("."),
        "vertex_count": int(len(mesh.vertices)),
        "triangle_count": int(len(mesh.triangles)),
        "bounds_extent_model_units": [float(value) for value in extent],
        "watertight": bool(mesh.is_watertight()),
        "vertex_manifold": bool(mesh.is_vertex_manifold()),
        "edge_manifold": bool(mesh.is_edge_manifold(allow_boundary_edges=False)),
        "self_intersecting": bool(mesh.is_self_intersecting()),
        "coordinate_units": "unknown_unless_independently_calibrated",
        "manufacturing_status": "not_approved_by_automated_mesh_checks",
        "limitations": [
            "Topology checks do not establish dimensional accuracy or material suitability.",
            "Mesh units are inherited from the source and are not inferred.",
            "Watertightness alone does not establish engineering or manufacturing readiness."
        ]
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "mesh_validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
