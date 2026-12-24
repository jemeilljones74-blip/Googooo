from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import numpy as np


def _read_cloud(path: Path) -> np.ndarray:
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError(f"{path.name}: CSV requires x,y,z headers.")
        fields = {field.strip().lower(): field for field in reader.fieldnames if field}
        if not {"x", "y", "z"}.issubset(fields):
            raise ValueError(f"{path.name}: CSV requires x,y,z headers.")
        rows = []
        for line, row in enumerate(reader, start=2):
            try:
                rows.append([float(row[fields[k]]) for k in ("x", "y", "z")])
            except (TypeError, ValueError, KeyError) as exc:
                raise ValueError(f"{path.name}: invalid XYZ values on row {line}.") from exc
    points = np.asarray(rows, dtype=np.float64)
    if points.ndim != 2 or points.shape[1:] != (3,) or len(points) == 0:
        raise ValueError(f"{path.name}: cloud must contain at least one XYZ point.")
    if not np.isfinite(points).all():
        raise ValueError(f"{path.name}: coordinates must be finite.")
    return points


def fuse_registered_clouds(manifest_path: str | Path, output_dir: str | Path) -> dict:
    """Concatenate clouds already registered into one explicitly declared frame."""
    manifest_file = Path(manifest_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not manifest_file.is_file():
        raise FileNotFoundError(manifest_file)
    try:
        manifest = json.loads(manifest_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Fusion manifest must be valid readable JSON.") from exc
    if not isinstance(manifest, dict):
        raise ValueError("Fusion manifest must be a JSON object.")
    units = manifest.get("coordinate_units")
    frame = manifest.get("coordinate_frame_id")
    clouds = manifest.get("clouds")
    if units not in {"mm", "cm", "m", "in", "ft"}:
        raise ValueError("coordinate_units must be explicitly declared.")
    if not isinstance(frame, str) or not frame.strip():
        raise ValueError("coordinate_frame_id must identify the common registered frame.")
    if not isinstance(clouds, list) or len(clouds) < 2:
        raise ValueError("At least two registered clouds are required.")
    names = [item.get("name") if isinstance(item, dict) else None for item in clouds]
    if any(not isinstance(name, str) or not name.strip() for name in names) or len(set(names)) != len(names):
        raise ValueError("Each cloud requires a unique non-empty name.")
    merged = []
    source_records = []
    for item in clouds:
        file_name = item.get("file")
        if not isinstance(file_name, str) or not file_name.strip():
            raise ValueError("Each cloud requires a non-empty CSV file path.")
        if item.get("coordinate_units") != units:
            raise ValueError(f"{item['name']}: coordinate_units must match the fusion manifest.")
        if item.get("coordinate_frame_id") != frame:
            raise ValueError(f"{item['name']}: coordinate_frame_id must match the fusion manifest.")
        path = Path(file_name).expanduser()
        if not path.is_absolute():
            path = manifest_file.parent / path
        path = path.resolve()
        points = _read_cloud(path)
        merged.append(points)
        source_records.append({
            "name": item["name"],
            "coordinate_units": item["coordinate_units"],
            "coordinate_frame_id": item["coordinate_frame_id"],
            "input": str(path),
            "point_count": int(len(points)),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        })
    all_points = np.vstack(merged)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "fused_registered_cloud.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["x", "y", "z", "source"])
        for record, points in zip(source_records, merged):
            writer.writerows([float(x), float(y), float(z), record["name"]] for x, y, z in points)
    ply_path = out / "fused_registered_cloud.ply"
    with ply_path.open("w", encoding="ascii", newline="\n") as handle:
        handle.write("ply\nformat ascii 1.0\n")
        handle.write(f"element vertex {len(all_points)}\n")
        handle.write("property double x\nproperty double y\nproperty double z\n")
        handle.write("end_header\n")
        for x, y, z in all_points:
            handle.write(f"{x:.12g} {y:.12g} {z:.12g}\n")
    result = {
        "method": "concatenation_of_pre_registered_point_clouds",
        "coordinate_units": units,
        "coordinate_frame_id": frame,
        "source_clouds": source_records,
        "total_point_count": int(len(all_points)),
        "bounds_min": all_points.min(axis=0).tolist(),
        "bounds_max": all_points.max(axis=0).tolist(),
        "manifest_sha256": hashlib.sha256(manifest_file.read_bytes()).hexdigest(),
        "outputs": [csv_path.name, ply_path.name, "fusion_report.json"],
        "status": "merged_requires_cross_sensor_alignment_and_calibration_review",
        "limitations": [
            "Inputs must already be registered into the same coordinate frame and use the same units and axis convention.",
            "This operation concatenates measured points; it does not estimate sensor transforms, interpolate surfaces, remove outliers, or infer missing geometry.",
            "No point-level uncertainty or sensor calibration is inferred from the CSV inputs.",
        ],
    }
    (out / "fusion_report.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
