from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np


def _read_xyz_csv(path: Path) -> np.ndarray:
    """Read a point cloud CSV with case-insensitive x,y,z column names."""
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("Source cloud CSV must have a header with x, y, and z columns.")
        columns = {name.strip().lower(): name for name in reader.fieldnames if name}
        if not {"x", "y", "z"}.issubset(columns):
            raise ValueError("Source cloud CSV must contain x, y, and z columns.")
        points = []
        try:
            for row_number, row in enumerate(reader, start=2):
                points.append([float(row[columns[axis]]) for axis in ("x", "y", "z")])
        except (TypeError, ValueError, KeyError) as exc:
            raise ValueError(f"Source cloud CSV contains invalid XYZ data near row {row_number}.") from exc
    cloud = np.asarray(points, dtype=np.float64)
    if cloud.ndim != 2 or cloud.shape[1:] != (3,) or len(cloud) == 0:
        raise ValueError("Source cloud CSV must contain at least one XYZ point.")
    if not np.isfinite(cloud).all():
        raise ValueError("Source cloud coordinates must be finite.")
    return cloud


def _write_ascii_ply(path: Path, points: np.ndarray) -> None:
    with path.open("w", encoding="ascii", newline="\n") as handle:
        handle.write("ply\nformat ascii 1.0\n")
        handle.write(f"element vertex {len(points)}\n")
        handle.write("property double x\nproperty double y\nproperty double z\n")
        handle.write("end_header\n")
        for x, y, z in points:
            handle.write(f"{x:.12g} {y:.12g} {z:.12g}\n")


def register_corresponding_points(
    correspondence_path: str | Path,
    output_dir: str | Path,
    source_cloud_csv: str | Path | None = None,
) -> dict:
    """Rigidly register known point pairs and optionally transform a full XYZ CSV cloud.

    Input JSON requires coordinate_units, source_points and reference_points.
    Optional source_cloud_csv points to a CSV with x,y,z columns; relative paths
    are resolved against the correspondence JSON directory. No scale is fitted.
    """
    path = Path(correspondence_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Correspondence input must be readable JSON.") from exc
    if not isinstance(data, dict):
        raise ValueError("Correspondence input must be a JSON object.")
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

    # Column-vector convention: q = R p + t. For H = X_centered.T @ Y_centered,
    # H = U S V^T and the proper rotation is V diag(1,1,det(V U^T)) U^T.
    covariance = src_zero.T @ dst_zero
    u, _singular, vt = np.linalg.svd(covariance)
    correction = np.eye(3)
    correction[2, 2] = np.linalg.det(vt.T @ u.T)
    rotation = vt.T @ correction @ u.T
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

    outputs = ["registered_correspondences.csv", "registration_report.json"]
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
        "status": "registered_from_operator_supplied_correspondences_requires_control_point_review",
        "limitations": [
            "Correspondence identity and survey quality are supplied by the operator and are not independently verified.",
            "Rigid transform assumes both datasets share scale and units; no scale correction is estimated.",
            "Three non-collinear points are the mathematical minimum; more well-distributed control points improve redundancy.",
            "Residuals measure fit to supplied pairs, not global scan accuracy or construction tolerance.",
        ],
    }

    cloud_spec = source_cloud_csv if source_cloud_csv is not None else data.get("source_cloud_csv")
    if cloud_spec is not None:
        if not isinstance(cloud_spec, str) or not cloud_spec.strip():
            raise ValueError("source_cloud_csv must be a non-empty path string when supplied.")
        cloud_path = Path(cloud_spec).expanduser()
        if not cloud_path.is_absolute():
            cloud_path = path.parent / cloud_path
        cloud_path = cloud_path.resolve()
        cloud = _read_xyz_csv(cloud_path)
        registered_cloud = (rotation @ cloud.T).T + translation
        cloud_csv = out / "registered_source_cloud.csv"
        with cloud_csv.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["x", "y", "z"])
            writer.writerows(registered_cloud.tolist())
        cloud_ply = out / "registered_source_cloud.ply"
        _write_ascii_ply(cloud_ply, registered_cloud)
        result["source_cloud"] = {
            "input": str(cloud_path),
            "point_count": int(len(cloud)),
            "source_sha256": hashlib.sha256(cloud_path.read_bytes()).hexdigest(),
            "registered_csv": cloud_csv.name,
            "registered_ply": cloud_ply.name,
            "coordinate_units": units,
        }
        outputs.extend([cloud_csv.name, cloud_ply.name])
    else:
        result["source_cloud"] = None

    result["outputs"] = outputs
    (out / "registration_report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
