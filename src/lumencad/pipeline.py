from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from .calibration_uncertainty import propagate_scale_uncertainty
from .perspective import rectify_planar_image
from .multireference_calibration import calibrate_from_multiple_references

import cv2
import numpy as np


@dataclass
class PipelineConfig:
    canny_low: int = 60
    canny_high: int = 160
    blur_kernel: int = 5
    min_contour_area_px: float = 100.0
    simplify_epsilon_px: float = 1.5
    extrusion_mm: float = 5.0
    reference_pixels: float | None = None
    reference_mm: float | None = None
    reference_standard_uncertainty_mm: float | None = None
    reference_pixels_standard_uncertainty_px: float | None = None
    rectification_corners: list[list[float]] | None = None
    rectification_width_px: int | None = None
    rectification_height_px: int | None = None
    calibration_references: list[dict[str, float]] | None = None


def _validate_config(cfg: PipelineConfig) -> None:
    if not isinstance(cfg.canny_low, int) or isinstance(cfg.canny_low, bool):
        raise ValueError("canny_low must be an integer from 0 to 254")
    if not isinstance(cfg.canny_high, int) or isinstance(cfg.canny_high, bool):
        raise ValueError("canny_high must be an integer from 1 to 255")
    if not (0 <= cfg.canny_low < cfg.canny_high <= 255):
        raise ValueError("Canny thresholds must satisfy 0 <= canny_low < canny_high <= 255")
    if not isinstance(cfg.blur_kernel, int) or isinstance(cfg.blur_kernel, bool) or not (1 <= cfg.blur_kernel <= 31):
        raise ValueError("blur_kernel must be an integer from 1 to 31")
    if not np.isfinite(cfg.min_contour_area_px) or cfg.min_contour_area_px < 0:
        raise ValueError("min_contour_area_px must be finite and non-negative")
    if not np.isfinite(cfg.simplify_epsilon_px) or cfg.simplify_epsilon_px < 0:
        raise ValueError("simplify_epsilon_px must be finite and non-negative")
    if not np.isfinite(cfg.extrusion_mm) or cfg.extrusion_mm <= 0:
        raise ValueError("extrusion_mm must be finite and greater than zero")
    if cfg.reference_pixels is not None or cfg.reference_mm is not None:
        if (cfg.reference_pixels is None or cfg.reference_mm is None
                or not np.isfinite(cfg.reference_pixels) or not np.isfinite(cfg.reference_mm)
                or cfg.reference_pixels <= 0 or cfg.reference_mm <= 0):
            raise ValueError("Provide positive finite values for both reference_pixels and reference_mm.")
    if cfg.rectification_corners == []:
        raise ValueError("rectification_corners must contain four ordered points")
    for dimension in (cfg.rectification_width_px, cfg.rectification_height_px):
        if dimension is not None and (not isinstance(dimension, int) or isinstance(dimension, bool) or not 2 <= dimension <= 20000):
            raise ValueError("rectification dimensions must be integers from 2 to 20000")
    if cfg.rectification_corners is None and (cfg.rectification_width_px is not None or cfg.rectification_height_px is not None):
        raise ValueError("rectification dimensions require rectification_corners")
    if cfg.calibration_references is not None and (cfg.reference_pixels is not None or cfg.reference_mm is not None):
        raise ValueError("Use either one calibration reference or calibration_references, not both")
    uncertainty_values = (cfg.reference_standard_uncertainty_mm, cfg.reference_pixels_standard_uncertainty_px)
    if any(v is not None for v in uncertainty_values):
        if any(v is None for v in uncertainty_values):
            raise ValueError("Provide both reference uncertainty values or neither.")
        if any(not np.isfinite(v) or v < 0 for v in uncertainty_values):
            raise ValueError("Reference standard uncertainties must be finite and non-negative.")
        if cfg.reference_pixels is None or cfg.reference_mm is None:
            raise ValueError("Reference uncertainty requires a calibrated reference span.")


