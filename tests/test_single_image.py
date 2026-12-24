from pathlib import Path

import pytest

from lumencad.single_image import run_single_image_3d


def test_single_image_backend_records_mesh_and_inference_limits(tmp_path, monkeypatch):
    image = tmp_path / "object.png"
    image.write_bytes(b"image bytes")
    repo = tmp_path / "sf3d"
    repo.mkdir()
    (repo / "run.py").write_text("# mock runner")
    mesh_dir = tmp_path / "output" / "single_image_3d"
    mesh_dir.mkdir(parents=True)
    mesh = mesh_dir / "mock.glb"

    class Result:
        returncode = 0
        stdout = "done"
        stderr = ""

    def fake_run(command, **kwargs):
        mesh.write_bytes(b"glb")
        return Result()

    monkeypatch.setattr("lumencad.single_image.subprocess.run", fake_run)
    result = run_single_image_3d(image, tmp_path / "output", repo)

    assert result["geometry_status"] == "single_view_model_inference"
    assert result["scale_status"].startswith("unknown")
    assert result["manufacturing_status"] == "not_manufacturing_verified"
    assert (mesh_dir / "reconstruction_manifest.json").is_file()


def test_single_image_backend_requires_model_runner(tmp_path):
    image = tmp_path / "object.png"
    image.write_bytes(b"image")
    with pytest.raises(FileNotFoundError):
        run_single_image_3d(image, tmp_path / "output", tmp_path / "missing")
