from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image


def backproject_depth_to_ply(image_path, depth_path, output_dir, fx, fy=None,
                             cx=None, cy=None, mask_path=None, stride=2):
    """Back-project a depth array into a camera-frame ASCII PLY point cloud."""
    image_file = Path(image_path).expanduser().resolve()
    depth_file = Path(depth_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not image_file.is_file() or not depth_file.is_file():
        raise FileNotFoundError("Both image_path and depth_path must exist.")
    if not np.isfinite(fx) or fx <= 0:
        raise ValueError("fx must be a positive focal length in pixels.")
    fy = fx if fy is None else fy
    if not np.isfinite(fy) or fy <= 0:
        raise ValueError("fy must be a positive focal length in pixels.")
    if stride < 1:
        raise ValueError("stride must be at least 1.")

    rgb = np.asarray(Image.open(image_file).convert("RGB"))
    depth = np.load(depth_file).astype(np.float32)
    h, w = rgb.shape[:2]
    if depth.shape != (h, w):
        raise ValueError(f"Depth shape {depth.shape} does not match image {(h, w)}.")
    valid = np.isfinite(depth) & (depth > 0)
    if mask_path is not None:
        mask_file = Path(mask_path).expanduser().resolve()
        if not mask_file.is_file():
            raise FileNotFoundError(mask_file)
        mask = np.asarray(Image.open(mask_file).convert("L")) > 0
        if mask.shape != (h, w):
            raise ValueError("Mask dimensions must match the source image.")
        valid &= mask

    cx = (w - 1) / 2 if cx is None else float(cx)
    cy = (h - 1) / 2 if cy is None else float(cy)
    vv, uu = np.mgrid[0:h:stride, 0:w:stride]
    z = depth[::stride, ::stride]
    keep = valid[::stride, ::stride]
    u, v, z = uu[keep].astype(np.float32), vv[keep].astype(np.float32), z[keep]
    x, y = (u - cx) * z / fx, (v - cy) * z / fy
    colors = rgb[::stride, ::stride][keep]
    if not len(z):
        raise ValueError("No valid positive depth samples remain after masking.")
    points = np.column_stack((x, y, z)).astype(np.float32)

    out.mkdir(parents=True, exist_ok=True)
    ply = out / "depth_point_cloud.ply"
    with ply.open("w", encoding="ascii") as stream:
        stream.write("ply\nformat ascii 1.0\n")
        stream.write(f"element vertex {len(points)}\n")
        stream.write("property float x\nproperty float y\nproperty float z\n")
        stream.write("property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n")
        for p, c in zip(points, colors):
            stream.write(f"{p[0]:.7g} {p[1]:.7g} {p[2]:.7g} {int(c[0])} {int(c[1])} {int(c[2])}\n")

    result = {
        "source_image": image_file.name,
        "source_sha256": hashlib.sha256(image_file.read_bytes()).hexdigest(),
        "depth_file": depth_file.name,
        "camera_model": "pinhole",
        "intrinsics_px": {"fx": float(fx), "fy": float(fy), "cx": cx, "cy": cy},
        "stride_px": stride,
        "point_count": int(len(points)),
        "coordinate_frame": "camera",
        "coordinate_units": "same_as_depth_input",
        "scale_status": "relative_or_model_defined; not_metric_unless_depth_source_is_metric",
        "output": ply.name,
        "limitations": [
            "Intrinsics are supplied or assumed; inaccurate intrinsics distort geometry.",
            "Relative monocular depth does not establish absolute dimensions.",
            "Only visible valid depth samples are reconstructed; hidden surfaces remain unknown."
        ]
    }
    (out / "point_cloud_manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result
