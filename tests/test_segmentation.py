import sys
import types

import cv2
import numpy as np
import pytest

from lumencad.segmentation import run_sam2_segmentation


def test_sam2_requires_checkpoint(tmp_path):
    image = tmp_path / "input.png"
    assert cv2.imwrite(str(image), np.zeros((8, 8, 3), dtype=np.uint8))
    with pytest.raises(FileNotFoundError, match="checkpoint"):
        run_sam2_segmentation(image, tmp_path / "out", tmp_path / "missing.pt", "config.yaml")


def test_sam2_requires_optional_package(tmp_path, monkeypatch):
    image = tmp_path / "input.png"
    checkpoint = tmp_path / "model.pt"
    assert cv2.imwrite(str(image), np.zeros((8, 8, 3), dtype=np.uint8))
    checkpoint.write_bytes(b"weights-placeholder")
    monkeypatch.setitem(sys.modules, "sam2", None)
    with pytest.raises(RuntimeError, match="optional external backend"):
        run_sam2_segmentation(image, tmp_path / "out", checkpoint, "config.yaml")
