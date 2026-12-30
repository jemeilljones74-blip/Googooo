# M2C-G0-DEC-002 — Candidate A Baseline Selection and Design Input Freeze

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1  
**Date:** 30 December 2026  
**Creator, Founder and Project Owner:** Jemeill Llamar Jones  
**Enterprise:** MANSA AURUM LUMEN VENTURES, INC.  
**Authority:** Owner's explicit instruction to proceed with completion and use engineering judgment to advance the work.  
**Source basis:** ER-035; ER-038 Rev 0.1; ER-039; ER-049 Rev 0.1; M2C-PROJECT-CLOSURE-REGISTER Rev 0.9.

## 1. Baseline decision

Advance **Candidate A — characterized microspheres arranged in a two-dimensional periodic array** as the M2-C G0 design-input baseline. Retain **Candidate B — larger precision beads or pins arranged in a two-dimensional pattern** as the documented fallback.

This selection follows the technical comparison and recommendation in ER-049: Candidate A provides clear object characterization, coordinate-defined target geometry, image inspection and independent dimensional measurement, with lower integration complexity than field-assisted, laser-assisted, chemical or multi-part alternatives.

## 2. Frozen process architecture

The M2-C first demonstrator process is defined as:

1. Record sample identity, supplier/lot provenance and measured representative particle dimensions.
2. Inspect and register a clean, stable substrate against a defined datum and fiducial set.
3. Acquire and retain a baseline image.
4. Generate the target array as a controlled coordinate file linked to a dimensioned drawing.
5. Place characterized pre-existing microspheres individually using a qualified low-energy placement interface.
6. Acquire post-placement images under controlled imaging conditions.
7. Measure placed-object coordinates independently against the substrate datum.
8. Compare measured coordinates with target coordinates and report object counts, placement residuals, defects, repeatability and measurement uncertainty.
9. Preserve raw images, motion logs, calibration state, coordinate-file hash, sample/lot identity, environment, software revision and deviations as one traceable run record.

## 3. Architecture decisions

| Element | Baseline decision | Design consequence |
|---|---|---|
| Demonstrator class | Candidate A microsphere array | Design optical and handling capability around characterized microspheres |
| Pattern | Two-dimensional periodic array | Machine-readable coordinate list and dimensioned target drawing are controlled inputs |
| Substrate | Stable, cleanable coupon | Final material and surface treatment selected by compatibility and contamination review |
| Placement | Individual low-energy placement | Tool interface must be qualified for pickup, release, damage and repeatability |
| Imaging | Calibrated optical imaging before and after placement | Field of view, resolution, depth of field and working distance derived from measured sample and target |
| Metrology | Independent dimensional measurement | Calibration and uncertainty budget required before acceptance testing |
| Controls | Untouched, handling-only, reference-placement and blinded-analysis controls | Separate true placement performance from substrate movement, handling effects and image-analysis bias |
| Fallback | Candidate B precision beads/pins | Invoke if Candidate A handling, imaging or contamination feasibility is not demonstrated |

## 4. Design inputs and closure rules

The following inputs remain controlled design variables and must be populated from characterized samples, the selected use case and qualified measurement capability. No catalogue nominal is treated as measured truth.

| Input | Required source of value | Required record |
|---|---|---|
| Particle composition and lot | Supplier documentation and incoming characterization | M2C-SMP-001A |
| Particle size and shape distribution | Calibrated representative measurement | M2C-SMP-001A |
| Substrate material and surface | Compatibility, cleanliness and dimensional inspection | M2C-SMP-001A |
| Array count, pitch, area and edge margin | Owner-selected demonstrator objective and dimensioned target | M2C-REQ-002A |
| Placement error and defect thresholds | Pre-test performance requirement and uncertainty budget | M2C-REQ-002A |
| XYZ travel and payload | Target envelope, substrate/tool mass and service clearance | M2C-XY-001 / M2C-Z-001 |
| Optical performance | Measured particle size, field of view and acceptance tolerance | M2C-OPT-001 |
| Placement interface | Handling feasibility and damage/force characterization | M2C-TOOL-001 |
| Environmental limits | Drift, vibration, humidity and contamination characterization | M2C-ENV-001 |
| Repeatability and throughput | Owner-approved operating use case | M2C-REQ-002A |

## 5. Acceptance calculation

For each target object i, retain target coordinates (x_t,i, y_t,i) and independently measured coordinates (x_m,i, y_m,i). Calculate radial placement residual:

e_i = sqrt((x_m,i - x_t,i)^2 + (y_m,i - y_t,i)^2)

The test report shall include commanded, detected, correctly identified, missing and extra-object counts; mean, median, 95th percentile and maximum radial residual; run-to-run variation; and expanded measurement uncertainty. Numerical pass/fail limits are established in M2C-REQ-002A before the acceptance run and are not selected retrospectively from observed results.

## 6. Controlled records to produce next

| Record | Deliverable |
|---|---|
| M2C-REQ-002A | Target geometry, array definition and numerical acceptance specification |
| M2C-SMP-001A | Sample/substrate material, lot, characterization and compatibility specification |
| M2C-OPT-001 | Optical field-of-view, resolution, depth-of-field and calibration budget |
| M2C-TOOL-001 Rev 0.2 | Placement interface requirements and qualification method |
| M2C-TST-002 | Placement accuracy, repeatability, contamination and damage verification protocol |
| M2C-ENV-001 | Operating environment and drift-control specification |

## 7. Decision record

**Candidate A:** selected as the M2-C baseline for detailed design-input development.  
**Candidate B:** retained as fallback.  
**Process architecture:** frozen at the functional sequence in Section 2.  
**Numeric target and tolerance:** assigned to M2C-REQ-002A after sample/use-case definition and metrology capability are established.  
**Next engineering action:** produce the six controlled records in Section 6 and update the M2-C document index and configuration baseline.

## 8. Attribution

LUMEN was created and founded by **Jemeill Llamar Jones**. M2-C and its engineering development are part of the LUMEN initiative within MANSA AURUM LUMEN VENTURES, INC. The original project concepts, research direction and source records remain attributed to their creator. This revision records the delegated engineering advancement of the Candidate A baseline.

**Revision history:** Rev 0.1 — first baseline selection and process-architecture decision record, 30 December 2026.
