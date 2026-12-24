import json

import numpy as np
import pytest

from lumencad import cli


def test_sonar_only_cli_does_not_require_or_run_image_pipeline(tmp_path, monkeypatch):
    waveform = np.zeros(2000, dtype=float)
    waveform[1000:1004] = [0.5, 1.0, 0.8, 0.2]
    source = tmp_path / "ascan.npy"
    np.save(source, waveform)
    monkeypatch.setattr(
        "sys.argv",
        [
            "lumencad",
            "--analyze-sonar",
            "--sonar-waveform", str(source),
            "--sonar-sample-rate", "1000000",
            "--sonar-velocity", "4000",
            "--out-dir", str(tmp_path / "out"),
        ],
    )
    monkeypatch.setattr(
        cli, "run_pipeline",
        lambda *args, **kwargs: pytest.fail("image pipeline must not run in sonar-only mode"),
    )
    cli.main()
    manifest = json.loads((tmp_path / "out" / "manifest.json").read_text())
    assert manifest["sonar_analysis"]["candidate_echo_sample_index"] == 1000
    assert "sonar_analysis/acoustic_echo_report.json" in manifest["outputs"]


def test_cli_requires_image_for_combined_image_and_sonar_mode(monkeypatch):
    monkeypatch.setattr(
        "sys.argv",
        [
            "lumencad", "--analyze-sonar",
            "--sonar-waveform", "scan.npy",
            "--sonar-sample-rate", "1000000",
            "--sonar-velocity", "4000",
            "--estimate-depth",
        ],
    )
    with pytest.raises(SystemExit, match="input image is required"):
        cli.main()
