from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

SUPPORTED = {'.jpg', '.jpeg', '.png', '.tif', '.tiff', '.bmp'}

def run_multiview_reconstruction(image_dir, output_dir, colmap_executable='colmap',
                                camera_model='OPENCV', quality='medium',
                                min_images=3, scale_reference=None, create_mesh=False):
    """Run COLMAP SfM and dense stereo on a folder of overlapping photographs.
    Output scale is arbitrary unless independently constrained by a measured reference.
    """
    if quality not in {'low', 'medium', 'high'}:
        raise ValueError("quality must be one of: low, medium, high")
    images = Path(image_dir).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not images.is_dir():
        raise NotADirectoryError(images)
    files = sorted(p for p in images.iterdir() if p.is_file() and p.suffix.lower() in SUPPORTED)
    if len(files) < min_images:
        raise ValueError(f'At least {min_images} supported images are required; found {len(files)}.')
    executable = shutil.which(colmap_executable) if not Path(colmap_executable).is_file() else str(Path(colmap_executable).resolve())
    if not executable:
        raise RuntimeError('COLMAP executable not found. Install COLMAP and put colmap on PATH.')
    out.mkdir(parents=True, exist_ok=True)
    database = out / 'database.db'
    sparse = out / 'sparse'
    dense = out / 'dense'
    sparse.mkdir(exist_ok=True)
    sparse_commands = [
        [executable, 'feature_extractor', '--database_path', str(database), '--image_path', str(images), '--ImageReader.camera_model', camera_model],
        [executable, 'exhaustive_matcher', '--database_path', str(database)],
        [executable, 'mapper', '--database_path', str(database), '--image_path', str(images), '--output_path', str(sparse)],
    ]
    logs = []
    for command in sparse_commands:
        run = subprocess.run(command, capture_output=True, text=True, check=False)
        logs.append({'command': command, 'returncode': run.returncode, 'stdout_tail': run.stdout[-1500:], 'stderr_tail': run.stderr[-3000:]})
        if run.returncode != 0:
            (out / 'reconstruction_log.json').write_text(json.dumps(logs, indent=2), encoding='utf-8')
            raise RuntimeError(f'COLMAP command failed ({command[1]}): {run.stderr[-3000:]}')
    model = sparse / '0'
    if not model.is_dir():
        raise RuntimeError('COLMAP mapper produced no sparse model; check image overlap, texture, blur, and matching logs.')
    commands = [
        [executable, 'image_undistorter', '--image_path', str(images), '--input_path', str(model), '--output_path', str(dense), '--output_type', 'COLMAP'],
        [executable, 'patch_match_stereo', '--workspace_path', str(dense), '--workspace_format', 'COLMAP', '--PatchMatchStereo.geom_consistency', 'true', '--PatchMatchStereo.max_image_size', {'low': '1200', 'medium': '2000', 'high': '3200'}[quality]],
        [executable, 'stereo_fusion', '--workspace_path', str(dense), '--workspace_format', 'COLMAP', '--input_type', 'geometric', '--output_path', str(dense / 'fused.ply')],
    ]
    for command in commands:
        run = subprocess.run(command, capture_output=True, text=True, check=False)
        logs.append({'command': command, 'returncode': run.returncode, 'stdout_tail': run.stdout[-1500:], 'stderr_tail': run.stderr[-3000:]})
        if run.returncode != 0:
            (out / 'reconstruction_log.json').write_text(json.dumps(logs, indent=2), encoding='utf-8')
            raise RuntimeError(f'COLMAP command failed ({command[1]}): {run.stderr[-3000:]}')
    cloud = dense / 'fused.ply'
    if not cloud.is_file() or cloud.stat().st_size == 0:
        raise RuntimeError('COLMAP reported success but did not produce a non-empty fused point cloud.')
    mesh_path = None
    if create_mesh:
        candidate_mesh = dense / 'meshed-poisson.ply'
        command = [executable, 'poisson_mesher', '--input_path', str(cloud), '--output_path', str(candidate_mesh)]
        run = subprocess.run(command, capture_output=True, text=True, check=False)
        logs.append({'command': command, 'returncode': run.returncode, 'stdout_tail': run.stdout[-1500:], 'stderr_tail': run.stderr[-3000:]})
        if run.returncode != 0 or not candidate_mesh.is_file() or candidate_mesh.stat().st_size == 0:
            (out / 'reconstruction_log.json').write_text(json.dumps(logs, indent=2), encoding='utf-8')
            raise RuntimeError(f'COLMAP Poisson meshing failed: {run.stderr[-3000:]}')
        mesh_path = candidate_mesh
    digest = hashlib.sha256()
    for path in files:
        digest.update(path.name.encode('utf-8'))
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    result = {
        'backend': 'COLMAP structure-from-motion and multi-view stereo',
        'image_count': len(files),
        'image_set_sha256': digest.hexdigest(),
        'camera_model': camera_model,
        'quality': quality,
        'sparse_model': str(model.relative_to(out)),
        'dense_point_cloud': str(cloud.relative_to(out)),\n        'surface_mesh': str(mesh_path.relative_to(out)) if mesh_path else None,
        'scale_status': 'metric_reference_supplied_but_requires_independent_scale_verification' if scale_reference else 'arbitrary_scale_unless_independently_constrained',
        'scale_reference': scale_reference,
        'manufacturing_status': 'not_manufacturing_verified',\n        'surface_mesh_status': 'poisson_mesh_generated_pending_review' if mesh_path else 'not_requested',
        'limitations': ['Requires overlapping views with adequate parallax and texture.', 'Reflective, transparent, textureless, moving, and occluded surfaces may reconstruct poorly.', 'A successful reconstruction is not a dimensional inspection or CAD solid.', 'Scale reference is recorded but not automatically certified.'],
        'commands': logs,
    }
    (out / 'multiview_reconstruction_manifest.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result
