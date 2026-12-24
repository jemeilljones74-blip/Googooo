# LUMEN CAD — Vision-to-Engineering

LUMEN CAD is being developed as a unified image-to-geometry workflow. It preserves the original image and records which geometry is directly traced, model-inferred, calibrated, or still unknown.



**Customer data isolation foundation:** The Supabase tenant schema and private Storage policies are provided as a reviewed migration draft in [Supabase Tenant Foundation](docs/SUPABASE_TENANT_FOUNDATION.md). The migration has not been applied to a live Supabase project; the current Streamlit/SQLite workspace remains development-only.

**Commercial product direction:** See [the LUMEN CAD Commercial Product Plan](docs/COMMERCIAL_PRODUCT_PLAN.md) for the initial customer workflow and packaging experiments, and the [Product Capability and Release Matrix](docs/PRODUCT_CAPABILITY_AND_RELEASE_MATRIX.md) for the exact distinction between implemented development capabilities, optional integrations, planned features, and production gates. The current app remains a prototype and is not yet ready for confidential customer files or paid customer onboarding. See [Deployment and Production Readiness](docs/DEPLOYMENT_READINESS.md) for the supported container runtime and the controls required before customer onboarding. The [Operations Runbook](docs/OPERATIONS_RUNBOOK.md) provides the controlled setup, test, release, and rollback procedure.

## Engineering history and release evidence

The [LUMEN CAD Development Record](docs/DEVELOPMENT_RECORD.md) is the dated engineering journal for implementation milestones, commit evidence, CI status, security decisions, commercial product direction, and production boundaries. The [Proprietary Work Protection Policy](docs/PROPRIETARY_WORK_PROTECTION.md) records interim handling rules and repository safeguards while formal ownership paperwork is pending. Capability claims are tracked separately in the [Product Capability and Release Matrix](docs/PRODUCT_CAPABILITY_AND_RELEASE_MATRIX.md). The [Completion Master Plan](docs/COMPLETION_MASTER_PLAN.md) defines release exit conditions, and the [Manufacturing Qualification Dossier Guide](docs/MANUFACTURING_QUALIFICATION_DOSSIER.md) documents the evidence-screening workflow and its limits.

## Working modules

### 1. Deterministic 2D profile path
- Load a local raster image.
- Detect visible boundaries and extract closed contours.
- Export an SVG profile and editable OpenSCAD extrusion.
- Optionally export STL when OpenSCAD is installed.
- Record source SHA-256, image dimensions, processing settings, calibration metadata, and output artifacts.

Run:
```bash
python -m lumencad.cli input.jpg --out-dir output --extrusion 5
```

Optional reference scale (only when the reference is in a compatible plane and perspective is handled):
```bash
python -m lumencad.cli input.jpg --out-dir output --reference-pixels 420 --reference-mm 84
```

### 2. Optional object segmentation path

Install the official Segment Anything 2 repository and its documented dependencies and obtain an authorized checkpoint. LUMEN CAD does not download model weights automatically.

```bash
python -m lumencad.cli input.jpg --out-dir output --segment \
  --sam2-checkpoint /path/to/sam2_checkpoint.pt \
  --sam2-config configs/sam2.1/sam2.1_hiera_l.yaml
```

The adapter exports multiple ranked mask candidates and a JSON manifest. It deliberately does not assume the largest region is the intended vehicle or object. Select the correct candidate mask for downstream depth-to-point-cloud filtering.

### 3. Optional monocular depth path

Install the optional vision dependencies:

```bash
pip install -e ".[vision]"
```

Estimate a relative depth map from one photograph:

```bash
python -m lumencad.cli input.jpg --out-dir output --estimate-depth --device auto
```

Artifacts are written to `output/depth/`: a float32 NumPy depth array, a 16-bit preview, and a JSON manifest. The default Depth Anything V2 Small model output is treated as relative model depth, not calibrated metric distance. The manifest records that distinction. GPU inference is optional; CPU inference may be slower.

### 4. Optional single-image 3D mesh path
An adapter now invokes the official Stable Fast 3D repository as an optional backend. It is intentionally not bundled into the lightweight core because the model has separate PyTorch/CUDA requirements, model-weight access conditions, and license terms.

