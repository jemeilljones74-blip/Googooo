# LUMEN CAD — Single-Image 3D Reconstruction Mathematics and Plugin Architecture

Owner-originated LUMEN concepts and project decisions remain attributed to Jemeill Llamar Jones. This document records the engineering integration plan; third-party software and published methods retain their own attribution.

## 1. Scope and identifiability

Target workflow: one raster image -> object mask -> monocular depth / learned 3D prior -> camera-space point cloud or implicit 3D representation -> mesh -> editable CAD feature model -> exports.

A single perspective image does not uniquely determine an object's complete 3D geometry. For a pinhole camera, image coordinates satisfy u = fx X/Z + cx and v = fy Y/Z + cy. Scaling X,Y,Z by the same positive factor leaves u,v unchanged. Hidden surfaces are not observed. Therefore a single-image output is a prior-conditioned plausible reconstruction, not a uniquely measured or manufacturing-verified object. The UI and manifest must preserve that distinction.

## 2. Mathematical sequence

### 2.1 Image and camera model
Represent image pixels as p=(u,v,1)^T. Intrinsics K = [[fx,0,cx],[0,fy,cy],[0,0,1]]. With estimated depth D(u,v), back-project:
X = (u-cx)D/fx
Y = (v-cy)D/fy
Z = D
P_camera = (X,Y,Z).

If camera intrinsics are unknown, estimate or assume them and record uncertainty. If depth is relative rather than metric, point-cloud scale is arbitrary until a known length, metric-depth model, or other scale constraint is supplied.

### 2.2 Object segmentation
Estimate foreground mask M(u,v) in [0,1]. Retain the original image and mask. Do not discard occluded/ambiguous boundary labels. A promptable segmentation model is an operator-assisted correction tool, not proof of physical object boundaries.

### 2.3 Monocular depth and learned shape prior
Estimate D(u,v) and uncertainty sigma_D(u,v). A learned single-view mesh model may directly predict a 3D representation. Keep both pathways available:
- Depth pathway: mask + depth + camera -> point cloud.
- Generative shape pathway: masked RGB -> candidate mesh / implicit representation.
Fuse only after alignment and consistency checks. Treat unseen surfaces as inferred.

### 2.4 Point cloud and normals
For neighboring valid 3D points, estimate normals from local covariance. Given neighborhood points P_i, compute centroid mu and covariance C = (1/n) sum_i (P_i-mu)(P_i-mu)^T. The eigenvector associated with the smallest eigenvalue estimates the local surface normal, subject to orientation consistency.

### 2.5 Surface reconstruction
Use Poisson or ball-pivoting reconstruction only when point density and normal quality support it. Remove disconnected components by explicit review; do not silently delete potentially real geometry. Preserve raw point cloud and pre-cleaned mesh.

### 2.6 Mesh-to-CAD fitting
Fit candidate analytic features or parametric surfaces to the reconstructed mesh. A proposed objective is:
L(theta) = lambda_s L_silhouette + lambda_d L_depth + lambda_n L_normal + lambda_m L_mesh + lambda_r L_regularization + lambda_c L_constraints.
Here theta contains CAD parameters. Each loss term must be computed from available evidence; omit unavailable terms rather than fabricate measurements. Constraints may encode symmetry or known dimensions only when justified by the source design or explicit user input. Output residuals and parameter uncertainty.

### 2.7 Calibration and uncertainty
A known reference length L_ref spanning n_ref pixels provides approximate scale s=L_ref/n_ref (length per pixel) only when the reference lies in a compatible plane and perspective effects are handled. Propagate uncertainty; a rough independent-input approximation is:
(relative sigma_s)^2 ~= (sigma_L/L_ref)^2 + (sigma_n/n_ref)^2.
Do not call this a complete camera calibration. For a metric depth map, preserve its model-specific scale definition and calibration evidence.

## 3. Software plugins / modules to integrate

1. **Image intake and provenance** — OpenCV, Pillow; file validation, EXIF orientation, SHA-256, immutable source.
2. **Foreground segmentation** — SAM 2 (optional promptable masks); manual correction and mask versioning.
3. **Monocular depth** — Depth Anything V2; record selected model/checkpoint and whether depth is relative or metric.
4. **Single-image mesh prior** — Stable Fast 3D (SF3D) or TripoSR; generate candidate GLB mesh and texture. This is visual reconstruction, not metrology.
5. **Multi-view upgrade** — COLMAP or DUSt3R/MASt3R for multiple photographs; not required for one-photo mode, but provides stronger geometric constraints.
6. **Point cloud / mesh processing** — Open3D; normals, filtering, Poisson/ball-pivoting, mesh quality checks.
7. **Parametric CAD kernel** — FreeCAD / Open CASCADE; feature tree, constraints, solids, STEP export.
8. **Review and provenance UI** — show source, mask, depth, point cloud, mesh, CAD, confidence/uncertainty and editable assumptions side by side.
9. **Validation harness** — synthetic known-geometry images, held-out multi-view comparisons, reprojection error, mesh metrics, and export round-trip checks.

Keep model runtimes as optional extras rather than mandatory dependencies in the lightweight core. GPU memory, model checkpoints, model licenses, and runtime requirements must be checked before enabling each backend.

## 4. Acceptance tests

- One supplied image produces a saved mask, depth map, candidate mesh, preview and provenance manifest.
- Mesh is non-empty, has finite vertices, and passes basic topology checks.
- Reprojected visible geometry is compared with the source silhouette; report IoU and boundary distance.
- Scale is marked unknown unless supported by metric depth or a defensible calibration.
- A second view, when available, is used to compare consistency; do not use it to pretend the one-image result was uniquely determined.
- CAD conversion produces a feature tree or explicitly reports that the mesh remains a mesh.
- STEP/mesh exports reopen successfully; record units and bounds.
- Test results distinguish synthetic test fixtures from user-provided vehicle references.

## 5. Existing LUMEN research interfaces

Keep CR-001, MSH-005–008, EMD-001 and MJ1 separate. Their equations remain in their own physics domains:
- CR-001 LST and complex dielectric response: material / phonon characterization.
- MSH flux linkage, induced emf, circuit response and energy ledger: electromagnetic vibration harvesting.
- EMD-001 torque, speed, power and electrical-frequency sizing: motor design.
- MJ1 propulsion equations: propulsion research boundary.

These are not substitutes for camera projection, depth estimation or shape reconstruction. The existing Revision E package explicitly distinguishes calculated values, simulations, design assumptions and physical measurements. Preserve those evidence classes.

## 6. Release sequence

A. Add optional segmentation/depth/single-image-mesh backends.
B. Implement a unified reconstruction job interface and artifact manifest.
C. Add mesh inspection and quality metrics.
D. Add FreeCAD/Open CASCADE conversion bridge.
E. Run end-to-end tests on synthetic objects and then owner-supplied reference images.
F. Keep vehicle geometry in a visual/prototype status until dimensions and critical features are independently constrained.
