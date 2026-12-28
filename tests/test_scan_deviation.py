import pytest

from lumencad.scan_deviation import summarize_deviation_distances


def test_deviation_summary_passes_when_all_points_within_limit():
    report = summarize_deviation_distances([0.01, 0.02, 0.03], 0.05)
    assert report["status"] == "WITHIN_ENTERED_DEVIATION_LIMIT"
    assert report["points_within_tolerance"] == 3
    assert report["points_outside_tolerance"] == 0
    assert report["unit"] == "mm"


def test_deviation_summary_flags_points_outside_limit():
    report = summarize_deviation_distances([0.01, 0.2, 0.3], 0.1)
    assert report["status"] == "DEVIATION_LIMIT_EXCEEDED"
    assert report["points_outside_tolerance"] == 2
    assert report["maximum_deviation_mm"] == pytest.approx(0.3)


@pytest.mark.parametrize("values,tolerance", [([], 0.1), ([float("nan")], 0.1), ([-0.1], 0.1), ([0.1], -1)])
def test_deviation_summary_rejects_invalid_inputs(values, tolerance):
    with pytest.raises(ValueError):
        summarize_deviation_distances(values, tolerance)


def test_end_to_end_scan_to_mesh_deviation_map(tmp_path):
    o3d = pytest.importorskip("open3d")
    import numpy as np
    from lumencad.scan_deviation import compare_scan_to_cad_mesh

    mesh = o3d.geometry.TriangleMesh()
    mesh.vertices = o3d.utility.Vector3dVector(
        np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype=float)
    )
    mesh.triangles = o3d.utility.Vector3iVector(np.array([[0, 1, 2]], dtype=int))
    mesh.compute_triangle_normals()
    mesh.compute_vertex_normals()
    scan = o3d.geometry.PointCloud()
    scan.points = o3d.utility.Vector3dVector(
        np.array([[0.25, 0.25, 0.02], [0.25, 0.25, 0.20]], dtype=float)
    )
    mesh_path = tmp_path / "reference.stl"
    scan_path = tmp_path / "scan.ply"
    output_path = tmp_path / "deviation.ply"
    assert o3d.io.write_triangle_mesh(str(mesh_path), mesh)
    assert o3d.io.write_point_cloud(str(scan_path), scan)

    report = compare_scan_to_cad_mesh(
        scan_path, mesh_path, output_path, tolerance_mm=0.05, coordinate_unit="mm"
    )
    assert report["point_count"] == 2
    assert report["points_within_tolerance"] == 1
    assert report["points_outside_tolerance"] == 1
    assert report["maximum_deviation_mm"] == pytest.approx(0.20, abs=1e-5)
    assert output_path.is_file() and output_path.stat().st_size > 0