1. Review the SF3D source and model terms: https://github.com/Stability-AI/stable-fast-3d and https://huggingface.co/stabilityai/stable-fast-3d
2. Set up its documented environment and obtain authorized model access.
3. Run:
```bash
python -m lumencad.cli input.jpg --out-dir output --single-image-3d --sf3d-repo /path/to/stable-fast-3d
```
4. Inspect `output/single_image_3d/` for the generated GLB and reconstruction manifest.

The adapter verifies that a non-empty GLB was produced and records source provenance, model backend, and inference limits. It does not silently claim that a generated mesh is a dimensionally accurate CAD solid.

## Mathematical reconstruction sequence

For camera intrinsics (K=(f_x,f_y,c_x,c_y)) and estimated depth (D(u,v)), back-project image pixels:
```
X = (u - cx) D(u,v) / fx
Y = (v - cy) D(u,v) / fy
Z = D(u,v)
```

The resulting points can be processed into surfaces and then fitted to CAD features. Depth and shape inferred from one image are prior-dependent. Absolute scale requires a metric depth source or defensible calibration. Hidden surfaces are not observed in the photograph.

The full equations, uncertainty handling, plugin architecture, and acceptance gates are in `docs/SINGLE_IMAGE_3D_MATHEMATICS.md`.

## Research software integration candidates

- Stable Fast 3D: single-image textured mesh generation.
- Depth Anything V2: monocular depth estimation; distinguish relative-depth checkpoints from metric-depth variants and check model-specific licenses.
- Segment Anything 2: foreground/object masks and operator correction.
- Open3D: point-cloud processing and surface reconstruction.
- FreeCAD / Open CASCADE: downstream parametric CAD and STEP workflows.

These are integration candidates, not all installed dependencies. Each model/runtime must be installed and license-reviewed separately. The SF3D adapter and a separate Depth Anything V2 depth-estimation adapter are implemented. Their outputs are currently separate artifacts; automated depth/mesh fusion, segmentation integration, mesh-to-parametric-CAD fitting, and STEP round-trip validation remain in development.

### Mesh quality checks

Install the optional Open3D dependency:

```bash
pip install -e ".[geometry]"
```

Validate a generated or externally supplied mesh:

```bash
python -m lumencad.cli input.jpg --out-dir output \
  --validate-mesh --mesh-file output/single_image_3d/model.glb
```

The report records vertex/triangle counts, axis-aligned bounds, watertightness, manifold checks, and self-intersection status. These are mesh-quality diagnostics, not proof of dimensional accuracy, material performance, or manufacturing readiness.

### LUMEN-SONAR pulse-echo screening

The initial acoustic module processes a recorded one-dimensional NumPy A-scan and reports a candidate amplitude-threshold arrival with a conditional pulse-echo depth estimate. It requires explicit sample rate and calibrated material sound velocity:

```bash
python -m lumencad.cli room.jpg --out-dir output \
  --analyze-sonar --sonar-waveform recorded_ascan.npy \
  --sonar-sample-rate 25000000 --sonar-velocity 4000
```

This is signal screening, not a validated flaw detector or hardware integration. See `docs/LUMEN_SONAR_SPEC.md` for assumptions and validation gates. It does not classify cracks/voids, perform phased-array beamforming, or make structural-safety determinations.

### Multi-position sonar C-scan

Build a coordinate-tagged acoustic map from a JSON manifest of measured probe positions and NumPy A-scans:

```bash
python -m lumencad.cli --out-dir output \
  --build-cscan --sonar-scan-manifest scans.json \
  --sonar-sample-rate 25000000 --sonar-velocity 4000
```

The manifest must declare `coordinate_units` as `m` or `mm` and list each waveform file with measured `x` and `y` coordinates. Outputs are a CSV of measured points and a JSON evidence report. No interpolation or flaw classification is performed. See `docs/LUMEN_SONAR_SPEC.md`.

### Registered point-cloud comparison

With Open3D installed, compare a site capture point cloud against a reference point cloud:

```bash
python -m lumencad.cli input.jpg --out-dir output \
  --compare-clouds \
  --source-cloud site_capture.ply \
  --reference-cloud approved_reference.ply \
  --coordinate-units mm \
  --icp-distance 10
```

Optionally provide a project-approved comparison tolerance and downsampling size using `--project-tolerance` and `--comparison-voxel-size`. Both clouds must already use the same declared coordinate units and a compatible coordinate convention. ICP estimates a rigid alignment and reports fitness/RMSE; the deviation report includes one-way nearest-neighbor mean, RMS, P95, and maximum distances. Registration residual and surface deviation are separate quantities.

