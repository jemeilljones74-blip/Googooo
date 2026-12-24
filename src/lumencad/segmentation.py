from __future__ import annotations

import hashlib
import json
from pathlib import Path

import cv2
import numpy as np


def run_sam2_segmentation(
    image_path: str | Path,
    output_dir: str | Path,
    checkpoint: str | Path,
    model_config: str,
    device: str = "auto",
    points_per_side: int = 32,
    pred_iou_thresh: float = 0.88,
    stability_score_thresh: float = 0.92,
) -> dict:
    """Generate SAM2 mask candidates; never silently guess the intended object."""
    source = Path(image_path).expanduser().resolve()
    weights = Path(checkpoint).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if not weights.is_file():
        raise FileNotFoundError(f"SAM2 checkpoint not found: {weights}")
    if points_per_side < 1:
        raise ValueError("points_per_side must be positive.")
    image_bgr = cv2.imread(str(source), cv2.IMREAD_COLOR)
    if image_bgr is None:
        raise ValueError(f"Could not read image: {source}")
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    try:
        import torch
        from sam2.automatic_mask_generator import SAM2AutomaticMaskGenerator
        from sam2.build_sam import build_sam2
    except ImportError as exc:
        raise RuntimeError(
            "SAM2 is an optional external backend. Install the official SAM2 "
            "package and its documented dependencies before using segmentation."
        ) from exc

    selected_device = (
        "cuda" if device == "auto" and torch.cuda.is_available()
        else "cpu" if device == "auto" else device
    )
    model = build_sam2(model_config, str(weights), device=selected_device)
    generator = SAM2AutomaticMaskGenerator(
        model,
        points_per_side=points_per_side,
        pred_iou_thresh=pred_iou_thresh,
        stability_score_thresh=stability_score_thresh,
    )
    annotations = generator.generate(image_rgb)
    out.mkdir(parents=True, exist_ok=True)
    candidates = []
    for index, annotation in enumerate(
        sorted(annotations, key=lambda item: int(item["area"]), reverse=True)
    ):
        mask = np.asarray(annotation["segmentation"], dtype=np.uint8)
        if mask.shape != image_rgb.shape[:2]:
            raise RuntimeError("SAM2 returned a mask with unexpected dimensions.")
        mask_path = out / f"mask_{index:03d}.png"
        cv2.imwrite(str(mask_path), mask * 255)
        candidates.append({
            "id": index,
            "file": mask_path.name,
            "area_px": int(annotation["area"]),
            "area_fraction": float(annotation["area"]) / float(mask.size),
            "predicted_iou": float(annotation.get("predicted_iou", 0.0)),
            "stability_score": float(annotation.get("stability_score", 0.0)),
        })
    manifest = {
        "backend": "Segment Anything Model 2 automatic mask generator",
        "model_config": model_config,
        "checkpoint": weights.name,
        "device": selected_device,
        "source_image": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "candidate_count": len(candidates),
        "selection_policy": "no automatic object identity selection; operator selects mask candidate",
        "candidates": candidates,
        "limitations": [
            "Masks are image segmentation candidates, not verified engineering boundaries.",
            "The largest region is not necessarily the intended object.",
            "Occluded surfaces and physical dimensions are not recovered by segmentation.",
        ],
    }
    (out / "segmentation_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest
