# M2-CAL-01 — Calibration & Geometry Validation Article

**Status:** Preliminary concept; engineering review required  
**Part:** M2-CAL-01 | **Revision:** A (concept) | **Units:** mm  
**Project:** LUMEN / M2 Energy & Matter

## 1. Purpose
A non-powered planar calibration coupon to exercise image-to-profile reconstruction, outside-boundary detection, internal-hole classification, slot recognition, dimensional calibration and export validation. It is a metrology/software test artifact, not an operational M2 energy component.

## 2. Proposed nominal geometry
| Feature | Proposed nominal |
|---|---:|
| Overall length | 100 mm |
| Overall width | 60 mm |
| Thickness | 8 mm |
| Four corner holes | Ø6 mm |
| Corner-hole center offsets | 12 mm from adjacent edges |
| Central hole | Ø12 mm at (0, 0) |
| Obround slot | 24 × 6 mm |
| Slot center | (0, 20) mm; slot axis parallel to X |

The slot is intentionally offset from the central hole so the two internal features remain distinct for image-recognition and contour-classification tests. Parametric source: M2-CAL-01.scad. These are proposed concept dimensions, not measured or supplier-confirmed values and not released manufacturing dimensions.

## 3. Proposed datums and inspection
- Datum A: primary broad face, established by inspection fixture.
- Datum B: long outside edge after edge/straightness requirements are approved.
- Datum C: adjacent short outside edge.
- Inspect overall X/Y, thickness, hole diameters and center coordinates, slot width/length and slot center.
- Record instrument ID, calibration status, resolution, uncertainty, operator, environment and raw readings.
- Use at least two independently measured reference spans on the same planar face for image scale calibration. Record homography inputs and reprojection residual when used.

## 4. Material, tolerances and process
Not assigned in this concept revision. Do not infer tolerances from CAD or assume a material grade. Responsible engineering authority must approve tolerances from functional requirements and selected process. Material grade/condition, stock certification, finish, edge breaks, coating and process route require supplier and engineering review. CNC milling and waterjet-plus-finish-machining are candidates only, not selected processes.

## 5. Acceptance workflow
1. Approve revision, units, material and process traveler.
2. Verify physical-part traceability to approved drawing and CAD hash.
3. Inspect all features against approved tolerance schedule.
4. Record actual readings, uncertainty and equipment calibration evidence.
5. Run LUMEN CAD capture, contour extraction, joining/classification, calibration and export.
6. Compare CAD-derived dimensions with independent metrology; preserve raw readings.
7. Check geometry topology and export integrity.
8. Resolve nonconformances and obtain independent engineering approval.

No numerical acceptance limits are established here. Approve them before fabrication. A software test or watertight mesh does not qualify a physical part.

## 6. Required release dossier
Approved drawing/CAD/hash; material certificate; manufacturing traveler; calibration and instrument records; dimensional inspection with raw readings and uncertainty; CAD-to-metrology comparison; geometry/export validation; nonconformance records; independent engineering review and signed release decision.

## 7. Qualification state
**NOT QUALIFIED — NOT RELEASED FOR MANUFACTURE.** Qualification requires approved drawing and tolerances, selected material/process, a fabricated traceable article, actual inspection evidence and independent release-authority review.
