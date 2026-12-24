import sys
import types

import numpy as np
import pytest

from lumencad.depth import run_depth_estimation


def test_depth_backend_requires_optional_dependencies_when_missing(tmp_path, monkeypatch):
    image = tmp_path / "source.png"
    image.write_bytes(b"placeholder")
    monkeypatch.setitem(sys.modules, "torch", None)
    monkeypatch.setitem(sys.modules, "transformers", None)
    with pytest.raises(RuntimeError, match="optional vision dependencies"):
        run_depth_estimation(image, tmp_path / "out")


def test_depth_backend_requires_existing_source(tmp_path):
    with pytest.raises(FileNotFoundError):
        run_depth_estimation(tmp_path / "missing.png", tmp_path / "out")
