from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import cv2
import numpy as np


@dataclass(frozen=True)
class CalibrationResult:
    method: str
    matrix: list[list[float]]
    reprojection_rmse_px: float
    reference_count: int
    scale_mm_per_px: float | None
    relative_scale_spread: float | None


def join_open_contours(segments: Sequence[np.ndarray], tolerance_px: float = 2.0) -> list[np.ndarray]:
    """Join endpoint-to-endpoint open polylines; refuse ambiguous multi-branch joins."""
    if not np.isfinite(tolerance_px) or tolerance_px <= 0:
        raise ValueError("tolerance_px must be positive and finite")
    paths = [np.asarray(s, dtype=np.float64).reshape(-1, 2).copy() for s in segments]
    if any(len(p) < 2 or not np.isfinite(p).all() for p in paths):
        raise ValueError("Each segment must contain at least two finite 2D points")
    # Build an endpoint-neighbour graph before changing any path. A greedy
    # nearest-pair merge can silently choose the wrong branch at a junction.
    endpoints = [(path_id, end_id, point)
                 for path_id, path in enumerate(paths)
                 for end_id, point in enumerate((path[0], path[-1]))]
    neighbours = {(path_id, end_id): [] for path_id, end_id, _ in endpoints}
    for i, (path_a, end_a, point_a) in enumerate(endpoints):
        for path_b, end_b, point_b in endpoints[i + 1:]:
            if path_a == path_b:
                continue
            distance = float(np.linalg.norm(point_a - point_b))
            if distance <= tolerance_px:
                neighbours[(path_a, end_a)].append((path_b, end_b, distance))
                neighbours[(path_b, end_b)].append((path_a, end_a, distance))
    branches = [key for key, matches in neighbours.items() if len(matches) > 1]
    if branches:
        raise ValueError(
            "Ambiguous contour junction: an endpoint has multiple possible joins "
            "within tolerance; reduce tolerance or review the segments."
        )

    changed = True
    while changed:
        changed = False
        for i in range(len(paths)):
            if changed:
                break
            for j in range(i + 1, len(paths)):
                a, b = paths[i], paths[j]
                candidates = [
                    (np.linalg.norm(a[-1]-b[0]), 0),
                    (np.linalg.norm(a[-1]-b[-1]), 1),
                    (np.linalg.norm(a[0]-b[-1]), 2),
                    (np.linalg.norm(a[0]-b[0]), 3),
                ]
                distance, mode = min(candidates, key=lambda x: x[0])
                if distance <= tolerance_px:
                    if mode == 0: merged = np.vstack([a, b[1:]])
                    elif mode == 1: merged = np.vstack([a, b[-2::-1]])
                    elif mode == 2: merged = np.vstack([b, a[1:]])
                    else: merged = np.vstack([b[::-1], a[1:]])
                    paths[i] = merged
                    paths.pop(j)
                    changed = True
                    break
    return [np.rint(p).astype(np.int32) for p in paths]


def classify_contour_hierarchy(contours: Sequence[np.ndarray], hierarchy: np.ndarray) -> list[dict]:
    """Classify nested RETR_TREE contours by depth parity, retaining hierarchy links."""
    if len(contours) == 0:
        return []
    h = np.asarray(hierarchy, dtype=np.int32).reshape(-1, 4)
    if len(h) != len(contours):
        raise ValueError("Hierarchy length must match contour count")
    result = []
    for index, contour in enumerate(contours):
        parent = int(h[index, 3])
        depth, seen = 0, {index}
        while parent >= 0:
            if parent in seen or parent >= len(contours):
                raise ValueError("Invalid or cyclic contour hierarchy")
            seen.add(parent)
            depth += 1
            parent = int(h[parent, 3])
        area = float(abs(cv2.contourArea(np.asarray(contour))))
        result.append({
            "id": index,
            "depth": depth,
            "role": "outer_boundary" if depth % 2 == 0 else "internal_hole",
            "parent_id": int(h[index, 3]),
            "area_px2": area,
            "is_closed": len(contour) >= 3 and area > 0,
        })
    return result


def _orientation(a, b, c, eps=1e-9):
    value = (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])
    return 0 if abs(value) <= eps else (1 if value > 0 else -1)


def _on_segment(a, b, p, eps=1e-9):
    return (min(a[0], b[0]) - eps <= p[0] <= max(a[0], b[0]) + eps
            and min(a[1], b[1]) - eps <= p[1] <= max(a[1], b[1]) + eps)


def _segments_intersect(a, b, c, d):
    o1, o2 = _orientation(a, b, c), _orientation(a, b, d)
    o3, o4 = _orientation(c, d, a), _orientation(c, d, b)
    if o1 != o2 and o3 != o4:
        return True
    return ((o1 == 0 and _on_segment(a, b, c))
            or (o2 == 0 and _on_segment(a, b, d))
            or (o3 == 0 and _on_segment(c, d, a))
            or (o4 == 0 and _on_segment(c, d, b)))


def validate_closed_profile(points: np.ndarray) -> dict:
    """Check ring closure, minimum vertices, area, and non-adjacent edge crossings."""
    p = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    if len(p) > 1 and np.allclose(p[0], p[-1]):
        p = p[:-1]
    errors = []
    if len(p) < 3:
        errors.append("at_least_three_distinct_vertices_required")
    if not np.isfinite(p).all():
        errors.append("non_finite_coordinate")
    area = float(abs(cv2.contourArea(p.astype(np.float32)))) if len(p) >= 3 and np.isfinite(p).all() else 0.0
    if area <= 0:
        errors.append("zero_area")
    crossings = []
    n = len(p)
    if n >= 4 and np.isfinite(p).all():
        for i in range(n):
            a,b = p[i],p[(i+1)%n]
            for j in range(i+1,n):
                if j == i or j == (i+1)%n or i == (j+1)%n:
                    continue
                c,d = p[j],p[(j+1)%n]
                if _segments_intersect(a,b,c,d):
                    crossings.append([i,j])
    if crossings:
        errors.append("self_intersection")
    return {"valid": not errors, "closed_by_export": True, "area_px2": area,
            "vertex_count": n, "self_intersections": crossings, "errors": errors}


