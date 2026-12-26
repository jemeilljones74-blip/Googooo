# LUMEN CAD Prototype Package Builder

## Purpose

The prototype package builder assembles supplied design files and engineering evidence into a traceable ZIP dossier. It is a documentation and completeness-control feature; it is not a CAD kernel, design approval, product certification, or authorization to manufacture.

## User workflow

1. Enter the part number, revision, coordinate units, prototype quantity, and intended prototype purpose.
2. Optionally select an existing private LUMEN CAD project and choose its saved CAD outputs; the application reads those artifacts through the authenticated project store and verifies their stored hashes.
3. Identify critical features from the approved design definition.
4. Add any additional native CAD or neutral 3D model, drawing, BOM, material/process specifications, and inspection evidence not already saved in the selected project.
5. Assign a role to every selected saved or uploaded file and review the automatically suggested role.
6. Generate and save the dossier in the authenticated user's private LUMEN CAD project workspace.

## Package structure

- `00_README.txt`: package identity and release limitations.
- `01_package_manifest.json`: part/revision metadata, file roles, byte counts, SHA-256 digests, blockers, and decision boundary.
- `files/<role>/<filename>`: original uploaded files, preserved byte-for-byte.

## Completeness screening

The builder flags missing model data, dimensioned drawing, BOM, material specification, manufacturing process, inspection plan, intended use, critical-feature list, or prototype quantity. A blocker-free dossier is still labeled `DRAFT_REQUIRES_ENGINEERING_REVIEW`; the software never marks a package approved or authorizes manufacture.

## Data controls

- Explicit part number, revision, and coordinate units are required.
- Uploads are restricted by filename, extension, individual file size, and aggregate size.
- Path traversal, nested paths, duplicate filenames, empty files, and unsupported roles are rejected.
- SHA-256 is calculated from the exact uploaded bytes.
- No dimensions, tolerances, materials, process parameters, acceptance limits, or approvals are inferred or fabricated.
- Source files are retained in the generated archive without geometry alteration.

## Verification required before external prototype handoff

A qualified and authorized reviewer must verify that the native/neutral geometry and drawings agree, dimensions and tolerances are approved and inspectable, material and process are selected, the BOM is complete, critical features and acceptance criteria are defined, and all files share the same revision. Safety-critical or regulated designs require the applicable specialist and regulatory review.

## Current limitations

The builder accepts supplied vector drawings (SVG/DXF/PDF) and prior project archives as traceable reference inputs, without extracting or modifying them. It does not generate native parametric CAD, dimensioned drawings, GD&T, CAM toolpaths, manufacturing process plans, material certificates, structural analysis, or inspection results. Those must be created and verified separately. A STEP/STL/GLB file, watertight mesh, passing software test, or complete ZIP dossier is not proof that a physical article is safe or fit for use.
