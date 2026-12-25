# LUMEN CAD — Contour, Repair, Classification & Calibration Test Plan

**Applies to:** M2-CAL-01, Revision A-CONCEPT  
**Status:** Software verification plan; engineering approval required  
**Scope:** 2D image/profile processing and dimensional calibration. This plan does not define physical manufacturing tolerances.

## 1. Reference geometry and expected topology

Use the frozen M2-CAL-01 concept model as the synthetic ground-truth source:
- Outer profile: rectangle, 100 × 60 mm.
- Internal features: four Ø6 mm circles, one Ø12 mm circle, one 24 × 6 mm obround.
- Obround center: (0, 20) mm; major axis parallel to X.
- Nominal thickness: 8 mm (not used for 2D contour scale calibration).

Expected planar topology at an unobstructed face:
- One exterior closed contour.
- Six interior closed contours.
- No contour intersections or merged interior features.
- Every contour has an explicit role (outer boundary or interior opening) and a stable feature identifier.

## 2. Processing stages and requirements

### 2.1 Image acquisition and calibration
- Preserve original image pixels and metadata; never overwrite source evidence.
- Require a known calibration target or at least two independently measured reference spans in the same plane as the profile.
- Estimate scale and, where needed, planar perspective transform.
- Reject or flag degenerate calibration geometry, inconsistent reference lengths, insufficient image resolution and excessive reprojection residual.
- Persist calibration method, reference coordinates, solved transform, residuals, units and uncertainty estimate.

### 2.2 Contour extraction
- Extract candidate contours from a threshold/segmentation mask without silently dropping small components.
- Preserve hierarchy and parent-child relationships.
- Normalize contour winding only after role classification; retain raw contour ordering for audit.
- Report open contours, self-intersections, duplicate contours, near-zero-area contours and image-border truncation as explicit diagnostics.

### 2.3 Joining and repair
- Join contour fragments only when endpoints meet a configured, scale-aware tolerance and the proposed join is unambiguous.
- Never bridge separate features solely because they are close.
- Preserve original fragments and record every repair operation, endpoint pair, gap length, method and confidence.
- Do not silently repair self-intersections, large gaps or ambiguous branches. Return a review-required result.
- Make repair deterministic for identical input and configuration.

### 2.4 Outer-boundary / internal-hole classification
- Use contour hierarchy and containment tests, not area alone.
- Classify one exterior boundary and nested internal openings for this single-part planar coupon.
- Flag multiple disconnected exterior regions, nested islands, touching contours and ambiguous containment for review rather than guessing.
- Confirm expected M2-CAL-01 topology: one outer + six interior contours.

### 2.5 Dimensional calibration and geometry output
- Convert pixel coordinates to millimetres using the recorded transform.
- Calculate overall envelope, hole diameters/centres, slot width/length/centre and feature-to-datum coordinates.
- Report unrounded values, rounded display values, transform residual and propagated measurement uncertainty separately.
- Export geometry with explicit units and coordinate frame; reject invalid or non-finite coordinates.
- Keep raster-derived dimensions separate from nominal CAD reference values.

## 3. Verification matrix

| ID | Input condition | Expected behavior |
|---|---|---|
| CT-01 | Clean synthetic coupon image | 1 outer + 6 interior contours |
| CT-02 | Slight threshold variation | Same feature count; bounded coordinate drift |
| CT-03 | Small contour gap below configured join threshold | Repair recorded; closed contour |
| CT-04 | Gap above join threshold | No automatic join; review required |
| CT-05 | Two distinct nearby openings | Remain separate; no false bridge |
| CT-06 | Duplicate contour | Duplicate flagged; source retained |
| CT-07 | Self-intersecting contour | Error/review diagnostic; no silent repair |
| CT-08 | Crop cuts outer boundary | Truncation flagged; no complete-profile claim |
| CL-01 | Two or more known planar reference spans | Transform solved and residual reported |
| CL-02 | Collinear/degenerate calibration references | Calibration rejected |
| CL-03 | Perspective-distorted planar image | Homography applied; residual reported |
| CL-04 | Reference lengths inconsistent beyond configured limit | Calibration rejected or review required |
| CL-05 | Missing units or scale evidence | No mm-valued output |
| CL-06 | Synthetic known geometry | Compare all measured features to CAD truth; report signed and absolute errors |
| EX-01 | Valid closed profile | Valid unit-labelled geometry export |
| EX-02 | Open/invalid profile | Export blocked or explicitly marked incomplete |
| EX-03 | Repeated identical input/config | Deterministic output and repair log |

## 4. Acceptance metrics to be approved

Before software release, the responsible engineering authority must approve:
- Maximum contour positional error for the intended image resolution.
- Maximum dimensional error for each feature class.
- Calibration reprojection-residual limit.
- Maximum permissible automatic-join gap, expressed in calibrated units and constrained by feature spacing.
- Minimum detectable feature size and minimum separation.
- Confidence thresholds and mandatory human-review conditions.
- Export validity and deterministic-repeat criteria.

Do not invent numeric thresholds from the nominal CAD dimensions. Establish them from camera/lens setup, image resolution, calibration-target accuracy, intended use and measured system performance.

## 5. Required run evidence

For every test execution retain:
- Input image and its hash.
- Ground-truth model and hash.
- Software version/commit and dependency versions.
- Full configuration and threshold values.
- Raw and processed masks, raw contours and classified contours.
- Join/repair event log.
- Calibration transform, reference points and residuals.
- Per-feature dimensional comparison and uncertainty.
- Exported geometry and validation report.
- Pass/fail result, warnings and reviewer disposition.

## 6. Exit criteria

The software verification stage may be proposed for approval only when all mandatory tests pass, negative cases fail safely, results are repeatable, and the complete evidence bundle is retained. Approval of this software test plan does not qualify a fabricated part or authorize manufacturing release.
