"""Perspective correction for planar LUMEN CAD source images.

Corner order is top-left, top-right, bottom-right, bottom-left in source pixels.
The transform rectifies a single planar surface; it cannot recover depth or
correct lens distortion.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence

import cv2
import numpy as np


def _ordered_quad(points: Sequence[Sequence[float]]) -> np.ndarray:
    array = np.asarray(points, dtype=np.float32)
    if array.shape != (4, 2) or not np.isfinite(array).all():
        raise ValueError("corners must contain four finite (x, y) points")
    # Enforce a stable perimeter order from the caller's TL, TR, BR, BL convention.
    edges = np.roll(array, -1, axis=0) - array
    crosses = [float(np.cross(edges[i], edges[(i + 1) % 4])) for i in range(4)]
    if not (all(v > 1e-3 for v in crosses) or all(v < -1e-3 for v in crosses)):
        raise ValueError("corners must form a non-degenerate convex quadrilateral in perimeter order")
    area = abs(float(cv2.contourArea(array)))
    if area < 100.0:
        raise ValueError("corner quadrilateral area must be at least 100 square pixels")
    return array


def rectify_planar_image(image_path: str | Path, output_path: str | Path,
                         corners: Sequence[Sequence[float]],
                         output_width_px: int | None = None,
                         output_height_px: int | None = None) -> dict:
    source_path = Path(image_path).expanduser().resolve()
    target_path = Path(output_path).expanduser().resolve()
    image = cv2.imread(str(source_path), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Could not read source image: {source_path}")
    quad = _ordered_quad(corners)
    tl, tr, br, bl = quad
    width_top = float(np.linalg.norm(tr - tl))
    width_bottom = float(np.linalg.norm(br - bl))
    height_right = float(np.linalg.norm(br - tr))
    height_left = float(np.linalg.norm(bl - tl))
    for name, value in (("output_width_px", output_width_px), ("output_height_px", output_height_px)):
        if value is not None and (not isinstance(value, int) or isinstance(value, bool)):
            raise ValueError(f"{name} must be an integer")
    width = output_width_px if output_width_px is not None else int(round(max(width_top, width_bottom)))
    height = output_height_px if output_height_px is not None else int(round(max(height_left, height_right)))
    if isinstance(width, bool) or isinstance(height, bool) or width < 2 or height < 2 or width > 20000 or height > 20000:
        raise ValueError("rectified dimensions must be integers from 2 to 20000 pixels")
    destination = np.array([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], dtype=np.float32)
    transform = cv2.getPerspectiveTransform(quad, destination)
    rectified = cv2.warpPerspective(image, transform, (width, height), flags=cv2.INTER_CUBIC)
    target_path.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(target_path), rectified):
        raise RuntimeError(f"Could not write rectified image: {target_path}")
    return {
        "source_image": source_path.name,
        "rectified_image": str(target_path),
        "source_corners_px": quad.tolist(),
        "output_width_px": width,
        "output_height_px": height,
        "transform_matrix": transform.tolist(),
        "method": "four_point_planar_homography",
        "limitations": [
            "Requires four manually verified corners on one planar surface.",
            "Does not infer hidden geometry, absolute scale, or lens distortion.",
            "Resampling can affect edge positions; calibrate after rectification.",
        ],
    }
