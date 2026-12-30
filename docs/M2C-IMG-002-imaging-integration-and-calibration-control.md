# M2C-IMG-002 — Imaging Integration and Calibration Control Specification

**Program:** LUMEN M2-C — Structural Organization Demonstrator  
**Revision:** 0.1 — DRAFT / PENDING ENGINEERING REVIEW  
**Originator, inventor and project owner:** Jemeill Llamar Jones  
**Parent:** M2C-IMG-001 Rev 0.1; M2C-MET-002 Rev 0.1; M2C-DATA-002 Rev 0.1; M2C-IFM-001 Rev 0.1  
**Date:** 30 December 2026

## 1. Purpose

Define how the imaging subsystem is identified, registered, calibrated, synchronized and integrated with the M2-C measurement and data-record systems. The specification establishes controlled interfaces and evidence requirements without selecting unverified optical components or assigning unsupported performance values.

## 2. Functional boundary

The imaging subsystem acquires native image evidence of the approved sample region and supplies traceable image metadata to the acquisition system. Image-derived measurements may support verification only when the applicable calibration, coordinate registration, uncertainty and acceptance rule have been approved and demonstrated.

The imaging subsystem does not independently establish sample position, machine accuracy or physical process success. Commanded stage coordinates and image-derived coordinates shall remain separately identified.

## 3. Configuration identity

Each imaging configuration shall uniquely identify:
- camera manufacturer, model, serial number and hardware revision;
- lens manufacturer, model, serial number and configuration;
- illumination source, driver and selected operating setting;
- mounting assembly and relevant mechanical drawing revisions;
- acquisition software, firmware and configuration revision;
- calibration artifact identity and certificate/reference;
- image-processing software and parameter-set revision;
- coordinate frame, datum and registration transformation identity.

A change to a component, mount, focus, working distance, sample plane, illumination geometry or processing configuration shall trigger documented impact assessment and recalibration decision. The decision and rationale shall be retained in the configuration record.

## 4. Acquisition sequence

1. Verify approved machine configuration, imaging configuration and procedure revisions.
2. Verify camera/lens/illumination identities and calibration status.
3. Confirm the approved sample, target and reference-artifact identities.
4. Establish focus and illumination using the approved procedure; record settings.
5. Verify field coverage and reference visibility before acquiring evidence.
6. Record coordinate frame and image-to-machine registration reference.
7. Acquire native images and synchronized event metadata.
8. Preserve original image bytes and create integrity digests at ingestion.
9. Generate processed derivatives only under a version-controlled procedure.
10. Retain source-to-derivative lineage, processing parameters and all exclusions.
11. Complete calibration/quality checks and route the evidence package for independent review.

## 5. Calibration and registration controls

Calibration shall be performed using a suitable traceable reference artifact and an approved procedure. The calibration record shall identify the artifact, certificate, instrument configuration, environment, operator, date, method, fitted model, residuals and uncertainty.

The approved method shall address applicable scale, distortion, perspective, focus, working distance and sample-plane effects. Calibration validity conditions and recalibration triggers shall be defined before use.

Image-to-machine registration shall be separately verified. The transformation record shall include coordinate-frame definitions, calibration observations, fitted parameters, residuals, uncertainty and independent check results. A calibration of image scale alone does not establish registration to machine coordinates.

## 6. Interface contract

| Interface | Producer → consumer | Required information |
|---|---|---|
| IMG-IF-01 | Imaging → DATA | Native image, image ID, timestamp, camera/channel identity, digest and metadata |
| IMG-IF-02 | Imaging → MET | Calibration identity, image scale model, uncertainty and reference-artifact record |
| IMG-IF-03 | Imaging ↔ CTRL | Trigger/event identity, synchronized timestamps and acquisition state |
| IMG-IF-04 | Imaging ↔ FRM | Mounting datum, mechanical configuration and stability evidence |
| IMG-IF-05 | Imaging ↔ SMP | Sample identity, region of interest and approved target/reference definition |
| IMG-IF-06 | Imaging ↔ XY/Z | Coordinate-frame and registration references; commanded position remains distinct from measured position |
| IMG-IF-07 | Imaging ↔ TOOL | Clearance and line-of-sight interface review |
| IMG-IF-08 | Imaging → VV | Traceable raw and processed evidence references for each applicable requirement |

All interface values and tolerances shall be allocated in the approved ICD and verified against controlled drawings and selected component data.

## 7. Verification matrix

| ID | Verification activity | Required evidence |
|---|---|---|
| IMG-002-V01 | Configuration identity completeness | Controlled camera/lens/illumination/mount/software register |
| IMG-002-V02 | Field coverage | Calibrated reference image and approved coverage assessment |
| IMG-002-V03 | Scale and distortion calibration | Calibration report, residuals and uncertainty |
| IMG-002-V04 | Focus and depth-of-field suitability | Approved test record across declared sample plane/range |
| IMG-002-V05 | Illumination repeatability | Repeated observations and controlled setting records |
| IMG-002-V06 | Image-to-machine registration | Transformation report and independent reference check |
| IMG-002-V07 | Trigger/time synchronization | Synchronized event and image timestamp evidence |
| IMG-002-V08 | Raw-data integrity | Native image preservation and digest verification |
| IMG-002-V09 | Derivative lineage | Reproducible processing record with source links and parameters |
| IMG-002-V10 | Mechanical integration | Reviewed mounting, clearance and stability evidence |
| IMG-002-V11 | Independent review | Signed disposition of results and deviations |

## 8. Engineering inputs remaining under controlled allocation

The approved use case and selected component data must establish field of view, minimum feature, working distance, depth of field, sensor format/pixel pitch, lens performance, exposure range, illumination geometry, frame rate, environmental range, registration tolerance and uncertainty target. No value is inferred from the provisional machine envelope.

## 9. Status

**DRAFT / PENDING ENGINEERING REVIEW.** This specification establishes integration and calibration controls. It does not select a camera or lens, certify optical performance, claim completed calibration, establish machine accuracy, authorize procurement or fabrication, or represent physical verification as complete.

## 10. Revision history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 30 Dec 2026 | Initial imaging integration and calibration control specification derived from M2C-IMG-001 and coordinated data/metrology records. |

**Attribution:** Jemeill Llamar Jones — originator, inventor and project owner. LUMEN is an initiative of MANSA AURUM LUMEN VENTURES, INC.
