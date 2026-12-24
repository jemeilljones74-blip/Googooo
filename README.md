# LUMEN CAD — Vision-to-Engineering

An image-to-CAD starter project that converts a supplied image into a traced 2D SVG profile and an editable OpenSCAD extrusion.

## Current working scope

- Load a local raster image (PNG, JPEG, BMP, TIFF supported by OpenCV).
- Detect visible boundaries and extract closed contours.
- Export an SVG profile with even-odd fill handling.
- Generate an OpenSCAD file that imports the SVG and creates a configurable linear extrusion.
- Record the source image SHA-256, pixel dimensions, processing settings, and calibration metadata in a JSON manifest.

## Important geometry limits

This first module reconstructs **visible 2D outlines**, not a complete physical object. A single uncalibrated image does not establish real-world scale, hidden surfaces, depth, material, or manufacturing tolerances. The default output is an unscaled profile. If a known reference length is supplied, the tool records the calibration and scales the profile accordingly. The extrusion depth is a user-selected modeling parameter, not a depth inferred from the photograph.

Multi-view reconstruction, camera calibration, feature recognition, editable parametric constraints, and validated engineering drawings are later milestones.

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m lumencad.cli input.jpg --out-dir output --extrusion 5
```

Open `output/profile.scad` in OpenSCAD. The generated SCAD imports `profile.svg` from the same output directory.

Optional scale calibration: if a known object length spans 420 pixels and is 84 mm long:

```bash
python -m lumencad.cli input.jpg --out-dir output --reference-pixels 420 --reference-mm 84
```

## Repository layout

- `src/lumencad/`: image processing and export code
- `tests/`: automated tests
- `docs/ROADMAP.md`: staged development and verification gates

## Project status

MVP foundation. The software outputs are editable profile geometry, not manufacturing-release CAD. Each generated manifest explicitly records assumptions and limitations.