No conformance determination is made without project-specific acceptance criteria and qualified review. One-way nearest-neighbor distances are not a symmetric Hausdorff distance. Poor overlap, incorrect coordinate units, or incorrect registration can invalidate the comparison.

### Mesh geometry measurements

Install the optional geometry dependency:

```bash
pip install -e ".[geometry]"
```

Analyze an existing mesh:

```bash
python -m lumencad.cli input.jpg --out-dir output \
  --analyze-geometry --mesh-file path/to/model.glb
```

The report includes axis-aligned bounds, PCA principal axes and oriented extents, plus RANSAC planar-region candidates. Measurements inherit the source mesh coordinate units. PCA axes and plane candidates are not semantic vehicle features, engineering datums, or parametric design features.

### 5. Optional faceted STEP export

Install FreeCAD with its command-line executable (commonly `FreeCADCmd` or `freecadcmd`). Generate a mesh with the single-image backend, then export that mesh as a faceted STEP B-rep:

```bash
python -m lumencad.cli input.jpg --out-dir output \
  --single-image-3d --sf3d-repo /path/to/stable-fast-3d \
  --export-step --freecad-cmd /path/to/FreeCADCmd
```

Or export an existing mesh:

```bash
python -m lumencad.cli input.jpg --out-dir output \
  --export-step --step-mesh path/to/model.glb \
  --freecad-cmd /path/to/FreeCADCmd --step-tolerance 0.1
```

This path converts mesh triangles into planar B-rep faces and writes `output/mesh.step`. It is **not** parametric feature recognition: it does not infer editable sketches, hole features, fillets, design intent, or hidden geometry. The tolerance is expressed in the source mesh's model units, which must be independently established. Dense or noisy meshes can create very large STEP files. The backend writes a report with the face count and FreeCAD shape-validity result. STEP round-trip and target-CAD compatibility still require separate validation.

## Evidence and engineering limits

- A single photograph does not uniquely determine hidden geometry or absolute scale.
- The generated 3D mesh is a model-inferred visual reconstruction, not a measured engineering drawing.
- The current 2D extrusion is a user-selected profile extrusion, not inferred object depth.
- No vehicle geometry is declared manufacturing-ready from a single image.
- Preserve original source images, intermediate masks/depth maps, generated meshes, and manifests as separate artifacts.
- Distinguish synthetic CI fixtures, model outputs, owner-selected requirements, and physical measurements.

## Tests

```bash
pip install -r requirements.txt
pip install -e .
pytest -q
```

The GitHub Actions workflow checks the 2D image-to-STL route and unit tests, including a mocked contract test for the optional SF3D adapter. It does not download model weights or claim a live GPU reconstruction test.

## Project layout

- `src/lumencad/`: image processing, export, and optional 3D backend adapter
- `tests/`: automated tests
- `docs/ROADMAP.md`: staged development
- `docs/SINGLE_IMAGE_3D_MATHEMATICS.md`: reconstruction math, plugin architecture, and validation requirements


### Acoustic C-scan point-cloud export

After creating a multi-position C-scan, export its measured candidate points to PLY and CSV with `--export-sonar-point-cloud`. Use it with `--build-cscan` to generate and export in one run, or pass an existing report with `--sonar-cscan-report`. The output is a candidate-point cloud only; it does not interpolate, create a surface, or register to camera/LiDAR coordinates. See [LUMEN Sonar Specification](docs/LUMEN_SONAR_SPEC.md).

### Survey-control registration of acoustic points

Register 3D source points to matching reference points with a rigid Kabsch/SVD solution (no scale change):

```bash
python -m lumencad.cli --out-dir output \\
  --register-correspondences --correspondence-file control_pairs.json
```

Input JSON declares `coordinate_units` and equal-length `source_points` / `reference_points` arrays of XYZ triples. At least three non-collinear matches are required. Outputs include the 4x4 source-to-reference transform, per-pair residuals, RMS residual, and source hash. The operator must establish point correspondence and survey control; residuals alone do not establish global accuracy.


### Rigid registration of a full measured point cloud

Supply at least three non-collinear matching XYZ control-point pairs in a JSON file. To transform an entire measured CSV point cloud with the solved rigid transform, add `source_cloud_csv` to that JSON (a relative path is resolved beside the JSON file):

