from __future__ import annotations

import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from lumencad.pipeline import PipelineConfig, _contours, _read_image, _svg_text, _validate_config
from lumencad.perspective import rectify_planar_image
from lumencad.multireference_calibration import calibrate_from_multiple_references


def build_contour_review(image_path: str | Path, output_dir: str | Path,
                         config: PipelineConfig | None = None) -> dict:
    """Create operator-review candidates from the same edge pipeline as the baseline export."""
    cfg = config or PipelineConfig()
    _validate_config(cfg)
    source = Path(image_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    out.mkdir(parents=True, exist_ok=True)
    processing_path = source
    if cfg.rectification_corners is not None:
        rectify_planar_image(source, out / "rectified_source.png", cfg.rectification_corners,
                             cfg.rectification_width_px, cfg.rectification_height_px)
        processing_path = out / "rectified_source.png"
    image = _read_image(processing_path)
    contours, dimensions = _contours(image, cfg)
    candidates = []
    preview = image.copy()
    for index, contour in enumerate(contours):
        points = np.asarray(contour, dtype=np.int32).reshape(-1, 1, 2)
        area = float(abs(cv2.contourArea(points)))
        x, y, width, height = cv2.boundingRect(points)
        cv2.drawContours(preview, [points], -1, (0, 210, 80), 2)
        cv2.putText(preview, str(index), (x, max(14, y - 4)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (40, 80, 230), 1, cv2.LINE_AA)
        candidates.append({
            "id": index, "area_px2": area,
            "bounds_px": {"x": int(x), "y": int(y), "width": int(width), "height": int(height)},
            "vertex_count": int(len(contour)),
        })
    preview_path = out / "contour_candidates.png"
    if not cv2.imwrite(str(preview_path), preview):
        raise RuntimeError("Could not write contour candidate preview.")
    return {
        "source_image": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "image_width_px": dimensions[0], "image_height_px": dimensions[1],
        "processing_image": processing_path.name,
        "rectification_applied": cfg.rectification_corners is not None,
        "candidate_count": len(contours), "candidates": candidates,
        "preview_path": str(preview_path),
        "review_policy": "Operator-selected contours only; IDs refer to the numbered candidate overlay.",
    }


def export_selected_contours(image_path: str | Path, output_dir: str | Path,
                             selected_ids: list[int], config: PipelineConfig | None = None) -> dict:
    """Export only explicitly selected contour IDs and record the operator decision."""
    cfg = config or PipelineConfig()
    _validate_config(cfg)
    source = Path(image_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    out.mkdir(parents=True, exist_ok=True)
    processing_path = source
    if cfg.rectification_corners is not None:
        rectify_planar_image(source, out / "rectified_source.png", cfg.rectification_corners,
                             cfg.rectification_width_px, cfg.rectification_height_px)
        processing_path = out / "rectified_source.png"
    image = _read_image(processing_path)
    contours, dimensions = _contours(image, cfg)
    if not selected_ids:
        raise ValueError("Select at least one contour before exporting.")
    if len(set(selected_ids)) != len(selected_ids):
        raise ValueError("Contour selections must not contain duplicate IDs.")
    if any(not isinstance(i, int) or isinstance(i, bool) or i < 0 or i >= len(contours) for i in selected_ids):
        raise ValueError("Selection contains an unknown contour ID.")
    chosen = [contours[i] for i in sorted(selected_ids)]
    multi_calibration = calibrate_from_multiple_references(cfg.calibration_references) if cfg.calibration_references is not None else None
    if multi_calibration is not None and not multi_calibration["references_consistent"]:
        raise ValueError("Multi-reference calibration disagreement requires review before export")
    calibrated = (cfg.reference_pixels is not None and cfg.reference_mm is not None) or multi_calibration is not None
    scale = multi_calibration["mm_per_pixel"] if multi_calibration is not None else (cfg.reference_mm / cfg.reference_pixels if calibrated else 1.0)
    out.mkdir(parents=True, exist_ok=True)
    svg_path = out / "reviewed_profile.svg"
    scad_path = out / "reviewed_profile.scad"
    preview_path = out / "reviewed_profile_preview.png"
    manifest_path = out / "contour_review_manifest.json"
    svg_path.write_text(_svg_text(chosen, dimensions, scale), encoding="utf-8")
    preview = image.copy()
    for idx in sorted(selected_ids):
        cv2.drawContours(preview, [np.asarray(contours[idx], dtype=np.int32).reshape(-1, 1, 2)], -1, (0, 210, 80), 2)
    if not cv2.imwrite(str(preview_path), preview):
        raise RuntimeError("Could not write selected contour preview.")
    unit_note = "millimetres from the supplied reference scale" if calibrated else "source pixels; not metric"
    scad_path.write_text(
        "// LUMEN CAD operator-reviewed contour export.\n"
        f"// XY coordinates are {unit_note}.\n"
        f"extrusion_depth = {cfg.extrusion_mm:.6f};\n"
        'linear_extrude(height = extrusion_depth, center = false, convexity = 10)\n'
        '    import("reviewed_profile.svg", center = false);\n',
        encoding="utf-8",
    )
    manifest = {
        "format": "LUMEN-CAD-contour-review-v1",
        "source_image": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "candidate_count": len(contours),
        "selected_contour_ids": sorted(selected_ids),
        "excluded_contour_ids": [i for i in range(len(contours)) if i not in selected_ids],
        "selected_count": len(chosen),
        "calibration_status": ("multi_reference_pending_independent_verification" if multi_calibration is not None else "user_reference_pending_independent_verification") if calibrated else "uncalibrated",
        "multi_reference_calibration": multi_calibration,
        "coordinate_unit": "mm" if calibrated else "source_pixel_units",
        "extrusion_depth_mm_user_input": cfg.extrusion_mm,
        "extrusion_depth_is_measured": False,
        "operator_reviewed": True,
        "limitations": [
            "Selection records operator choice; it does not verify that a contour is the object's true boundary.",
            "Contour candidates may include shadows, texture, and background edges.",
            "No hidden geometry, metric scale, or manufacturing suitability is inferred.",
        ],
        "outputs": [svg_path.name, scad_path.name, preview_path.name],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
