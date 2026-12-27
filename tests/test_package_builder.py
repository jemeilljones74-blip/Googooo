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
        ("part.svg", b"<svg/>", "drawing"),
        ("source-project.zip", b"ZIP-DATA", "reference"),
        ("bom.csv", b"item,part,qty\\n1,part,1\\n", "bom"),
    ]


def test_builds_traceable_draft_package_with_hashes():
    payload, manifest = build_prototype_package(
        part_number="M2-CAL-01",
        revision="A",
        coordinate_units="mm",
        files=_files(),
        material_specification="ASTM A36 steel, supplier certificate required",
        manufacturing_process="CNC machining, supplier process plan required",
        prototype_quantity=1,
        intended_use="Non-powered software calibration coupon",
        critical_features="Overall envelope and six internal contours",
        inspection_plan="Inspect drawing dimensions and specified tolerances using calibrated instruments",
    )
    assert manifest["package_status"] == "DRAFT_REQUIRES_ENGINEERING_REVIEW"
    assert manifest["manufacturing_release_authorized"] is False
    assert manifest["blockers"] == []
    assert any(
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



def test_explicit_placeholders_remain_blockers():
    _, manifest = build_prototype_package(
        part_number="TEST-2",
        revision="A",
        coordinate_units="mm",
        files=[
            ("shape.step", b"step", "neutral_3d"),
            ("drawing.pdf", b"pdf", "drawing"),
            ("bom.csv", b"csv", "bom"),
        ],
        material_specification="Material to be approved",
        manufacturing_process="TBD",
        prototype_quantity=1,
        intended_use="Functional test article",
        critical_features="Critical dimensions from drawing",
        inspection_plan="Pending approval",
    )
    assert "material_grade_or_specification_not_defined" in manifest["blockers"]
    assert "manufacturing_process_not_selected" in manifest["blockers"]
    assert "inspection_and_acceptance_plan_missing" in manifest["blockers"]
