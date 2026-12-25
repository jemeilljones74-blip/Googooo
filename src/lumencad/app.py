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
from lumencad.contour_review import build_contour_review, export_selected_contours
from lumencad.geometry_validation import (
    calibrate_multiple_references, classify_contour_hierarchy,
    extract_hierarchy_contours, validate_closed_profile,
)
from lumencad.profile_repair import join_open_contours, validate_repaired_profile
from lumencad.calibration_uncertainty import propagate_scale_uncertainty, propagate_dimension_uncertainty, evaluate_tolerance
from lumencad.stl_export import export_stl_from_scad
from lumencad.multiview import run_multiview_reconstruction
from lumencad.single_image import run_single_image_3d
from lumencad.security import validate_image_upload, append_audit_event
from lumencad.auth import require_authenticated_user
from lumencad.storage import ProjectStore, owner_key
from lumencad.backup import inspect_backup
from lumencad.project_dna import build_manifest, sign_manifest
from lumencad.recovery import run_recovery_audit


def _save_generated_project(store: ProjectStore, principal, title: str, artifacts: list[tuple[str, bytes, str]]) -> str:
    project_id = store.create_project(principal.issuer, principal.subject, title)
    for name, payload, content_type in artifacts:
        store.add_artifact(principal.issuer, principal.subject, project_id, name, payload, content_type)
    return project_id



def _record_download_event(event: dict) -> None:
    """Record a download click without storing artifact bytes or secrets."""
    key = os.environ.get("LUMEN_AUDIT_HMAC_KEY")
    if not key or len(key.encode("utf-8")) < 32:
        st.session_state["lumencad_audit_warning"] = (
            "Download audit logging is not configured. Set a 32+ byte "
            "LUMEN_AUDIT_HMAC_KEY in the deployment secret manager."
        )
        return
    audit_path = Path(os.environ.get("LUMENCAD_AUDIT_LOG", ".lumencad-data/audit.jsonl"))
    append_audit_event(audit_path, event, key)



def _audited_download_button(label, data, *args, **kwargs):
    """Wrap every UI download with integrity metadata and an audit callback."""
    import hashlib

    if "on_click" not in kwargs:
        payload = data.encode("utf-8") if isinstance(data, str) else bytes(data)
        issuer = st.session_state.get("lumencad_audit_issuer", "")
        subject = st.session_state.get("lumencad_audit_subject", "")
        if issuer and subject:
            file_name = kwargs.get("file_name")
            if file_name is None and args:
                file_name = args[0]
            artifact_name = str(file_name or kwargs.get("key") or label)[:160]
            kwargs["on_click"] = _record_download_event
            kwargs["args"] = ({
                "action": "generated_artifact.download",
                "actor_owner_key": owner_key(issuer, subject),
                "project_id": st.session_state.get("lumencad_audit_project_id", "generated-output"),
                "artifact_id": artifact_name,
                "sha256": hashlib.sha256(payload).hexdigest(),
                "size_bytes": len(payload),
                "outcome": "authorized",
            },)
    return st.download_button(label, data, *args, **kwargs)


