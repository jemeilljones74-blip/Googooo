from __future__ import annotations

from collections import defaultdict
from typing import Sequence

import numpy as np


def join_open_contours(segments: Sequence[np.ndarray], tolerance_px: float = 2.0) -> list[np.ndarray]:
    """Deterministically join open polylines by unique endpoint matches.

    Endpoints with more than one candidate are rejected instead of guessed.
    Gaps within tolerance are closed by snapping the matched endpoints to
    their midpoint. Input arrays are never mutated.
    """
    if not np.isfinite(tolerance_px) or tolerance_px < 0:
        raise ValueError("tolerance_px must be finite and non-negative")
    paths = [np.asarray(item, dtype=np.float64).reshape(-1, 2).copy() for item in segments]
    if not paths:
        return []
    if any(len(path) < 2 or not np.isfinite(path).all() for path in paths):
        raise ValueError("Each segment must contain at least two finite 2D points")

    endpoints = [(i, e, path[0 if e == 0 else -1])
                 for i, path in enumerate(paths) for e in (0, 1)]
    candidates: dict[tuple[int, int], list[tuple[int, int, float]]] = defaultdict(list)
    for pos, (ia, ea, pa) in enumerate(endpoints):
        for ib, eb, pb in endpoints[pos + 1:]:
            if ia == ib:
                continue
            distance = float(np.linalg.norm(pa - pb))
            if distance <= tolerance_px:
                candidates[(ia, ea)].append((ib, eb, distance))
                candidates[(ib, eb)].append((ia, ea, distance))
    ambiguous = [key for key, matches in candidates.items() if len(matches) > 1]
    if ambiguous:
        raise ValueError("Ambiguous contour junction: multiple endpoint matches within tolerance")

    links = {key: matches[0][:2] for key, matches in candidates.items()}
    visited: set[int] = set()
    result: list[np.ndarray] = []

    # Start open chains at a segment endpoint with no partner. Remaining
    # components are closed loops or isolated segments.
    starts = [(i, e) for i in range(len(paths)) for e in (0, 1)
              if (i, e) not in links]
    starts += [(i, 0) for i in range(len(paths)) if i not in visited]

    for start_i, start_e in starts:
        if start_i in visited:
            continue
        current_i, entry_e = start_i, start_e
        chain = None
        while current_i not in visited:
            visited.add(current_i)
            path = paths[current_i] if entry_e == 0 else paths[current_i][::-1].copy()
            if chain is None:
                chain = path.copy()
            else:
                previous = chain[-1].copy()
                midpoint = (previous + path[0]) / 2.0
                chain[-1] = midpoint
                path[0] = midpoint
                chain = np.vstack((chain, path[1:]))
            exit_key = (current_i, 1 if entry_e == 0 else 0)
            next_endpoint = links.get(exit_key)
            if next_endpoint is None:
                break
            current_i, next_entry = next_endpoint
            entry_e = next_entry
        if chain is not None:
            if next_endpoint == (start_i, start_e) and len(chain) >= 3:
                closure = (chain[-1] + chain[0]) / 2.0
                chain[0] = closure
                chain[-1] = closure
            result.append(np.rint(chain).astype(np.int32))
    return result


def validate_repaired_profile(points: np.ndarray) -> dict:
    """Validate finite coordinates, unique vertices, area, and polygon crossings."""
    p = np.asarray(points, dtype=np.float64).reshape(-1, 2)
    errors: list[str] = []
    if not np.isfinite(p).all():
        errors.append("non_finite_coordinate")
        return {"valid": False, "errors": errors, "vertex_count": len(p)}
    if len(p) > 1 and np.array_equal(p[0], p[-1]):
        p = p[:-1]
    if len(np.unique(p, axis=0)) < 3:
        errors.append("fewer_than_three_unique_vertices")
    if len(p) < 3:
        errors.append("at_least_three_vertices_required")
    area = 0.0
    if len(p) >= 3:
        area = float(abs(sum(p[i, 0] * p[(i+1) % len(p), 1]
                             - p[(i+1) % len(p), 0] * p[i, 1]
                             for i in range(len(p))) / 2.0))
        if area <= 0:
            errors.append("zero_area")
    crossings = []
    def orient(a, b, c):
        v = np.cross(b-a, c-a)
        return 0 if abs(float(v)) < 1e-9 else (1 if v > 0 else -1)
    def intersects(a, b, c, d):
        return orient(a,b,c) * orient(a,b,d) < 0 and orient(c,d,a) * orient(c,d,b) < 0
    if len(p) >= 4:
        for i in range(len(p)):
            for j in range(i+1, len(p)):
                if j in (i, (i+1) % len(p)) or i == (j+1) % len(p):
                    continue
                if intersects(p[i], p[(i+1) % len(p)], p[j], p[(j+1) % len(p)]):
                    crossings.append([i,j])
    if crossings:
        errors.append("self_intersection")
    return {"valid": not errors, "errors": errors, "area_units2": area,
            "vertex_count": len(p), "self_intersections": crossings}
