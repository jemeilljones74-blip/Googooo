from __future__ import annotations

import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path


def export_stl_from_scad(scad_path: str | Path, stl_path: str | Path,
                         openscad_executable: str | None = None) -> dict:
    """Render SCAD to STL and verify it can be reopened as a non-empty mesh."""
    source = Path(scad_path).expanduser().resolve()
    target = Path(stl_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    executable = openscad_executable or shutil.which("openscad")
    if not executable:
        raise RuntimeError("STL generation requires OpenSCAD installed and available on PATH.")
    target.parent.mkdir(parents=True, exist_ok=True)
    executable_path = shutil.which(str(executable)) or str(Path(executable).expanduser().resolve())
    completed = subprocess.run([executable_path, "-o", str(target), str(source)],
                               cwd=source.parent, capture_output=True, text=True, check=False)
    if completed.returncode != 0 or not target.is_file() or target.stat().st_size == 0:
        raise RuntimeError("OpenSCAD STL generation failed: " + completed.stderr[-4000:])
    try:
        import open3d as o3d
    except ImportError as exc:
        raise RuntimeError("STL verification requires Open3D: pip install -e '.[geometry]'") from exc
    mesh = o3d.io.read_triangle_mesh(str(target), enable_post_processing=True)
    if mesh.is_empty() or len(mesh.vertices) < 3 or len(mesh.triangles) < 1:
        raise ValueError("Generated STL could not be reopened as a non-empty triangle mesh.")
    if not all(math.isfinite(float(coordinate)) for vertex in mesh.vertices for coordinate in vertex):
        raise ValueError("Generated STL contains non-finite vertex coordinates.")
    mesh.compute_triangle_normals()
    bounds_extent = mesh.get_axis_aligned_bounding_box().get_extent()
    normals_finite = all(math.isfinite(float(coordinate)) for normal in mesh.triangle_normals for coordinate in normal)
    report = {
        "source_scad": source.name,
        "stl_file": target.name,
        "stl_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "file_size_bytes": target.stat().st_size,
        "vertex_count": int(len(mesh.vertices)),
        "triangle_count": int(len(mesh.triangles)),
        "bounds_extent_model_units": [float(value) for value in bounds_extent],
        "triangle_normals_count": int(len(mesh.triangle_normals)),
        "triangle_normals_finite": bool(normals_finite),
        "watertight": bool(mesh.is_watertight()),
        "edge_manifold": bool(mesh.is_edge_manifold(allow_boundary_edges=False)),
        "self_intersecting": bool(mesh.is_self_intersecting()),
        "reopen_verified": True,
        "manufacturing_release_authorized": False,
    }
    report_path = target.with_suffix(".verification.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