def calibrate_multiple_references(pixel_lengths: Sequence[float], known_lengths_mm: Sequence[float]) -> CalibrationResult:
    """Robust isotropic scale from multiple independently measured reference spans."""
    px = np.asarray(pixel_lengths, dtype=float)
    mm = np.asarray(known_lengths_mm, dtype=float)
    if px.ndim != 1 or mm.ndim != 1 or len(px) != len(mm) or len(px) < 2:
        raise ValueError("Provide at least two paired pixel and millimetre reference lengths")
    if not np.isfinite(px).all() or not np.isfinite(mm).all() or np.any(px <= 0) or np.any(mm <= 0):
        raise ValueError("Reference lengths must be positive and finite")
    ratios = mm / px
    scale = float(np.median(ratios))
    spread = float((np.max(ratios)-np.min(ratios))/scale)
    residual = ratios - scale
    rmse = float(np.sqrt(np.mean(residual**2)))
    return CalibrationResult("multi_reference_isotropic_scale", [[scale,0,0],[0,scale,0],[0,0,1]],
                             rmse, len(px), scale, spread)


def calibrate_planar_homography(image_points: Sequence[Sequence[float]],
                                 measured_points_mm: Sequence[Sequence[float]]) -> CalibrationResult:
    """Perspective-correct a planar surface using >=4 point correspondences."""
    src = np.asarray(image_points, dtype=np.float32)
    dst = np.asarray(measured_points_mm, dtype=np.float32)
    if src.ndim != 2 or dst.ndim != 2 or src.shape != dst.shape or src.shape[1] != 2 or len(src) < 4:
        raise ValueError("Provide at least four paired 2D image and measured-plane points")
    if not np.isfinite(src).all() or not np.isfinite(dst).all():
        raise ValueError("Calibration points must be finite")
    matrix, mask = cv2.findHomography(src, dst, method=0)
    if matrix is None or not np.isfinite(matrix).all():
        raise ValueError("Could not solve planar homography")
    projected = cv2.perspectiveTransform(src.reshape(-1,1,2), matrix).reshape(-1,2)
    errors = np.linalg.norm(projected-dst, axis=1)
    rmse = float(np.sqrt(np.mean(errors**2)))
    return CalibrationResult("planar_homography", matrix.tolist(), rmse, len(src), None, None)



def extract_hierarchy_contours(image: np.ndarray, canny_low: int = 60, canny_high: int = 160,
                               min_contour_area_px: float = 100.0,
                               simplify_epsilon_px: float = 1.5,
                               blur_kernel: int = 5) -> tuple[list[np.ndarray], np.ndarray]:
    """Extract ordered closed contours and a remapped RETR_TREE hierarchy.

    The returned contour order follows the source contour traversal after the same
    area/simplification filters used by the baseline pipeline.
    """
    if image is None or image.ndim not in (2, 3):
        raise ValueError("A valid image array is required")
    if not (0 <= int(canny_low) < int(canny_high) <= 255):
        raise ValueError("Canny thresholds must satisfy 0 <= low < high <= 255")
    if not np.isfinite(min_contour_area_px) or min_contour_area_px < 0:
        raise ValueError("Minimum contour area must be finite and non-negative")
    if not np.isfinite(simplify_epsilon_px) or simplify_epsilon_px < 0:
        raise ValueError("Simplification tolerance must be finite and non-negative")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if image.ndim == 3 else image.copy()
    k = max(1, int(blur_kernel))
    if k % 2 == 0:
        k += 1
    if k > 1:
        gray = cv2.GaussianBlur(gray, (k, k), 0)
    edges = cv2.Canny(gray, int(canny_low), int(canny_high))
    found = cv2.findContours(edges, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    raw_contours, raw_hierarchy = found[-2], found[-1]
    if raw_hierarchy is None:
        return [], np.empty((0, 4), dtype=np.int32)
    raw_hierarchy = raw_hierarchy.reshape(-1, 4)
    kept, kept_raw_ids = [], []
    for raw_id, contour in enumerate(raw_contours):
        if cv2.contourArea(contour) < float(min_contour_area_px):
            continue
        approx = cv2.approxPolyDP(contour, float(simplify_epsilon_px), True)
        if len(approx) >= 3:
            kept.append(approx.reshape(-1, 2))
            kept_raw_ids.append(raw_id)
    raw_to_kept = {raw_id: idx for idx, raw_id in enumerate(kept_raw_ids)}
    hierarchy = np.full((len(kept), 4), -1, dtype=np.int32)
    for new_id, raw_id in enumerate(kept_raw_ids):
        next_id, prev_id, first_child, parent_id = map(int, raw_hierarchy[raw_id])
        for slot, raw_link in enumerate((next_id, prev_id, first_child, parent_id)):
            if raw_link < 0:
                continue
            if slot == 3:
                while raw_link >= 0 and raw_link not in raw_to_kept:
                    raw_link = int(raw_hierarchy[raw_link, 3])
            if raw_link in raw_to_kept:
                hierarchy[new_id, slot] = raw_to_kept[raw_link]
    return kept, hierarchy