```json
{
  "coordinate_units": "mm",
  "source_points": [[0,0,0], [100,0,0], [0,100,0], [0,0,100]],
  "reference_points": [[10,20,30], [110,20,30], [10,120,30], [10,20,130]],
  "source_cloud_csv": "measured_scan.csv"
}
```

The CSV must have numeric `x,y,z` columns. Run:

```bash
python -m lumencad.cli --out-dir output \\
  --register-correspondences --correspondence-file control_pairs.json
```

Outputs include `registration/registered_source_cloud.csv` and `.ply`, transformed with the same 4x4 rigid source-to-reference matrix. Alternatively pass `--registration-cloud-csv path/to/scan.csv` to override the JSON path. All coordinates must already share the declared units and compatible axis conventions. No scale, non-rigid deformation, or hidden geometry is inferred.


### Multi-sensor point-cloud fusion

Fuse two or more CSV point clouds only after each input has been independently registered into the same named coordinate frame. The manifest paths are relative to the manifest file:

```json
{
  "coordinate_units": "m",
  "coordinate_frame_id": "building-grid-v1",
  "clouds": [
    {"name": "camera", "file": "camera_registered.csv"},
    {"name": "lidar", "file": "lidar_registered.csv"},
    {"name": "sonar", "file": "sonar_registered.csv"}
  ]
}
```

Each CSV must contain finite numeric `x,y,z` columns. Run:

```bash
python -m lumencad.cli --out-dir output \\
  --fuse-registered-clouds --fusion-manifest fusion.json
```

Outputs are `cloud_fusion/fused_registered_cloud.csv`, `fused_registered_cloud.ply`, and `fusion_report.json`. The CSV preserves a source label per point. This is a measured-point concatenation operation, not automatic sensor calibration, ICP registration, surface reconstruction, or validation that the declared frames really match. Confirm each sensor's extrinsics, units, axes, timestamps, and control-point residuals before fusion.


#### Sensor fusion manifest contract

Each cloud entry must declare its own `coordinate_units` and `coordinate_frame_id`, and both must exactly match the manifest-level values. This guards against accidentally concatenating a camera-local cloud with a LiDAR-local cloud or mixing metres and millimetres. It does not calculate alignment: first register each sensor cloud using surveyed correspondences, then assign the shared frame ID only after reviewing the registration evidence.


### Evidence-based manufacturing qualification gate

Prepare a JSON dossier that references the exact part revision and includes SHA-256 hashes for the geometry model, calibration evidence, dimensional inspection report, material certificate, manufacturing-process qualification evidence, and structural-validation report. The dossier must also state the dimensional acceptance criteria, calibration method and uncertainty, structural load cases, and independent engineering review details.

Run the screening step without an input image:

```bash
python -m lumencad.cli --out-dir output \
  --qualify-manifest path/to/qualification_dossier.json
```

The report is written to `output/manufacturing_qualification/manufacturing_qualification_report.json`. Missing evidence, missing hashes, hash mismatches, unapproved inspection/analysis, or incomplete review details block progression. A complete dossier is labeled only `ready_for_independent_release_authority_review`; the software always sets `manufacturing_release_authorized` to false. This automated screen is not a certification, regulatory approval, engineering sign-off, or manufacturing release. The responsible qualified authority must independently verify the design, evidence, applicable codes, and production controls.


### Multi-view photogrammetry reconstruction

Install COLMAP separately and place `colmap` on PATH. Capture at least three sharp, overlapping photographs of a static object from different viewpoints; more views and good parallax generally improve coverage.

```bash
python -m lumencad.cli --out-dir output --multiview-dir ./capture/photos --colmap-camera-model OPENCV --colmap-executable colmap
```

The pipeline runs feature extraction, exhaustive matching, sparse mapping, image undistortion, patch-match stereo, and dense stereo fusion. It writes a sparse model, `multiview/dense/fused.ply`, execution logs, and a reconstruction manifest.

Default scale is arbitrary. A scale-reference description can be recorded with `--scale-reference`, but this does not automatically calibrate or certify scale. Independently constrain scale and validate dimensions against traceable measurements before using the result as engineering geometry. This pipeline does not by itself create editable parametric CAD or qualify a part for manufacture.


### Launch the LUMEN CAD application

Install the optional browser interface and start it locally:

```bash
python -m pip install -e ".[app]"
streamlit run src/lumencad/app.py
```

