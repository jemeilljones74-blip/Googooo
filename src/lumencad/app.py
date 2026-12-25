from __future__ import annotations

import io
import json
import os
import tempfile
import zipfile
from pathlib import Path

import cv2
import numpy as np
import streamlit as st

from lumencad.pipeline import PipelineConfig, run_pipeline
from lumencad.multiview import run_multiview_reconstruction
from lumencad.single_image import run_single_image_3d
from lumencad.security import validate_image_upload
from lumencad.auth import require_authenticated_user
from lumencad.storage import ProjectStore
from lumencad.backup import inspect_backup
from lumencad.project_dna import build_manifest, sign_manifest
from lumencad.recovery import run_recovery_audit


def _save_generated_project(store: ProjectStore, principal, title: str, artifacts: list[tuple[str, bytes, str]]) -> str:
    project_id = store.create_project(principal.issuer, principal.subject, title)
    for name, payload, content_type in artifacts:
        store.add_artifact(principal.issuer, principal.subject, project_id, name, payload, content_type)
    return project_id


def _render_saved_projects(store: ProjectStore, principal) -> None:
    projects = store.list_projects(principal.issuer, principal.subject)
    if not projects:
        st.sidebar.caption("No saved projects yet.")
    for project in projects[:30]:
        project_id = str(project["id"])
        with st.sidebar.expander(f"{project['title']} · {project_id[:8]}", expanded=False):
            st.caption(f"Created: {project.get('created_at', 'timestamp unavailable')}")
            st.caption("Project ID")
            st.code(project_id, language=None)
            try:
                revisions = store.list_revisions(
                    principal.issuer, principal.subject, project_id
                )
                if revisions:
                    st.caption(f"Project DNA · {len(revisions)} immutable revisions")
                    st.caption(f"Latest revision · {revisions[-1]['id']}")
                artifacts = store.list_artifacts(principal.issuer, principal.subject, project_id)
                if not artifacts:
                    st.caption("No saved outputs.")
                else:
                    backup = io.BytesIO()
                    backup_manifest = {
                        "format": "LUMEN-CAD-project-backup-v1",
                        "project": {
                            "id": project_id,
                            "title": project["title"],
                            "created_at": project.get("created_at"),
                        },
                        "artifacts": [],
                    }
                    with zipfile.ZipFile(backup, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                        for artifact in artifacts:
                            metadata, payload = store.read_artifact(
                                principal.issuer, principal.subject, artifact["id"]
                            )
                            archive.writestr(metadata["display_name"], payload)
                            backup_manifest["artifacts"].append({
                                "id": metadata["id"],
                                "name": metadata["display_name"],
                                "content_type": metadata["content_type"],
                                "size_bytes": metadata["size_bytes"],
                                "sha256": metadata["sha256"],
                                "integrity": "verified",
                            })
                            st.download_button(
                                f"Download {metadata['display_name']}",
                                payload,
                                file_name=metadata["display_name"],
                                mime=metadata["content_type"],
                                key=f"saved-{metadata['id']}",
                            )
                            st.success(
                                f"Integrity verified · {metadata['size_bytes']:,} bytes"
                            )
                            st.caption("SHA-256")
                            st.code(metadata["sha256"], language=None)
                        dna_private_key = os.environ.get("LUMENCAD_DNA_PRIVATE_KEY_B64")
                        if dna_private_key:
                            dna_artifacts = [
                                {key: item[key] for key in ("id", "name", "content_type", "size_bytes", "sha256")}
                                for item in backup_manifest["artifacts"]
                            ]
                            revision = store.read_latest_revision(
                                principal.issuer, principal.subject, project_id
                            )
                            dna_manifest = (
                                revision["manifest"] if revision else
                                build_manifest(project_id, project["title"], dna_artifacts)
                            )
                            backup_manifest["project_dna"] = sign_manifest(
                                dna_manifest, dna_private_key
                            )
                        archive.writestr(
                            "LUMEN-CAD-backup-manifest.json",
                            __import__("json").dumps(backup_manifest, indent=2),
                        )
                    st.download_button(
                        "Download complete project backup (.zip)",
                        backup.getvalue(),
                        file_name=f"lumencad-{project_id}.zip",
                        mime="application/zip",
                        key=f"backup-{project_id}",
                        type="primary",
                    )
            except (PermissionError, OSError, IOError) as exc:
                st.error(f"Saved project could not be opened or verified: {exc}")



def _render_backup_restore(store: ProjectStore, principal) -> None:
    st.sidebar.divider()
    st.sidebar.header("Restore a project backup")
    st.sidebar.caption(
        "Import a verified LUMEN CAD ZIP as a new project. Existing projects are never overwritten."
    )
    uploaded = st.sidebar.file_uploader(
        "Choose a LUMEN CAD backup (.zip)",
        type=["zip"],
        key="lumencad_backup_restore_upload",
    )
    if uploaded is None:
        return
    try:
        inspected = inspect_backup(
            uploaded.getvalue(),
            trusted_public_key_b64=os.environ.get("LUMENCAD_DNA_PUBLIC_KEY_B64"),
        )
    except (ValueError, OSError, zipfile.BadZipFile) as exc:
        st.sidebar.error(f"Backup validation failed: {exc}")
        return

    st.sidebar.success(
        f"Verified {inspected['artifact_count']} artifacts · "
        f"{sum(len(item[1]) for item in inspected['artifacts']):,} bytes"
    )
    if inspected.get("dna_verified"):
        st.sidebar.success("Project DNA signature verified (Ed25519).")
    else:
        st.sidebar.warning("Legacy backup: artifact hashes verified, but no trusted Project DNA signature was present.")
    st.sidebar.caption(f"Original project title: {inspected['title']}")
    with st.sidebar.expander("Verified files", expanded=False):
        for name, data, content_type in inspected["artifacts"]:
            st.write(f"{name} · {len(data):,} bytes · {content_type}")

    if st.sidebar.button("Restore as a new project", type="primary", key="lumencad_restore_confirm"):
        new_title = f"Restored - {inspected['title']}"[:160]
        new_project_id = None
        try:
            new_project_id = store.create_project(
                principal.issuer, principal.subject, new_title
            )
            for name, data, content_type in inspected["artifacts"]:
                store.add_artifact(
                    principal.issuer, principal.subject, new_project_id,
                    name, data, content_type,
                )
            st.sidebar.success(
                f"Restore complete. New project ID: {new_project_id}"
            )
        except Exception as exc:
            if new_project_id:
                st.sidebar.error(
                    f"Restore stopped after creating new project {new_project_id}. "
                    f"Some artifacts may have been imported; originals were not changed. Error: {exc}"
                )
            else:
                st.sidebar.error(f"Restore could not start: {exc}")



def _render_recovery_lab(store: ProjectStore, principal) -> None:
    st.sidebar.divider()
    st.sidebar.header("Recovery Lab")
    st.sidebar.caption(
        "Read-only audit of saved projects, revision lineage, and artifact bytes. "
        "No repair or deletion is performed."
    )
    if st.sidebar.button("Run read-only recovery audit", key="lumencad_recovery_audit"):
        try:
            report = run_recovery_audit(store, principal.issuer, principal.subject)
            st.session_state["lumencad_recovery_report"] = report
        except Exception as exc:
            st.sidebar.error(f"Recovery audit could not complete: {exc}")
    report = st.session_state.get("lumencad_recovery_report")
    if report:
        if report["status"] == "HEALTHY":
            st.sidebar.success("Recovery audit: no integrity issues found.")
        else:
            st.sidebar.warning(
                f"Recovery audit: {len(report['issues'])} issue(s) require review."
            )
        st.sidebar.json({
            key: report[key] for key in (
                "status", "mode", "projects_checked", "revisions_checked",
                "artifacts_checked", "bytes_verified", "issues", "projects"
            )
        })
        st.sidebar.download_button(
            "Download recovery audit report",
            json.dumps(report, indent=2),
            file_name="lumencad-recovery-audit.json",
            mime="application/json",
            key="lumencad_recovery_report_download",
        )


def _calibration_sample_png() -> bytes:
    """Create a deterministic synthetic stepped profile with a known reference bar."""
    image = np.full((700, 1000, 3), 255, dtype=np.uint8)
    profile = np.array(
        [[180, 150], [650, 150], [650, 300], [520, 300],
         [520, 500], [180, 500]], dtype=np.int32
    )
    cv2.polylines(image, [profile], isClosed=True, color=(0, 0, 0), thickness=8, lineType=cv2.LINE_AA)
    cv2.line(image, (180, 590), (380, 590), (0, 0, 0), 8, cv2.LINE_AA)
    cv2.line(image, (180, 575), (180, 605), (0, 0, 0), 4, cv2.LINE_AA)
    cv2.line(image, (380, 575), (380, 605), (0, 0, 0), 4, cv2.LINE_AA)
    ok, encoded = cv2.imencode(".png", image)
    if not ok:
        raise RuntimeError("Could not create the built-in calibration sample.")
    return encoded.tobytes()


def main() -> None:
    st.set_page_config(page_title="LUMEN CAD", page_icon="📐", layout="wide")
    principal = require_authenticated_user()
    store = ProjectStore.from_environment()
    if hasattr(store, "initialize_schema"):
        store.initialize_schema()
    _render_saved_projects(store, principal)
    _render_backup_restore(store, principal)
    _render_recovery_lab(store, principal)
    if isinstance(store, ProjectStore):
        st.sidebar.warning(
            "Using local filesystem storage. Set LUMENCAD_DATA_DIR to a private, "
            "persistent mounted volume before hosted production use."
        )
    else:
        st.sidebar.caption(
            "Cloud persistence backend selected (PostgreSQL + private object storage)."
        )
    st.title("LUMEN CAD")
    st.caption("Image-to-profile CAD workspace • review all inferred geometry before use")
    st.caption(f"Signed in as {principal.email or 'authenticated user'}")

    st.header("Multi-view 3D reconstruction")
    st.write("Upload overlapping photographs of the same stationary object from different viewpoints. The multi-view engine estimates camera poses and dense geometry; it cannot recover surfaces that are never visible.")
    multi_uploads = st.file_uploader(
        "Upload 3 or more overlapping photographs",
        type=["png", "jpg", "jpeg", "bmp", "tif", "tiff"],
        accept_multiple_files=True,
        key="multi_view_uploads",
    )
    multi_col1, multi_col2 = st.columns(2)
    with multi_col1:
        quality = st.selectbox("Reconstruction quality", ["low", "medium", "high"], index=1)
        camera_model = st.selectbox("Camera model", ["OPENCV", "SIMPLE_RADIAL", "PINHOLE"], index=0)
    with multi_col2:
        colmap_executable = st.text_input("COLMAP executable", value="colmap")
        scale_reference = st.text_input("Measured scale reference (optional description)", placeholder="e.g. 100 mm calibration bar visible in every view")
    run_mesh = st.checkbox("Attempt dense Poisson surface meshing", value=True)
    if st.button("Run multi-view 3D reconstruction", type="primary", disabled=not multi_uploads):
        if len(multi_uploads) < 3:
            st.error("At least three overlapping photographs are required.")
        else:
            with st.spinner("Running camera calibration, feature matching, sparse reconstruction and dense stereo. This can take several minutes and may require a GPU."):
                try:
                    with tempfile.TemporaryDirectory(prefix="lumen-multiview-") as tmp:
                        root = Path(tmp)
                        image_dir = root / "images"
                        image_dir.mkdir()
                        allowed = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
                        for index, item in enumerate(multi_uploads):
                            suffix = Path(item.name).suffix.lower()
                            if suffix not in allowed:
                                raise ValueError(f"Unsupported image type: {suffix}")
                            payload = item.getvalue()
                            validate_image_upload(item.name, payload)
                            (image_dir / f"view_{index:04d}{suffix}").write_bytes(payload)
                        output = root / "reconstruction"
                        result = run_multiview_reconstruction(
                            image_dir,
                            output,
                            colmap_executable=colmap_executable,
                            camera_model=camera_model,
                            quality=quality,
                            scale_reference=scale_reference.strip() or None,
                            create_mesh=run_mesh,
                        )
                        st.success(f"Reconstruction completed using {result['image_count']} photographs.")
                        st.json({key: value for key, value in result.items() if key not in {"commands", "limitations"}})
                        st.warning("The reconstruction uses arbitrary scale unless a physical reference is applied and independently verified. A point cloud or mesh is not automatically an editable parametric CAD model or manufacturing approval.")
                        package = io.BytesIO()
                        with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                            for path in output.rglob("*"):
                                if path.is_file() and path.name != "database.db":
                                    archive.write(path, arcname=str(path.relative_to(output)))
                        package_bytes = package.getvalue()
                        project_id = _save_generated_project(
                            store, principal, "Multi-view reconstruction",
                            [("lumen-multiview-reconstruction.zip", package_bytes, "application/zip")],
                        )
                        st.success(f"Saved project {project_id} to your private workspace.")
                        st.download_button(
                            "Download multi-view reconstruction package",
                            package_bytes,
                            "lumen-multiview-reconstruction.zip",
                            "application/zip",
                            type="primary",
                        )
                except Exception as exc:
                    st.error(f"Multi-view reconstruction failed: {exc}")
                    st.info("Confirm COLMAP is installed on the machine hosting this app and available on PATH. The standard hosted Streamlit service does not automatically include COLMAP.")
    st.divider()

    with st.sidebar:
        st.header("Reconstruction settings")
        low = st.slider("Canny low threshold", 0, 255, 60)
        high = st.slider("Canny high threshold", 0, 255, 160)
        min_area = st.number_input("Minimum contour area (pixels²)", min_value=0.0, value=100.0)
        simplify = st.number_input("Contour simplification (pixels)", min_value=0.0, value=1.5)
        extrusion = st.number_input("Extrusion depth (mm)", min_value=0.1, value=5.0)
        calibrated = st.checkbox("I have a measured reference length")
        ref_px = ref_mm = None
        if calibrated:
            ref_px = st.number_input("Reference length in pixels", min_value=0.1, value=100.0)
            ref_mm = st.number_input("Reference length in millimetres", min_value=0.1, value=10.0)

    st.subheader("Built-in pipeline calibration")
    st.write("Load a synthetic stepped outline with a 200-pixel reference bar. It is a software test fixture, not a physical part or measured object.")
    sample_col, upload_col = st.columns(2)
    with sample_col:
        if st.button("Load built-in calibration drawing"):
            st.session_state["lumencad_calibration_sample"] = _calibration_sample_png()
    with upload_col:
        if st.button("Clear built-in drawing"):
            st.session_state.pop("lumencad_calibration_sample", None)
    upload = st.file_uploader("Upload a source photograph or drawing", type=["png", "jpg", "jpeg", "bmp", "tif", "tiff"])
    sample_payload = st.session_state.get("lumencad_calibration_sample")
    if upload is not None:
        payload = upload.getvalue()
        source_name = upload.name
    elif sample_payload is not None:
        payload = sample_payload
        source_name = "lumencad-calibration-sample.png"
    else:
        st.info("Load the built-in calibration drawing or upload one image to extract visible 2D outlines and generate SVG and OpenSCAD files.")
        st.warning("A single image cannot reveal hidden geometry or establish metric scale without a known reference.")
        return

    st.image(payload, caption="Built-in synthetic calibration drawing" if upload is None else "Original source image", use_container_width=True)

    with st.expander("Optional single-image AI 3D preview"):
        st.write("This uses a separately installed Stable Fast 3D backend to infer a plausible visual mesh from one image. Hidden surfaces and absolute dimensions are model-inferred, not measured.")
        sf3d_repo = st.text_input("Stable Fast 3D repository folder", placeholder="/path/to/stable-fast-3d")
        if st.button("Generate single-image 3D preview", disabled=not sf3d_repo.strip()):
            try:
                with tempfile.TemporaryDirectory(prefix="lumen-single-view-") as tmp:
                    root = Path(tmp)
                    suffix = Path(source_name).suffix.lower()
                    source = root / ("source" + suffix)
                    validate_image_upload(source_name, payload)
                    source.write_bytes(payload)
                    result = run_single_image_3d(source, root / "output", sf3d_repo)
                    mesh_path = root / "output" / result["backend_output"]
                    st.success("Single-image visual mesh generated.")
                    st.json({key: value for key, value in result.items() if key not in {"command", "stdout_tail"}})
                    mesh_bytes = mesh_path.read_bytes()
                    project_id = _save_generated_project(
                        store, principal, "Single-image 3D preview",
                        [("lumen-single-image-inferred.glb", mesh_bytes, "model/gltf-binary")],
                    )
                    st.success(f"Saved project {project_id} to your private workspace.")
                    st.download_button("Download inferred GLB mesh", mesh_bytes, "lumen-single-image-inferred.glb", "model/gltf-binary")
            except Exception as exc:
                st.error(f"Single-image 3D inference failed: {exc}")
                st.info("Install the Stable Fast 3D backend, its model weights, and a compatible PyTorch environment on the machine running LUMEN CAD.")
    if st.button("Reconstruct profile", type="primary"):
        if low >= high:
            st.error("Canny high threshold must be greater than the low threshold.")
            return
        with tempfile.TemporaryDirectory(prefix="lumencad-") as tmp:
            root = Path(tmp)
            suffix = Path(source_name).suffix.lower()
            source = root / ("source" + suffix)
            try:
                validate_image_upload(source_name, payload)
            except ValueError as exc:
                st.error(f"Upload rejected by security validation: {exc}")
                return
            source.write_bytes(payload)
            output = root / "output"
            try:
                manifest = run_pipeline(
                    source,
                    output,
                    PipelineConfig(
                        canny_low=low,
                        canny_high=high,
                        min_contour_area_px=float(min_area),
                        simplify_epsilon_px=float(simplify),
                        extrusion_mm=float(extrusion),
                        reference_pixels=float(ref_px) if ref_px is not None else None,
                        reference_mm=float(ref_mm) if ref_mm is not None else None,
                    ),
                )
            except Exception as exc:
                st.error(f"Reconstruction failed: {exc}")
                return

            feedback = manifest["calculation_feedback"]
            st.success(f"Calculation completed: {feedback['message']}")
            st.metric("Candidate contours extracted", manifest["contour_count"])
            with st.expander("Calculation details", expanded=True):
                st.write("**Scale formula:**", feedback["scale_formula"])
                if feedback["calculated_mm_per_pixel"] is not None:
                    st.write(f"**Inputs:** {feedback['reference_length_mm']} mm ÷ {feedback['reference_length_pixels']} px")
                    st.write(f"**Calculated scale:** {feedback['calculated_mm_per_pixel']:.8f} mm/px")
                    st.info("Positive result: a numeric scale factor was calculated from your reference. Independent verification of that reference is still pending.")
                else:
                    st.info("Positive result: visible outline extraction succeeded. Metric scale is not yet calculated because no measured reference was supplied.")
                st.write(f"**Extrusion depth:** {feedback['extrusion_depth_mm_user_input']} mm (user-selected input, not a measured result)")
                st.write("**Scale status:**", manifest["calibration"]["status"])
            st.image(str(output / "profile_preview.png"), caption="Detected contours overlaid on the source image — inspect for missed or false edges.", use_container_width=True)
            st.caption("Generated vector profile is available as an SVG download; inspect it before using the extrusion script.")
            st.download_button("Download SVG profile", (output / "profile.svg").read_bytes(), "profile.svg", "image/svg+xml")
            st.download_button("Download OpenSCAD model", (output / "profile.scad").read_bytes(), "profile.scad", "text/plain")
            st.download_button("Download provenance manifest", (output / "manifest.json").read_bytes(), "manifest.json", "application/json")
            package = io.BytesIO()
            with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for filename in ("profile.svg", "profile.scad", "profile_preview.png", "manifest.json"):
                    archive.write(output / filename, arcname=filename)
            package_bytes = package.getvalue()
            project_id = _save_generated_project(
                store, principal, "Image-to-profile CAD project",
                [
                    ("profile.svg", (output / "profile.svg").read_bytes(), "image/svg+xml"),
                    ("profile.scad", (output / "profile.scad").read_bytes(), "text/plain"),
                    ("profile_preview.png", (output / "profile_preview.png").read_bytes(), "image/png"),
                    ("manifest.json", (output / "manifest.json").read_bytes(), "application/json"),
                    ("lumencad-project.zip", package_bytes, "application/zip"),
                ],
            )
            st.success(f"Saved project {project_id} to your private workspace.")
            st.download_button(
                "Download complete CAD package",
                package_bytes,
                "lumencad-project.zip",
                "application/zip",
                type="primary",
            )
            st.warning("This is a 2D outline extruded to a user-selected depth. It is not automatic recovery of hidden 3D geometry, editable feature recognition, dimensional inspection, or manufacturing qualification.")


if __name__ == "__main__":
    main()
