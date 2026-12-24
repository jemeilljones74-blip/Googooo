from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np


def run_depth_estimation(
    image_path: str | Path,
    output_dir: str | Path,
    model_id: str = "depth-anything/Depth-Anything-V2-Small-hf",
    device: str = "auto",
) -> dict:
    """Estimate monocular relative depth using a Hugging Face depth model.

    The output is explicitly relative unless a model with documented metric
    calibration is selected and independently validated.
    """
    source = Path(image_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    try:
        import torch
        from transformers import AutoImageProcessor, AutoModelForDepthEstimation
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError(
            "Depth estimation requires the optional vision dependencies. "
            "Install with: pip install -e '.[vision]'"
        ) from exc

    selected_device = "cuda" if device == "auto" and torch.cuda.is_available() else (
        "cpu" if device == "auto" else device
    )
    processor = AutoImageProcessor.from_pretrained(model_id)
    model = AutoModelForDepthEstimation.from_pretrained(model_id).to(selected_device)
    model.eval()
    image = Image.open(source).convert("RGB")
    inputs = processor(images=image, return_tensors="pt")
    inputs = {key: value.to(selected_device) for key, value in inputs.items()}
    with torch.inference_mode():
        outputs = model(**inputs)
        prediction = torch.nn.functional.interpolate(
            outputs.predicted_depth.unsqueeze(1),
            size=(image.height, image.width),
            mode="bicubic",
            align_corners=False,
        ).squeeze().float().cpu().numpy()

    if not np.isfinite(prediction).all():
        raise RuntimeError("Depth model produced non-finite values.")
    low, high = float(prediction.min()), float(prediction.max())
    if high - low < 1e-8:
        raise RuntimeError("Depth model produced a constant depth map.")
    out.mkdir(parents=True, exist_ok=True)
    raw_path = out / "depth_relative.npy"
    preview_path = out / "depth_preview.png"
    normalized = (prediction - low) / (high - low)
    np.save(raw_path, prediction.astype(np.float32))
    Image.fromarray(np.round(normalized * 65535).astype(np.uint16)).save(preview_path)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    manifest = {
        "backend": "Hugging Face Transformers depth estimation",
        "model_id": model_id,
        "device": selected_device,
        "source_image": source.name,
        "source_sha256": digest,
        "depth_semantics": "relative_model_output_not_metric_distance",
        "prediction_min": low,
        "prediction_max": high,
        "outputs": [raw_path.name, preview_path.name],
        "limitations": [
            "Relative depth is not a metric distance measurement.",
            "Absolute scale requires independent calibration or a validated metric-depth model.",
            "Monocular depth is ambiguous in occluded and texture-poor regions.",
        ],
    }
    (out / "depth_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
