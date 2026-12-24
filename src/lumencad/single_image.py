from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


def run_single_image_3d(
    image_path: str | Path,
    output_dir: str | Path,
    sf3d_repo: str | Path,
    python_executable: str | None = None,
) -> dict:
    """Run the optional Stable Fast 3D backend and record inference limits.

    The SF3D repository, model weights, accepted model terms, and compatible
    PyTorch/CUDA environment must be installed separately by the operator.
    """
    image = Path(image_path).expanduser().resolve()
    repo = Path(sf3d_repo).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    runner = repo / "run.py"
    if not image.is_file():
        raise FileNotFoundError(image)
    if not runner.is_file():
        raise FileNotFoundError(f"Stable Fast 3D run.py not found: {runner}")

    backend_out = out / "single_image_3d"
    backend_out.mkdir(parents=True, exist_ok=True)
    command = [
        python_executable or sys.executable,
        str(runner),
        str(image),
        "--output-dir",
        str(backend_out),
    ]
    completed = subprocess.run(
        command, cwd=repo, capture_output=True, text=True, check=False
    )
    if completed.returncode != 0:
        raise RuntimeError(
            "Stable Fast 3D failed. Check its PyTorch/CUDA setup, model access, "
            "and model terms.\n" + completed.stderr[-5000:]
        )

    meshes = sorted(backend_out.rglob("*.glb"))
    if not meshes:
        raise RuntimeError(
            "Stable Fast 3D returned success but no GLB mesh was found in "
            f"{backend_out}. Inspect backend output before retrying."
        )
    mesh = meshes[0]
    if mesh.stat().st_size == 0:
        raise RuntimeError(f"Stable Fast 3D produced an empty mesh: {mesh}")

    digest = hashlib.sha256(image.read_bytes()).hexdigest()
    result = {
        "backend": "Stability-AI/stable-fast-3d",
        "backend_output": str(mesh.relative_to(out)),
        "source_image": image.name,
        "source_sha256": digest,
        "geometry_status": "single_view_model_inference",
        "scale_status": "unknown_without_metric_depth_or_valid_calibration",
        "hidden_surface_status": "model_inferred_not_observed",
        "manufacturing_status": "not_manufacturing_verified",
        "limitations": [
            "A single image does not uniquely determine hidden surfaces or absolute scale.",
            "The generated mesh is a visual 3D reconstruction, not a dimensionally verified CAD solid.",
            "Inspect silhouette, topology, dimensions, and hidden geometry before engineering use.",
            "SF3D model access and license terms must be checked independently before deployment.",
        ],
        "command": command,
        "stdout_tail": completed.stdout[-2000:],
    }
    (backend_out / "reconstruction_manifest.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    return result
