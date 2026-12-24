import subprocess
from pathlib import Path

import pytest

from lumencad import multiview

def _images(folder, count=3):
    folder.mkdir()
    for i in range(count):
        (folder / f'image_{i}.jpg').write_bytes(f'image-{i}'.encode())

def test_multiview_runs_sparse_and_dense_stages_and_writes_manifest(tmp_path, monkeypatch):
    image_dir = tmp_path / 'images'
    _images(image_dir)
    monkeypatch.setattr(multiview.shutil, 'which', lambda _: '/usr/bin/colmap')
    calls = []
    def fake_run(command, **kwargs):
        calls.append(command[1])
        if command[1] == 'mapper':
            (tmp_path / 'out' / 'sparse' / '0').mkdir(parents=True)
        if command[1] == 'stereo_fusion':
            target = Path(command[command.index('--output_path') + 1])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b'ply-data')
        return subprocess.CompletedProcess(command, 0, 'ok', '')
    monkeypatch.setattr(multiview.subprocess, 'run', fake_run)
    result = multiview.run_multiview_reconstruction(image_dir, tmp_path / 'out')
    assert calls == ['feature_extractor', 'exhaustive_matcher', 'mapper', 'image_undistorter', 'patch_match_stereo', 'stereo_fusion']
    assert result['image_count'] == 3
    assert result['scale_status'].startswith('arbitrary_scale')
    assert (tmp_path / 'out' / 'dense' / 'fused.ply').is_file()

def test_multiview_requires_minimum_images(tmp_path):
    image_dir = tmp_path / 'images'
    _images(image_dir, count=2)
    with pytest.raises(ValueError, match='At least 3'):
        multiview.run_multiview_reconstruction(image_dir, tmp_path / 'out')

def test_multiview_stops_when_colmap_stage_fails(tmp_path, monkeypatch):
    image_dir = tmp_path / 'images'
    _images(image_dir)
    monkeypatch.setattr(multiview.shutil, 'which', lambda _: '/usr/bin/colmap')
    def fail(command, **kwargs):
        return subprocess.CompletedProcess(command, 1, '', 'synthetic failure')
    monkeypatch.setattr(multiview.subprocess, 'run', fail)
    with pytest.raises(RuntimeError, match='feature_extractor'):
        multiview.run_multiview_reconstruction(image_dir, tmp_path / 'out')



def test_multiview_can_generate_poisson_surface_mesh(tmp_path, monkeypatch):
    image_dir = tmp_path / "images"
    _images(image_dir)
    monkeypatch.setattr(multiview.shutil, "which", lambda _: "/usr/bin/colmap")
    calls = []

    def fake_run(command, **kwargs):
        stage = command[1]
        calls.append(stage)
        if stage == "mapper":
            (tmp_path / "out" / "sparse" / "0").mkdir(parents=True)
        if stage == "stereo_fusion":
            target = Path(command[command.index("--output_path") + 1])
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"ply-cloud")
        if stage == "poisson_mesher":
            target = Path(command[command.index("--output_path") + 1])
            target.write_bytes(b"ply-mesh")
        return subprocess.CompletedProcess(command, 0, "ok", "")

    monkeypatch.setattr(multiview.subprocess, "run", fake_run)
    result = multiview.run_multiview_reconstruction(
        image_dir, tmp_path / "out", create_mesh=True
    )
    assert calls[-1] == "poisson_mesher"
    assert result["surface_mesh"] == "dense/meshed-poisson.ply"
    assert result["surface_mesh_status"] == "poisson_mesh_generated_pending_review"
    assert (tmp_path / "out" / "dense" / "meshed-poisson.ply").read_bytes() == b"ply-mesh"