The browser workspace accepts a single photograph and produces a reviewed 2D outline profile, SVG, OpenSCAD extrusion script, and provenance manifest. It is an operational first-stage interface; single-image hidden-surface reconstruction, multi-view COLMAP, parametric feature recognition, and manufacturing qualification remain separate workflows and are not represented as completed by this interface.


The image-to-profile app displays `profile_preview.png`, an overlay of detected contours on the original image, so users can visually review false and missed edges before downloading. The preview is included in the complete ZIP package.

### Local project workspace

The Streamlit app includes a local SQLite project registry for creating, listing, and updating project metadata (name, description, workflow status, and revision). Set `LUMENCAD_WORKSPACE_DB` to choose the database file location; by default it uses `lumencad-workspace.sqlite3` in the process working directory.

This registry is a development-stage organizational feature only. It does not provide user accounts, customer/tenant separation, remote durable storage, encrypted file storage, or backup/restore. Do not use it to store confidential customer designs or deploy it as a multi-customer SaaS workspace. Those controls are required before hosted customer onboarding.

### Hosted backend configuration

- `LUMENCAD_COLMAP_EXECUTABLE`: trusted host path/name for the COLMAP executable (defaults to `colmap`).
- `LUMENCAD_SF3D_REPO`: trusted host path to the separately installed Stable Fast 3D repository. Leave unset to disable the single-image backend.
- `LUMENCAD_SF3D_PYTHON`: optional trusted Python interpreter for the Stable Fast 3D environment.
- `LUMEN_AUDIT_HMAC_KEY`: externally managed secret of at least 32 bytes for HMAC-linked audit events; never commit this value.

Do not expose arbitrary executable paths or backend repository paths as browser inputs. The Streamlit interface treats backend paths as deployment configuration, not customer-supplied data.

### Deploy the browser app

The repository includes `requirements.txt` and `.streamlit/config.toml` for a reproducible Streamlit deployment. In Streamlit Community Cloud, create an app from this repository, select branch `main`, and set the entrypoint to `src/lumencad/app.py`. The deployment installs dependencies from `requirements.txt`. For local use, run `python -m pip install -r requirements.txt` and then `streamlit run src/lumencad/app.py`.



### Full multi-view runtime (recommended)

The browser app now exposes the COLMAP multi-view pipeline. For a complete runtime with COLMAP and OpenSCAD installed, build and run the included container:

```bash
docker build -t lumencad .
docker run --rm -p 8501:8501 lumencad
```

Open `http://localhost:8501`. Upload at least three overlapping views of the same stationary object. The app runs feature extraction, matching, sparse reconstruction, image undistortion, dense stereo fusion, and optional Poisson meshing. Outputs are packaged as a ZIP. COLMAP requires textured, overlapping views and sufficient parallax; glossy, transparent, textureless, moving, and occluded regions can remain incomplete. Metric scale is not inferred from an uncalibrated image set.

The Docker image is the reproducible full-runtime path. A generic Streamlit-only host will not necessarily have COLMAP installed; the app reports that dependency when reconstruction is requested.

The app also exposes an optional single-image visual mesh route through a separately installed Stable Fast 3D backend. This is a learned visual inference result, not measured hidden geometry or a metric CAD solid. Configure the backend only through trusted hosting-environment variables: `LUMENCAD_SF3D_REPO` points to the operator-installed backend directory, and optional `LUMENCAD_SF3D_PYTHON` selects its Python interpreter. These values are deliberately not user-editable in the browser because the backend launches a local subprocess. Model installation, model weights, and license review remain operator-managed.


## Inventory and asset security baseline

The `lumencad.security` module provides upload filename normalization, image signature/size checks, SHA-256 file fingerprints, and an HMAC-linked JSONL audit chain. Supply `LUMEN_AUDIT_HMAC_KEY` from a deployment secret manager (minimum 32 bytes); never commit it or store it beside the log. The audit chain detects edits but is not immutable storage: production must export events to separately administered append-only/WORM storage.

This is a security foundation, not a claim of a completed enterprise inventory vault. Before storing valuable inventory or confidential IP, deploy behind HTTPS and an identity provider with MFA, enforce least-privilege roles server-side, encrypt database/object storage and backups with managed keys, isolate production secrets, enable dependency/image scanning, rate limits, alerting, tested restores, and private repository access with branch protection and required reviews. Do not put passwords, API keys, recovery codes, or confidential asset records in Git.
