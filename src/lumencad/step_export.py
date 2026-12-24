from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def export_mesh_to_step(
    mesh_path: str | Path,
    output_path: str | Path,
    freecad_cmd: str | None = None,
    tolerance: float = 0.1,
) -> dict:
    """Export a triangle mesh as a faceted STEP B-rep using FreeCAD.

    This is a surface-facet conversion, not parametric feature recognition.
    Input units are preserved; they are not inferred or converted.
    """
    source = Path(mesh_path).expanduser().resolve()
    target = Path(output_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    if tolerance <= 0:
        raise ValueError("tolerance must be positive.")
    executable = freecad_cmd or shutil.which("FreeCADCmd") or shutil.which("freecadcmd")
    if not executable:
        raise RuntimeError(
            "FreeCAD command-line executable was not found. Install FreeCAD and "
            "pass --freecad-cmd with the executable path."
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="lumencad-step-") as tmp:
        macro = Path(tmp) / "mesh_to_step.FCMacro"
        macro_report = Path(tmp) / "conversion_report.json"
        script = r'''
import json, os, sys, traceback
import FreeCAD as App
import Mesh, Part, Import

mesh_path = os.environ["LUMENCAD_STEP_SOURCE"]
step_path = os.environ["LUMENCAD_STEP_TARGET"]
report_path = os.environ["LUMENCAD_STEP_REPORT"]
doc = App.newDocument("LumenFacetedSTEP")
try:
    mesh = Mesh.Mesh(mesh_path)
    if mesh.CountFacets == 0:
        raise RuntimeError("Input mesh contains no facets")
    shape = Part.Shape()
    shape.makeShapeFromMesh(mesh.Topology, 0.1)
    if shape.isNull():
        raise RuntimeError("FreeCAD produced a null shape")
    obj = doc.addObject("PartDesign::Feature", "FacetedMesh")
    obj.Label = "Faceted mesh conversion (not parametric CAD)"
    obj.Shape = shape
    doc.recompute()
    if not obj.Shape.isValid():
        raise RuntimeError("Converted B-rep failed FreeCAD shape validity check")
    Import.export([obj], step_path)
    if not os.path.isfile(step_path) or os.path.getsize(step_path) == 0:
        raise RuntimeError("STEP export file is missing or empty")
    report = {
        "status": "exported",
        "input_facets": int(mesh.CountFacets),
        "brep_faces": int(len(obj.Shape.Faces)),
        "shape_valid": bool(obj.Shape.isValid()),
        "step_bytes": int(os.path.getsize(step_path)),
    }
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
except Exception as exc:
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump({"status":"failed","error":str(exc),"traceback":traceback.format_exc()}, f, indent=2)
    raise
finally:
    App.closeDocument(doc.Name)
'''
        # The tolerance is injected as a literal after validating it is numeric and positive.
        script = script.replace("mesh.Topology, 0.1", "mesh.Topology, " + repr(float(tolerance)))
        macro.write_text(script, encoding="utf-8")
        completed = subprocess.run(
            [executable, str(macro), str(source), str(target), str(macro_report)],
            capture_output=True, text=True, check=False,
            env={**os.environ, "LUMENCAD_STEP_SOURCE": str(source),
                 "LUMENCAD_STEP_TARGET": str(target),
                 "LUMENCAD_STEP_REPORT": str(macro_report)},
        )
        if not macro_report.is_file():
            raise RuntimeError(
                "FreeCAD did not produce a conversion report. "
                + completed.stderr[-3000:]
            )
        backend_report = json.loads(macro_report.read_text(encoding="utf-8"))
        if completed.returncode != 0 or backend_report.get("status") != "exported":
            raise RuntimeError(
                "FreeCAD STEP conversion failed: "
                + json.dumps(backend_report)
                + completed.stderr[-3000:]
            )
    return {
        "source_mesh": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "output_step": str(target),
        "backend": "FreeCAD / Open CASCADE",
        "conversion_type": "faceted_mesh_to_brep",
        "parametric_feature_recognition": False,
        "input_coordinate_units": "preserved_unknown_unless_calibrated",
        "tolerance_model_units": float(tolerance),
        "backend_report": backend_report,
        "manufacturing_status": "not_approved; requires dimensional, geometric, material, and engineering review",
        "limitations": [
            "This exports mesh facets as B-rep faces; it does not infer editable sketches, holes, radii, or design intent.",
            "Mesh noise and triangle density can produce a large STEP file.",
            "STEP geometry inherits the source mesh units; no scale is inferred.",
            "A valid STEP file is not evidence of dimensional accuracy or manufacturing readiness."
        ],
    }