def _read_image(path: Path) -> np.ndarray:
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Could not read image: {path}")
    if image.shape[0] * image.shape[1] > 50_000_000:
        raise ValueError("Image exceeds the 50-megapixel processing limit.")
    return image


def _contours(image: np.ndarray, cfg: PipelineConfig) -> tuple[list[np.ndarray], tuple[int, int]]:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    k = max(1, int(cfg.blur_kernel))
    if k % 2 == 0:
        k += 1
    if k > 1:
        gray = cv2.GaussianBlur(gray, (k, k), 0)
    edges = cv2.Canny(gray, cfg.canny_low, cfg.canny_high)
    found = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    contours, _hierarchy = found[-2], found[-1]
    kept: list[np.ndarray] = []
    for contour in contours:
        if cv2.contourArea(contour) < cfg.min_contour_area_px:
            continue
        approx = cv2.approxPolyDP(contour, cfg.simplify_epsilon_px, True)
        if len(approx) >= 3:
            kept.append(approx.reshape(-1, 2))
    height, width = gray.shape
    if not kept:
        raise ValueError("No usable closed outlines found. Try adjusting edge thresholds or minimum contour area.")
    return kept, (width, height)


def _svg_text(contours: list[np.ndarray], size: tuple[int, int], scale: float) -> str:
    width, height = size
    paths = []
    for contour in contours:
        points = [(float(p[0]) * scale, float(p[1]) * scale) for p in contour]
        if len(points) < 3:
            continue
        commands = [f"M {points[0][0]:.4f},{points[0][1]:.4f}"]
        commands.extend(f"L {x:.4f},{y:.4f}" for x, y in points[1:])
        commands.append("Z")
        paths.append(" ".join(commands))
    view_w, view_h = width * scale, height * scale
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{view_w:.4f}" '
        f'height="{view_h:.4f}" viewBox="0 0 {view_w:.4f} {view_h:.4f}">\n'
        '<path d="' + " ".join(paths) + '" fill="#000" fill-rule="evenodd" '
        'stroke="none"/>\n</svg>\n'
    )


