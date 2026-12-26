from __future__ import annotations

import hashlib
import io
import json
import zipfile

import pytest

from lumencad.package_builder import build_prototype_package


def _files():
    return [
        ("part.step", b"STEP-DATA", "neutral_3d"),
        ("part.pdf", b"DRAWING-DATA", "drawing"),
        ("bom.csv", b"item,part,qty\\n1,part,1\\n", "bom"),
    ]


def test_builds_traceable_draft_package_with_hashes():
    payload, manifest = build_prototype_package(
        part_number="M2-CAL-01",
        revision="A",
        coordinate_units="mm",
        files=_files(),
        material_specification="Material to be approved by engineering",
        manufacturing_process="Prototype process to be selected by supplier review",
        prototype_quantity=1,
        intended_use="Non-powered software calibration coupon",
        critical_features="Overall envelope and six internal contours",
        inspection_plan="Independent dimensional inspection plan pending approval",
    )
    assert manifest["package_status"] == "DRAFT_REQUIRES_ENGINEERING_REVIEW"
    assert manifest["manufacturing_release_authorized"] is False
    assert manifest["blockers"] == []
    assert manifest["files"][0]["sha256"] == hashlib.sha256(b"bom.csv" if False else b"STEP-DATA").hexdigest() or any(
        item["sha256"] == hashlib.sha256(b"STEP-DATA").hexdigest()
        for item in manifest["files"]
    )
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        assert "00_README.txt" in archive.namelist()
        saved = json.loads(archive.read("01_package_manifest.json"))
        assert saved["part_number"] == "M2-CAL-01"
        assert archive.read("files/neutral_3d/part.step") == b"STEP-DATA"


def test_missing_requirements_are_blockers_not_guessed():
    _, manifest = build_prototype_package(
        part_number="TEST-1",
        revision="A",
        coordinate_units="mm",
        files=[("shape.stl", b"mesh", "mesh")],
    )
    assert "missing_dimensioned_drawing" in manifest["blockers"]
    assert "material_grade_or_specification_not_defined" in manifest["blockers"]
    assert manifest["manufacturing_release_authorized"] is False


@pytest.mark.parametrize("filename", ["../escape.step", "/absolute.step", "folder/file.step", "bad?.step"])
def test_rejects_unsafe_filenames(filename):
    with pytest.raises(ValueError):
        build_prototype_package(
            part_number="TEST-1",
            revision="A",
            coordinate_units="mm",
            files=[(filename, b"x", "neutral_3d")],
        )


def test_rejects_unknown_units_and_duplicate_names():
    with pytest.raises(ValueError):
        build_prototype_package(
            part_number="TEST-1", revision="A", coordinate_units="unknown",
            files=_files(),
        )
    with pytest.raises(ValueError):
        build_prototype_package(
            part_number="TEST-1", revision="A", coordinate_units="mm",
            files=[("part.step", b"a", "neutral_3d"), ("PART.STEP", b"b", "neutral_3d")],
        )