def _render_saved_projects(store: ProjectStore, principal) -> None:
    if st.session_state.get("lumencad_audit_warning"):
        st.sidebar.warning(st.session_state["lumencad_audit_warning"])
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
                            _audited_download_button(
                                f"Download {metadata['display_name']}",
                                payload,
                                file_name=metadata["display_name"],
                                mime=metadata["content_type"],
                                key=f"saved-{metadata['id']}",
                                on_click=_record_download_event,
                                args=({
                                    "action": "artifact.download",
                                    "actor_owner_key": owner_key(principal.issuer, principal.subject),
                                    "project_id": project_id,
                                    "artifact_id": metadata["id"],
                                    "sha256": metadata["sha256"],
                                    "size_bytes": metadata["size_bytes"],
                                    "outcome": "authorized",
                                },),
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
                    backup_bytes = backup.getvalue()
                    import hashlib
                    _audited_download_button(
                        "Download complete project backup (.zip)",
                        backup_bytes,
                        file_name=f"lumencad-{project_id}.zip",
                        mime="application/zip",
                        key=f"backup-{project_id}",
                        type="primary",
                        on_click=_record_download_event,
                        args=({
                            "action": "project.backup.download",
                            "actor_owner_key": __import__("lumencad.storage", fromlist=["owner_key"]).owner_key(principal.issuer, principal.subject),
                            "project_id": project_id,
                            "artifact_id": "project-backup",
                            "sha256": hashlib.sha256(backup_bytes).hexdigest(),
                            "size_bytes": len(backup_bytes),
                            "outcome": "authorized",
                        },),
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
            on_click=_record_download_event,
            args=({
                "action": "recovery_report.download",
                "actor_owner_key": owner_key(principal.issuer, principal.subject),
                "project_id": "recovery-audit",
                "artifact_id": "lumencad-recovery-audit.json",
                "sha256": __import__("hashlib").sha256(json.dumps(report, indent=2).encode("utf-8")).hexdigest(),
                "size_bytes": len(json.dumps(report, indent=2).encode("utf-8")),
                "outcome": "authorized",
            },),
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


def _render_revenue_offers() -> None:
    """Show the independent product offer ladder without implying checkout is live."""
    st.sidebar.divider()
    st.sidebar.header("LUMEN CAD plans")
    st.sidebar.caption("Independent LUMEN CAD product offers")
    with st.sidebar.expander("Explorer · Free"):
        st.write("Evaluate the image-to-profile workflow and inspect candidate geometry.")
    with st.sidebar.expander("Project Engineering Package · Paid"):
        st.write("Reviewed project exports, provenance manifest, and downloadable engineering package.")
        st.caption("Paid checkout is not yet enabled.")
    with st.sidebar.expander("Studio · Subscription"):
        st.write("Professional capacity and advanced workflows as released.")
        st.caption("Subscription billing is not yet enabled.")
    with st.sidebar.expander("Enterprise · Commercial"):
        st.write("Team and commercial licensing, subject to feature availability and agreement.")
        st.caption("Enterprise contracting is not yet enabled.")
    st.info("LUMEN CAD paid plans are being prepared. No payment is collected in this release.")
    st.caption("Image-derived geometry is not certified engineering data or manufacturing approval.")


def _render_project_requests(store, principal) -> None:
    """Create and track non-financial project requests in the authenticated owner's workspace."""
    import os
    from lumencad.commercial import OFFER_CATALOG, ProjectRequest, ProjectRequestStore

    db_path = os.environ.get(
        "LUMENCAD_REQUESTS_DB",
        str(Path(os.environ.get("LUMENCAD_DATA_DIR", ".lumencad-data")) / "project-requests.sqlite3"),
    )
    request_store = ProjectRequestStore(db_path)
    owner = owner_key(principal.issuer, principal.subject)
    with st.sidebar.expander("Project requests", expanded=False):
        projects = store.list_projects(principal.issuer, principal.subject)
        if not projects:
            st.caption("Save a project before creating a request.")
        else:
            project_options = {
                f"{item.get('title', 'Untitled')} · {str(item['id'])[:8]}": str(item["id"])
                for item in projects
            }
            selected_label = st.selectbox("Workspace project", list(project_options), key="request_project")
            offer_options = {
                f"{offer.name} — {offer.availability.replace('_', ' ')}": key
                for key, offer in OFFER_CATALOG.items()
            }
            selected_offer = st.selectbox("Request type", list(offer_options), key="request_offer")
            deliverables_text = st.text_area(
                "Requested deliverables (one per line)",
                value="reviewed_profile.scad",
                key="request_deliverables",
            )
            scope = st.text_area("Scope notes", key="request_scope")
            if st.button("Create project request", key="create_project_request"):
                deliverables = tuple(line.strip() for line in deliverables_text.splitlines() if line.strip())
                try:
                    request = ProjectRequest.create(
                        owner_key=owner,
                        project_id=project_options[selected_label],
                        offer_key=offer_options[selected_offer],
                        deliverables=deliverables,
                        scope_summary=scope,
                    )
                    request_store.create(request)
                    st.success(f"Request created: {request.request_id[:8]}")
                except (ValueError, PermissionError) as exc:
                    st.error(str(exc))
        requests = request_store.list_for_owner(owner)
        if requests:
            st.caption("Your recent requests")
            for request in requests[:20]:
                with st.container(border=True):
                    st.write(f"**{OFFER_CATALOG[request.offer_key].name}** · {request.status}")
                    st.caption(f"Project {request.project_id[:8]} · Request {request.request_id[:8]}")
                    st.caption(", ".join(request.deliverables))
                    st.caption(f"Updated {request.updated_at}")
                    allowed = {
                        "draft": ["submitted", "cancelled"],
                        "submitted": ["accepted", "cancelled"],
                        "accepted": ["in_progress", "cancelled"],
                        "in_progress": ["delivered", "cancelled"],
                        "delivered": [],
                        "cancelled": [],
                    }[request.status]
                    if allowed:
                        next_status = st.selectbox(
                            "Update status",
                            ["(no change)"] + allowed,
                            key=f"request_status_{request.request_id}",
                        )
                        if next_status != "(no change)" and st.button(
                            "Apply status", key=f"apply_request_status_{request.request_id}"
                        ):
                            try:
                                request_store.transition(owner, request.request_id, next_status)
                                st.rerun()
                            except (ValueError, PermissionError) as exc:
                                st.error(str(exc))
        st.caption("Requests track work only. They do not collect payment or grant paid access.")


def main() -> None:
    st.set_page_config(page_title="LUMEN CAD", page_icon="📐", layout="wide")
    principal = require_authenticated_user()
    st.session_state["lumencad_audit_issuer"] = principal.issuer
    st.session_state["lumencad_audit_subject"] = principal.subject
    _render_revenue_offers()
    store = ProjectStore.from_environment()
    if hasattr(store, "initialize_schema"):
        store.initialize_schema()
    _render_saved_projects(store, principal)
    _render_project_requests(store, principal)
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
                        _audited_download_button(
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
                    _audited_download_button("Download inferred GLB mesh", mesh_bytes, "lumen-single-image-inferred.glb", "model/gltf-binary")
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
            review = build_contour_review(source, root / "contour-review", PipelineConfig(
                canny_low=low, canny_high=high,
                min_contour_area_px=float(min_area),
                simplify_epsilon_px=float(simplify),
                extrusion_mm=float(extrusion),
                reference_pixels=float(ref_px) if ref_px is not None else None,
                reference_mm=float(ref_mm) if ref_mm is not None else None,
            ))
            st.subheader("Operator contour review")
            st.write("Review the numbered candidates and select only the outlines to include in the reviewed export. The software does not decide which contour is the true part boundary.")
            st.image(review["preview_path"], caption="Numbered contour candidates — IDs are shown beside the detected outlines.", use_container_width=True)
            labels = {
                item["id"]: f"Contour {item['id']} · {item['area_px2']:.0f} px² · {item['vertex_count']} vertices"
                for item in review["candidates"]
            }
            selected_ids = st.multiselect(
                "Contours to include",
                options=list(labels),
                default=list(labels),
                format_func=lambda item: labels[item],
                key="lumencad_review_selected_contours",
            )
            with st.expander("Geometry integrity and boundary classification", expanded=True):
                try:
                    geometry_image = cv2.imread(str(source), cv2.IMREAD_COLOR)
                    geometry_contours, geometry_hierarchy = extract_hierarchy_contours(
                        geometry_image, canny_low=low, canny_high=high,
                        min_contour_area_px=float(min_area),
                        simplify_epsilon_px=float(simplify),
                    )
                    classifications = classify_contour_hierarchy(geometry_contours, geometry_hierarchy)
                    if selected_ids:
                        rows = []
                        for contour_id in selected_ids:
                            if contour_id >= len(geometry_contours):
                                continue
                            item = classifications[contour_id]
                            integrity = validate_closed_profile(geometry_contours[contour_id])
                            rows.append({
                                "Contour": contour_id,
                                "Boundary role": item["role"],
                                "Nesting depth": item["depth"],
                                "Area (px²)": round(item["area_px2"], 2),
                                "Profile valid": integrity["valid"],
                                "Issues": ", ".join(integrity["errors"]) or "None",
                            })
                        if rows:
                            st.dataframe(rows, use_container_width=True, hide_index=True)
                        st.caption("Boundary roles are inferred from the detected RETR_TREE nesting hierarchy. Confirm the classification against the source image before using it.")
                    else:
                        st.info("Select at least one contour to run integrity checks.")
                except Exception as exc:
                    st.error(f"Geometry analysis could not be completed: {exc}")
            with st.expander("Calibration uncertainty and dimensional tolerance"):
                st.write("Enter standard uncertainties for the physical reference and pixel-span measurement. The app propagates independent uncertainties and applies a conservative guard band.")
                u1, u2, u3 = st.columns(3)
                unc_ref_mm = u1.number_input("Reference length (mm)", min_value=0.001, value=10.0, step=0.1, key="lumencad_unc_ref_mm")
                unc_ref_px = u1.number_input("Reference span (px)", min_value=0.001, value=100.0, step=1.0, key="lumencad_unc_ref_px")
                ref_u = u2.number_input("Reference standard uncertainty (mm)", min_value=0.0, value=0.05, step=0.01, key="lumencad_ref_uncertainty")
                px_u = u2.number_input("Pixel-span standard uncertainty (px)", min_value=0.0, value=0.5, step=0.1, key="lumencad_pixel_uncertainty")
                coverage = u3.number_input("Coverage factor k", min_value=0.1, value=2.0, step=0.1, key="lumencad_uncertainty_k")
                dimension_px = u3.number_input("Dimension span being checked (px)", min_value=0.001, value=100.0, step=1.0, key="lumencad_dimension_px")
                target_px_u = u3.number_input("Target-span standard uncertainty (px)", min_value=0.0, value=0.5, step=0.1, key="lumencad_target_pixel_uncertainty")
                n1, n2, n3 = st.columns(3)
                nominal = n1.number_input("Nominal dimension (mm)", min_value=0.0, value=10.0, step=0.1, key="lumencad_nominal_mm")
                measured = n2.number_input("Measured dimension (mm)", min_value=0.0, value=10.0, step=0.1, key="lumencad_measured_mm")
                tolerance = n3.number_input("Bilateral tolerance (mm)", min_value=0.0, value=0.1, step=0.01, key="lumencad_tolerance_mm")
                if st.button("Evaluate uncertainty and tolerance", key="lumencad_uncertainty_eval"):
                    try:
                        result_u = propagate_scale_uncertainty(unc_ref_mm, unc_ref_px, ref_u, px_u, coverage)
                        st.json(result_u)
                        dimension_u = propagate_dimension_uncertainty(result_u, dimension_px, target_px_u)
                        st.json(dimension_u)
                        decision = evaluate_tolerance(measured, nominal, tolerance, dimension_u["expanded_dimension_uncertainty_mm"])
                        st.json(decision)
                        if decision["within_tolerance_with_guard_band"]:
                            st.success("Within the entered tolerance after the uncertainty guard band; independent metrology review is still required.")
                        else:
                            st.warning("Tolerance not demonstrated after applying the uncertainty guard band.")
                    except Exception as exc:
                        st.error(f"Uncertainty evaluation failed: {exc}")
            with st.expander("Open contour joining and controlled gap repair"):
                st.write("Upload a JSON array of open 2D polylines. Only unique endpoint matches within the specified gap are joined; ambiguous junctions are rejected.")
                segments_file = st.file_uploader("Open-contour segments (.json)", type=["json"], key="lumencad_open_segments")
                join_tolerance = st.number_input("Maximum endpoint gap (pixels)", min_value=0.0, value=2.0, step=0.1, key="lumencad_join_tolerance")
                if segments_file is not None and st.button("Join and validate open contours", key="lumencad_join_segments"):
                    try:
                        raw_segments = json.loads(segments_file.getvalue().decode("utf-8"))
                        joined = join_open_contours(raw_segments, tolerance_px=join_tolerance)
                        repair_report = {
                            "input_segment_count": len(raw_segments),
                            "output_chain_count": len(joined),
                            "join_tolerance_px": join_tolerance,
                            "chains": [chain.tolist() for chain in joined],
                            "validation": [validate_repaired_profile(chain) for chain in joined],
                            "manual_review_required": True,
                        }
                        st.json(repair_report)
                        _audited_download_button("Download contour repair report", json.dumps(repair_report, indent=2), "contour-repair-report.json", "application/json", key="lumencad_repair_report_download")
                    except Exception as exc:
                        st.error(f"Contour joining/repair rejected: {exc}")
            with st.expander("Multi-reference dimensional calibration"):
                st.write("Enter two independently measured reference spans visible on the same planar image. The calculated scale is a candidate result, not a certified measurement.")
                c1, c2 = st.columns(2)
                px1 = c1.number_input("Reference A length (pixels)", min_value=0.001, value=100.0, step=1.0, key="lumencad_ref_a_px")
                mm1 = c1.number_input("Reference A measured length (mm)", min_value=0.001, value=10.0, step=0.1, key="lumencad_ref_a_mm")
                px2 = c2.number_input("Reference B length (pixels)", min_value=0.001, value=200.0, step=1.0, key="lumencad_ref_b_px")
                mm2 = c2.number_input("Reference B measured length (mm)", min_value=0.001, value=20.0, step=0.1, key="lumencad_ref_b_mm")
                if st.button("Calculate multi-reference scale", key="lumencad_multiref_calibrate"):
                    try:
                        calibration = calibrate_multiple_references([px1, px2], [mm1, mm2])
                        st.metric("Median scale", f"{calibration.scale_mm_per_px:.8f} mm/px")
                        st.metric("Relative scale spread", f"{calibration.relative_scale_spread * 100:.4f}%")
                        st.caption(f"Residual RMSE: {calibration.reprojection_rmse_px:.8f} mm/px. Reference count: {calibration.reference_count}. Independent verification remains required.")
                    except Exception as exc:
                        st.error(f"Calibration failed: {exc}")
            reviewed_exports = None
            stl_artifacts = []
            include_stl = st.checkbox("Generate and verify STL with reviewed exports", value=True, key="lumencad_include_stl")
            if st.button("Apply selection and create reviewed CAD exports", type="primary", key="lumencad_apply_contour_review"):
                try:
                    reviewed_manifest = export_selected_contours(
                        source, root / "reviewed-export", selected_ids,
                        PipelineConfig(
                            canny_low=low, canny_high=high,
                            min_contour_area_px=float(min_area),
                            simplify_epsilon_px=float(simplify),
                            extrusion_mm=float(extrusion),
                            reference_pixels=float(ref_px) if ref_px is not None else None,
                            reference_mm=float(ref_mm) if ref_mm is not None else None,
                        ),
                    )
                    reviewed_dir = root / "reviewed-export"
                    st.success(f"Reviewed export created with {reviewed_manifest['selected_count']} selected contour(s).")
                    if include_stl:
                        try:
                            stl_report = export_stl_from_scad(
                                reviewed_dir / "reviewed_profile.scad",
                                reviewed_dir / "reviewed_profile.stl",
                            )
                            st.success("STL generated and reopened for mesh verification.")
                            st.json(stl_report)
                            stl_artifacts.extend([
                                ("reviewed_profile.stl", (reviewed_dir / "reviewed_profile.stl").read_bytes(), "model/stl"),
                                ("reviewed_profile.verification.json", (reviewed_dir / "reviewed_profile.verification.json").read_bytes(), "application/json"),
                            ])
                        except Exception as exc:
                            st.warning(f"STL generation/verification unavailable: {exc}. SVG and OpenSCAD exports remain available.")
                    st.image(str(reviewed_dir / "reviewed_profile_preview.png"), caption="Selected contours only.")
                    _audited_download_button("Download reviewed SVG", (reviewed_dir / "reviewed_profile.svg").read_bytes(), "reviewed_profile.svg", "image/svg+xml", key="reviewed-svg")
                    _audited_download_button("Download reviewed OpenSCAD model", (reviewed_dir / "reviewed_profile.scad").read_bytes(), "reviewed_profile.scad", "text/plain", key="reviewed-scad")
                    for artifact_name, artifact_bytes, artifact_type in stl_artifacts:
                        _audited_download_button(f"Download {artifact_name}", artifact_bytes, artifact_name, artifact_type, key=f"reviewed-{artifact_name}")
                    _audited_download_button("Download contour review manifest", (reviewed_dir / "contour_review_manifest.json").read_bytes(), "contour_review_manifest.json", "application/json", key="reviewed-manifest")
                    reviewed_exports = [
                        ("reviewed_profile.svg", (reviewed_dir / "reviewed_profile.svg").read_bytes(), "image/svg+xml"),
                        ("reviewed_profile.scad", (reviewed_dir / "reviewed_profile.scad").read_bytes(), "text/plain"),
                        ("reviewed_profile_preview.png", (reviewed_dir / "reviewed_profile_preview.png").read_bytes(), "image/png"),
                        ("contour_review_manifest.json", (reviewed_dir / "contour_review_manifest.json").read_bytes(), "application/json"),
                    ]
                    reviewed_exports.extend(stl_artifacts)
                except Exception as exc:
                    st.error(f"Contour review export failed: {exc}")
            st.caption("Automatic all-contour baseline outputs remain available for comparison; the reviewed exports above contain only the contours you selected.")
            _audited_download_button("Download baseline SVG (all candidates)", (output / "profile.svg").read_bytes(), "profile.svg", "image/svg+xml")
            _audited_download_button("Download baseline OpenSCAD model (all candidates)", (output / "profile.scad").read_bytes(), "profile.scad", "text/plain")
            _audited_download_button("Download baseline provenance manifest", (output / "manifest.json").read_bytes(), "manifest.json", "application/json")
            package = io.BytesIO()
            with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for filename in ("profile.svg", "profile.scad", "profile_preview.png", "manifest.json"):
                    archive.write(output / filename, arcname=filename)
                if reviewed_exports:
                    for filename, payload_bytes, _mime in reviewed_exports:
                        archive.writestr(filename, payload_bytes)
            package_bytes = package.getvalue()
            project_artifacts = [
                ("profile.svg", (output / "profile.svg").read_bytes(), "image/svg+xml"),
                ("profile.scad", (output / "profile.scad").read_bytes(), "text/plain"),
                ("profile_preview.png", (output / "profile_preview.png").read_bytes(), "image/png"),
                ("manifest.json", (output / "manifest.json").read_bytes(), "application/json"),
                ("lumencad-project.zip", package_bytes, "application/zip"),
            ]
            if reviewed_exports:
                project_artifacts.extend(reviewed_exports)
            project_id = _save_generated_project(
                store, principal, "Image-to-profile CAD project", project_artifacts,
            )
            st.success(f"Saved project {project_id} to your private workspace.")
            _audited_download_button(
                "Download complete CAD package",
                package_bytes,
                "lumencad-project.zip",
                "application/zip",
                type="primary",
            )
            st.warning("This is a 2D outline extruded to a user-selected depth. It is not automatic recovery of hidden 3D geometry, editable feature recognition, dimensional inspection, or manufacturing qualification.")


if __name__ == "__main__":
    main()