def run_pipeline(image_path: str | Path, out_dir: str | Path,
                 config: PipelineConfig | None = None) -> dict:
    cfg = config or PipelineConfig()
    _validate_config(cfg)
    source = Path(image_path).expanduser().resolve()
    destination = Path(out_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if cfg.extrusion_mm <= 0:
        raise ValueError("extrusion_mm must be greater than zero")

    multi_calibration = None
    if cfg.calibration_references is not None:
        multi_calibration = calibrate_from_multiple_references(cfg.calibration_references)
        if not multi_calibration["references_consistent"]:
            raise ValueError("Multi-reference calibration disagreement exceeds the allowed spread; review supplied spans.")
    calibrated = cfg.reference_pixels is not None or cfg.reference_mm is not None or multi_calibration is not None
    if multi_calibration is not None:
        mm_per_pixel = multi_calibration["mm_per_pixel"]
    elif calibrated:
        if not cfg.reference_pixels or not cfg.reference_mm or cfg.reference_pixels <= 0 or cfg.reference_mm <= 0:
            raise ValueError("Provide positive values for both reference_pixels and reference_mm.")
        mm_per_pixel = cfg.reference_mm / cfg.reference_pixels
    else:
        mm_per_pixel = 1.0
    calibration_uncertainty = None
    if calibrated and cfg.reference_standard_uncertainty_mm is not None:
        calibration_uncertainty = propagate_scale_uncertainty(
            cfg.reference_mm, cfg.reference_pixels,
            cfg.reference_standard_uncertainty_mm,
            cfg.reference_pixels_standard_uncertainty_px,
        )

    image = _read_image(source)
    destination.mkdir(parents=True, exist_ok=True)
    rectification = None
    processing_image_path = source
    if cfg.rectification_corners is not None:
        rectification = rectify_planar_image(
            source, destination / "rectified_source.png", cfg.rectification_corners,
            cfg.rectification_width_px, cfg.rectification_height_px,
        )
        processing_image_path = destination / "rectified_source.png"
        image = _read_image(processing_image_path)
    contours, dimensions = _contours(image, cfg)

    svg_path = destination / "profile.svg"
    scad_path = destination / "profile.scad"
    manifest_path = destination / "manifest.json"
    preview_path = destination / "profile_preview.png"
    svg_path.write_text(_svg_text(contours, dimensions, mm_per_pixel), encoding="utf-8")
    preview = image.copy()
    cv2.drawContours(preview, [np.asarray(contour, dtype=np.int32).reshape(-1, 1, 2) for contour in contours], -1, (0, 220, 80), 2)
    if not cv2.imwrite(str(preview_path), preview):
        raise RuntimeError("Could not write contour review preview.")
    scad_path.write_text(
        "// Generated by LUMEN CAD. Review the profile before using it.\n"
        + ("// XY coordinates are millimetres from the supplied reference scale.\n" if calibrated else "// WARNING: XY coordinates are source pixels, NOT millimetres. Calibrate before dimensional use.\n")
        + f"extrusion_depth = {cfg.extrusion_mm:.6f};\n"
        "linear_extrude(height = extrusion_depth, center = false, convexity = 10)\n"
        '    import("profile.svg", center = false);\n',
        encoding="utf-8",
    )

    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    manifest = {
        "project": "LUMEN CAD",
        "pipeline_version": "0.1.0",
        "source_image": source.name,
        "source_sha256": digest,
        "image_width_px": dimensions[0],
        "image_height_px": dimensions[1],
        "contour_count": len(contours),
        "rectification": rectification,
        "calibration": {
            "status": ("calibrated_from_multiple_user_references" if multi_calibration is not None else "calibrated_from_user_reference") if calibrated else "uncalibrated",
            "multi_reference": multi_calibration,
            "reference_pixels": cfg.reference_pixels,
            "reference_mm": cfg.reference_mm,
            "mm_per_pixel": mm_per_pixel if calibrated else None,
            "coordinate_unit": "mm" if calibrated else "source_pixel_units",
            "scale_is_independently_verified": False,
            "uncertainty": calibration_uncertainty,
        },
        "calculation_feedback": {
            "status": "calculated_reference_scale_pending_independent_verification" if calibrated else "outline_calculated_scale_unresolved",
            "message": (
                "Outline extraction and reference-scale calculation completed. "
                "The supplied reference still needs independent measurement verification."
                if calibrated else
                "Outline extraction completed successfully. Real-world scale remains unresolved; add a measured reference to calculate millimetres per pixel."
            ),
            "scale_formula": "mm_per_pixel = reference_length_mm / reference_length_pixels",
            "reference_length_pixels": cfg.reference_pixels,
            "reference_length_mm": cfg.reference_mm,
            "calculated_mm_per_pixel": mm_per_pixel if calibrated else None,
            "extrusion_depth_mm_user_input": cfg.extrusion_mm,
            "extrusion_depth_is_measured": False,
            "calibration_uncertainty_available": calibration_uncertainty is not None,
        },
        "extrusion_depth_mm": cfg.extrusion_mm,
        "processing": asdict(cfg),
        "processing_image": processing_image_path.name,
        "outputs": (["rectified_source.png"] if rectification else []) + ["profile.svg", "profile.scad", "profile_preview.png"],
        "limitations": [
            "Visible 2D contours only; no hidden geometry inferred.",
            "Extrusion depth is user-selected, not measured from the source image.",
            "Uncalibrated profiles have no verified real-world scale.",
            "A user-provided reference establishes a scale factor but is not independently verified by this software.",
            "Contours may include shadows, texture, or background edges and require review.",
            "Not a manufacturing-release engineering model.",
        ],
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
