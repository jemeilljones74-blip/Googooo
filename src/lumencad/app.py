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
from lumencad.dimensional_evidence import solve_dimensional_evidence
from lumencad.geometry_validation import (
    calibrate_multiple_references, classify_contour_hierarchy,
    extract_hierarchy_contours, validate_closed_profile,
)
from lumencad.profile_repair import join_open_contours, validate_repaired_profile
from lumencad.calibration_uncertainty import propagate_scale_uncertainty, propagate_dimension_uncertainty, evaluate_tolerance
from lumencad.stl_export import export_stl_from_scad
from lumencad.multiview import run_multiview_reconstruction
from lumencad.single_image import run_single_image_3d
from lumencad.security import validate_image_upload
from lumencad.auth import require_authenticated_user
from lumencad.storage import ProjectStore
from lumencad.backup import inspect_backup
from lumencad.project_dna import build_manifest, sign_manifest
from lumencad.recovery import run_recovery_audit
from lumencad.package_builder import build_prototype_package
from lumencad.metrology_verification import evaluate_independent_measurements
from lumencad.scan_deviation import compare_scan_to_cad_mesh
from lumencad.dna_launch_guardian import Check, CheckState, evaluate_launch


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






def _render_metrology_verification(store: ProjectStore, principal) -> None:
    st.header("Geometry Intelligence · independent dimensional inspection")
    st.write(
        "Compare nominal CAD feature dimensions with traceable external measurements. "
        "Attach a reconstructed scan as supporting geometry evidence. Point clouds do not "
        "automatically establish dimensions; the measurement records must come from an "
        "independent measurement process."
    )
    with st.expander("Inspect CAD dimensions against independent measurements", expanded=False):
        nominal_json = st.text_area(
            "CAD nominal feature dimensions (millimetres) · JSON object",
            value='{"overall_length": 100.0, "overall_width": 50.0}',
            key="lumencad_metrology_nominal_json",
        )
        measurement_json = st.text_area(
            "Independent measurement records · JSON array",
            value='[{"feature_id":"overall_length","measured_mm":100.02,"expanded_uncertainty_mm":0.01,"tolerance_mm":0.10,"instrument_id":"CALIPER-01","calibration_certificate_id":"CERT-001","calibration_due":"2027-06-30","measured_at":"2026-12-28","measurement_id":"MEAS-001","traceability_reference":"INSPECTION-RECORD-001","calibration_status":"valid"}]',
            height=240,
            key="lumencad_metrology_measurements_json",
        )
        scan = st.file_uploader(
            "Optional reconstructed scan / point cloud evidence",
            type=["ply", "pcd", "xyz", "xyzn", "xyzrgb"],
            key="lumencad_metrology_scan_upload",
        )
        reference_mesh = st.file_uploader(
            "Reference CAD surface mesh for deviation mapping",
            type=["stl", "obj", "ply"],
            key="lumencad_reference_cad_mesh_upload",
        )
        deviation_unit = st.selectbox(
            "Shared scan / CAD coordinate unit",
            ["mm", "cm", "m", "in"],
            key="lumencad_deviation_coordinate_unit",
        )
        deviation_tolerance = st.number_input(
            "Point-to-surface deviation limit (mm)",
            min_value=0.0,
            value=0.10,
            step=0.01,
            key="lumencad_deviation_tolerance_mm",
        )
        if scan is not None:
            scan_bytes = scan.getvalue()
            st.caption(
                f"Attached scan: {scan.name} · {len(scan_bytes):,} bytes · "
                f"SHA-256 {__import__('hashlib').sha256(scan_bytes).hexdigest()}"
            )
            if len(scan_bytes) > 100 * 1024 * 1024:
                st.error("Scan evidence exceeds the 100 MiB upload limit.")
                scan = None
        if st.button("Evaluate independent measurements", type="primary", key="lumencad_metrology_evaluate"):
            try:
                cad_dimensions = json.loads(nominal_json)
                measurements = json.loads(measurement_json)
                report = evaluate_independent_measurements(cad_dimensions, measurements)
                report["scan_evidence"] = None
                artifacts = [
                    ("independent-metrology-report.json", json.dumps(report, indent=2).encode("utf-8"), "application/json"),
                    ("cad-nominal-dimensions.json", nominal_json.encode("utf-8"), "application/json"),
                    ("independent-measurements.json", measurement_json.encode("utf-8"), "application/json"),
                ]
                if scan is not None:
                    scan_bytes = scan.getvalue()
                    scan_record = {
                        "filename": scan.name,
                        "size_bytes": len(scan_bytes),
                        "sha256": __import__("hashlib").sha256(scan_bytes).hexdigest(),
                        "role": "supporting_reconstructed_scan_not_an_independent_measurement",
                    }
                    report["scan_evidence"] = scan_record
                    artifacts[0] = (
                        "independent-metrology-report.json",
                        json.dumps(report, indent=2).encode("utf-8"),
                        "application/json",
                    )
                    artifacts.append((scan.name, scan_bytes, "application/octet-stream"))
                st.session_state["lumencad_metrology_report"] = report
                project_id = _save_generated_project(
                    store, principal, "Independent dimensional inspection", artifacts
                )
                st.success(f"Inspection report saved to private project {project_id}.")
            except (ValueError, TypeError, json.JSONDecodeError) as exc:
                st.error(f"Metrology evaluation could not be completed: {exc}")
            except Exception as exc:
                st.error(f"Metrology report could not be saved: {exc}")
        report = st.session_state.get("lumencad_metrology_report")
        if report:
            st.subheader("Inspection result")
            st.metric("Overall review status", report["overall_status"])
            st.json({key: value for key, value in report.items() if key != "results"})
            st.dataframe(report["results"], use_container_width=True, hide_index=True)
            st.download_button(
                "Download independent metrology report",
                json.dumps(report, indent=2),
                "independent-metrology-report.json",
                "application/json",
                key="lumencad_metrology_report_download",
            )
            st.warning(
                "PASS_FOR_ENGINEERING_REVIEW is not a manufacturing release. "
                "Calibration certificates and instrument status remain user-supplied "
                "and must be independently reviewed."
            )
        st.divider()
        st.subheader("CAD-to-scan deviation map")
        st.caption(
            "The scan and CAD mesh must already be registered in the same coordinate frame "
            "and use the same units. This computes closest-triangle-surface distances; it "
            "does not perform automatic registration or certify the scan scale."
        )
        can_compare = scan is not None and reference_mesh is not None
        if st.button(
            "Generate point-to-surface deviation map",
            disabled=not can_compare,
            key="lumencad_generate_deviation_map",
        ):
            try:
                scan_bytes = scan.getvalue()
                mesh_bytes = reference_mesh.getvalue()
                if max(len(scan_bytes), len(mesh_bytes)) > 100 * 1024 * 1024:
                    raise ValueError("Each scan and CAD mesh upload must be 100 MiB or smaller.")
                with tempfile.TemporaryDirectory(prefix="lumencad-deviation-") as tmp:
                    root = Path(tmp)
                    scan_path = root / ("scan" + Path(scan.name).suffix.lower())
                    mesh_path = root / ("reference" + Path(reference_mesh.name).suffix.lower())
                    output_path = root / "scan-deviation-map.ply"
                    scan_path.write_bytes(scan_bytes)
                    mesh_path.write_bytes(mesh_bytes)
                    deviation_report = compare_scan_to_cad_mesh(
                        scan_path, mesh_path, output_path,
                        tolerance_mm=float(deviation_tolerance),
                        coordinate_unit=deviation_unit,
                    )
                    report_bytes = json.dumps(deviation_report, indent=2).encode("utf-8")
                    deviation_bytes = output_path.read_bytes()
                    project_id = _save_generated_project(
                        store, principal, "CAD-to-scan deviation inspection",
                        [
                            ("scan-deviation-report.json", report_bytes, "application/json"),
                            ("scan-deviation-map.ply", deviation_bytes, "application/octet-stream"),
                            (scan.name, scan_bytes, "application/octet-stream"),
                            (reference_mesh.name, mesh_bytes, "application/octet-stream"),
                        ],
                    )
                    st.success(f"Deviation map saved to private project {project_id}.")
                    st.metric("RMS deviation", f"{deviation_report['rms_deviation_mm']:.4f} mm")
                    st.metric("95th percentile", f"{deviation_report['p95_deviation_mm']:.4f} mm")
                    st.metric("Points outside limit", deviation_report["points_outside_tolerance"])
                    st.json(deviation_report)
                    st.download_button(
                        "Download colored scan deviation map (.ply)",
                        deviation_bytes,
                        "scan-deviation-map.ply",
                        "application/octet-stream",
                        key="lumencad_deviation_map_download",
                    )
                    st.download_button(
                        "Download deviation analysis report",
                        report_bytes,
                        "scan-deviation-report.json",
                        "application/json",
                        key="lumencad_deviation_report_download",
                    )
            except Exception as exc:
                st.error(f"CAD-to-scan deviation analysis failed: {exc}")
                st.info("The feature requires the optional Open3D geometry dependency: pip install 'lumencad[geometry]'.")

def _render_prototype_package_builder(store: ProjectStore, principal) -> None:
    st.header("Prototype manufacturing package builder")
    st.write(
        "Assemble supplied CAD, drawing, BOM and engineering evidence into a "
        "revision-controlled dossier. LUMEN CAD checks completeness; it does not "
        "invent missing specifications or authorize manufacture."
    )
    with st.expander("Create a prototype dossier", expanded=True):
        part_col, rev_col, units_col = st.columns(3)
        part_number = part_col.text_input("Part number", key="pkg_part_number")
        revision = rev_col.text_input("Revision", value="A", key="pkg_revision")
        units = units_col.selectbox("Model coordinate units", ["mm", "in", "cm", "m", "ft"], key="pkg_units")
        quantity = st.number_input("Prototype quantity", min_value=1, max_value=10000, value=1, step=1, key="pkg_quantity")
        intended_use = st.text_input("Prototype purpose / what this build must demonstrate", key="pkg_intended_use")
        critical_features = st.text_area(
            "Critical features to verify (identify the actual drawing callouts)",
            key="pkg_critical_features",
        )
        material = st.text_area(
            "Material grade / specification (do not enter an unverified guess)",
            key="pkg_material",
        )
        process = st.text_input(
            "Proposed manufacturing process (pending engineering/supplier review)",
            key="pkg_process",
        )
        inspection = st.text_area(
            "Inspection and acceptance plan (include approved criteria or state pending)",
            key="pkg_inspection",
        )
        saved_projects = store.list_projects(principal.issuer, principal.subject)
        project_labels = ["Upload files only"] + [
            f"{project['title']} · {str(project['id'])[:8]}" for project in saved_projects
        ]
        selected_project_label = st.selectbox(
            "Optional source: an existing private LUMEN CAD project",
            project_labels,
            key="pkg_saved_project",
        )
        selected_saved_artifacts = []
        if selected_project_label != "Upload files only":
            project_index = project_labels.index(selected_project_label) - 1
            selected_project = saved_projects[project_index]
            saved_artifacts = store.list_artifacts(
                principal.issuer, principal.subject, str(selected_project["id"])
            )
            artifact_labels = {
                f"{item['display_name']} · {str(item['id'])[:8]}": item
                for item in saved_artifacts
            }
            chosen_artifact_labels = st.multiselect(
                "Select saved CAD outputs to include",
                list(artifact_labels),
                key="pkg_saved_artifacts",
            )
            selected_saved_artifacts = [
                artifact_labels[label] for label in chosen_artifact_labels
            ]
        uploads = st.file_uploader(
            "Add additional CAD models, drawings, BOM and supporting evidence",
            type=["step", "stp", "iges", "igs", "stl", "3mf", "obj", "glb",
                  "gltf", "scad", "fcstd", "f3d", "sldprt", "sldasm",
                  "pdf", "dxf", "dwg", "csv", "xlsx", "txt", "md",
                  "json", "png", "jpg", "jpeg", "svg", "zip"],
            accept_multiple_files=True,
            key="pkg_uploads",
        )
        role_options = [
            "native_cad", "neutral_3d", "mesh", "drawing", "bom",
            "material_specification", "process_specification",
            "inspection_plan", "analysis_report", "reference",
        ]
        role_by_extension = {
            ".step": "neutral_3d", ".stp": "neutral_3d",
            ".iges": "neutral_3d", ".igs": "neutral_3d",
            ".stl": "mesh", ".3mf": "mesh", ".obj": "mesh",
            ".glb": "mesh", ".gltf": "mesh", ".scad": "native_cad",
            ".fcstd": "native_cad", ".f3d": "native_cad",
            ".sldprt": "native_cad", ".sldasm": "native_cad",
            ".dxf": "drawing", ".dwg": "drawing", ".pdf": "drawing", ".svg": "drawing",
            ".csv": "bom", ".xlsx": "bom",
        }
        selected_roles = {}
        for index, artifact in enumerate(selected_saved_artifacts):
            suffix = Path(artifact["display_name"]).suffix.lower()
            default_role = role_by_extension.get(suffix, "reference")
            selected_roles[f"saved:{artifact['id']}"] = st.selectbox(
                f"Saved file role · {artifact['display_name']}",
                role_options,
                index=role_options.index(default_role),
                key=f"pkg_saved_role_{index}",
            )
        if uploads:
            st.caption("Confirm the role assigned to each additional uploaded file.")
            for index, item in enumerate(uploads):
                suffix = Path(item.name).suffix.lower()
                default_role = role_by_extension.get(suffix, "reference")
                selected_roles[f"upload:{index}"] = st.selectbox(
                    f"Uploaded file role · {item.name}",
                    role_options,
                    index=role_options.index(default_role),
                    key=f"pkg_role_{index}",
                )
        if st.button("Build prototype dossier", type="primary", key="pkg_build"):
            try:
                file_records = []
                for artifact in selected_saved_artifacts:
                    metadata, payload = store.read_artifact(
                        principal.issuer, principal.subject, str(artifact["id"])
                    )
                    file_records.append((
                        metadata["display_name"], payload,
                        selected_roles[f"saved:{artifact['id']}"],
                    ))
                for index, item in enumerate(uploads or []):
                    file_records.append((
                        item.name, item.getvalue(), selected_roles[f"upload:{index}"],
                    ))
                package_bytes, manifest = build_prototype_package(
                    part_number=part_number,
                    revision=revision,
                    coordinate_units=units,
                    files=file_records,
                    material_specification=material,
                    manufacturing_process=process,
                    prototype_quantity=int(quantity),
                    intended_use=intended_use,
                    critical_features=critical_features,
                    inspection_plan=inspection,
                )
                project_id = _save_generated_project(
                    store, principal, f"Prototype dossier · {part_number} · Rev {revision}",
                    [
                        (f"{part_number}_Rev-{revision}_prototype-package.zip",
                         package_bytes, "application/zip"),
                        (f"{part_number}_Rev-{revision}_package-manifest.json",
                         json.dumps(manifest, indent=2).encode("utf-8"), "application/json"),
                    ],
                )
                st.success(f"Prototype dossier saved to private project {project_id}.")
                st.warning(
                    "DRAFT ONLY — not approved for manufacture. A qualified engineering "
                    "reviewer must verify geometry, dimensions, tolerances, material, process, "
                    "inspection criteria and applicable requirements."
                )
                st.json(manifest)
                st.download_button(
                    "Download prototype manufacturing dossier (.zip)",
                    package_bytes,
                    file_name=f"{part_number}_Rev-{revision}_prototype-package.zip",
                    mime="application/zip",
                    type="primary",
                    key="pkg_download",
                )
            except Exception as exc:
                st.error(f"Could not build prototype dossier: {exc}")



def _render_dna_launch_guardian() -> None:
    """Interactive, evidence-backed release gate; entered evidence is user supplied."""
    st.header("DNA Launch Guardian")
    st.caption(
        "Release readiness workspace. This screen evaluates evidence you enter; "
        "it does not independently probe your hosting provider or certify a deployment."
    )
    definitions = [
        ("build", "Build and dependency installation"),
        ("automated_tests", "Full automated test suite"),
        ("security", "Security and dependency checks"),
        ("deployment_live", "Deployment is live"),
        ("public_route", "Public application route"),
        ("expected_application_content", "Expected LUMEN CAD content"),
        ("persistent_data", "Persistent storage read/write"),
    ]
    checks = []
    with st.form("dna_launch_guardian_form"):
        st.write("Record the observed result and the evidence source for each required check.")
        for key, label in definitions:
            st.markdown(f"**{label}**")
            col_state, col_evidence = st.columns([1, 2])
            with col_state:
                raw_state = st.selectbox(
                    "Result", ["UNKNOWN", "PASS", "FAIL"],
                    index=0, key=f"dna_guardian_state_{key}",
                )
            with col_evidence:
                evidence = st.text_input(
                    "Evidence / run URL / reason",
                    key=f"dna_guardian_evidence_{key}",
                    placeholder="Paste a CI run, deployment URL, health result, or explain why unknown",
                )
            checks.append((key, raw_state, evidence))
        submitted = st.form_submit_button("Evaluate release evidence", type="primary")
    if submitted:
        try:
            records = [
                Check(
                    name=key,
                    state=CheckState(raw_state),
                    evidence=evidence.strip() or "No evidence supplied; result remains unverified",
                )
                for key, raw_state, evidence in checks
            ]
            decision = evaluate_launch(records)
            st.subheader(f"Release decision: {decision.status}")
            if decision.release_allowed:
                st.success("All required checks are marked PASS. This is an evidence review, not an automatic deployment promotion.")
            else:
                st.error("Release blocked. Required checks must have explicit PASS results.")
            st.json({
                "release_allowed": decision.release_allowed,
                "checks_total": decision.checks_total,
                "checks_passed": decision.checks_passed,
                "checks_failed": decision.checks_failed,
                "checks_unknown": decision.checks_unknown,
                "failed_required": list(decision.failed_required),
                "unknown_required": list(decision.unknown_required),
                "evaluated_at": decision.evaluated_at,
                "evidence": list(decision.evidence),
            })
        except (ValueError, TypeError) as exc:
            st.error(f"Could not evaluate release evidence: {exc}")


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
    logo_path = Path(__file__).resolve().parent / "assets" / "lumen-cad-logo.webp"
    if logo_path.is_file():
        st.image(str(logo_path), width=420)
    st.title("LUMEN CAD")
    st.caption("FROM PAPER TO PRECISION IN 3D")
    st.caption("Image-to-profile CAD workspace • review all inferred geometry before use")
    st.caption(f"Signed in as {principal.email or 'authenticated user'}")
    _render_dna_launch_guardian()
    st.divider()
    _render_prototype_package_builder(store, principal)
    _render_metrology_verification(store, principal)
    st.divider()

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
        with st.expander("Planar perspective correction and multi-reference calibration"):
            corners_json = st.text_area(
                "Four planar corners as JSON: [[top-left x,y],[top-right x,y],[bottom-right x,y],[bottom-left x,y]]",
                value="", key="lumencad_rectification_corners",
                help="Coordinates are measured in pixels on the original uploaded image. Leave blank to skip rectification.",
            )
            references_json = st.text_area(
                "Optional 2–100 measured same-plane references as JSON, e.g. [{\"pixel_length\":100,\"length_mm\":10},{\"pixel_length\":200,\"length_mm\":20}]",
                value="", key="lumencad_multi_reference_spans",
                help="When supplied, these replace the single-reference inputs. Inconsistent spans block metric export.",
            )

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
                rectification_corners = json.loads(corners_json) if corners_json.strip() else None
                calibration_references = json.loads(references_json) if references_json.strip() else None
                pipeline_config = PipelineConfig(
                    canny_low=low,
                    canny_high=high,
                    min_contour_area_px=float(min_area),
                    simplify_epsilon_px=float(simplify),
                    extrusion_mm=float(extrusion),
                    reference_pixels=float(ref_px) if ref_px is not None and not references_json.strip() else None,
                    reference_mm=float(ref_mm) if ref_mm is not None and not references_json.strip() else None,
                    rectification_corners=rectification_corners,
                    calibration_references=calibration_references,
                )
                manifest = run_pipeline(source, output, pipeline_config)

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
            review = build_contour_review(source, root / "contour-review", pipeline_config)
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
                        st.download_button("Download contour repair report", json.dumps(repair_report, indent=2), "contour-repair-report.json", "application/json", key="lumencad_repair_report_download")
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
            with st.expander("Evidence Fusion Calibration — cross-check references"):
                st.write("Combine multiple measured spans, compare horizontal and vertical scale, and flag inconsistent references before exporting. This engine never infers hidden depth or silently certifies user-entered measurements.")
                default_evidence = json.dumps([
                    {"label": "Horizontal reference A", "axis": "x", "pixel_length": 100.0, "length_mm": 10.0, "independently_verified": False},
                    {"label": "Vertical reference B", "axis": "y", "pixel_length": 200.0, "length_mm": 20.0, "independently_verified": False}
                ], indent=2)
                evidence_json = st.text_area("Measured reference evidence (JSON)", value=default_evidence, height=190, key="lumencad_evidence_fusion_json")
                if st.button("Run evidence-fusion calibration", key="lumencad_evidence_fusion_run"):
                    try:
                        evidence_result = solve_dimensional_evidence(json.loads(evidence_json))
                        st.session_state["lumencad_evidence_fusion_result"] = evidence_result
                    except Exception as exc:
                        st.error(f"Evidence-fusion calibration rejected: {exc}")
                evidence_result = st.session_state.get("lumencad_evidence_fusion_result")
                if evidence_result:
                    if evidence_result["status"] == "REVIEW_REQUIRED":
                        st.warning("Reference disagreement detected. Resolve perspective, measurement, or image-plane issues before using this scale.")
                    else:
                        st.info("Candidate scale calculated. This does not independently verify the physical object.")
                    st.metric("Fused scale", f"{evidence_result['scale_mm_per_px']:.8f} mm/px")
                    st.json(evidence_result)
                    st.download_button("Download dimensional evidence report", json.dumps(evidence_result, indent=2), "dimensional-evidence-report.json", "application/json", key="lumencad_evidence_fusion_download")
                    st.caption("Manufacturing release remains blocked until traceable independent metrology review.")

            reviewed_exports = None
            stl_artifacts = []
            include_stl = st.checkbox("Generate and verify STL with reviewed exports", value=True, key="lumencad_include_stl")
            if st.button("Apply selection and create reviewed CAD exports", type="primary", key="lumencad_apply_contour_review"):
                try:
                    reviewed_manifest = export_selected_contours(
                        source, root / "reviewed-export", selected_ids,
                        pipeline_config,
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
                    st.download_button("Download reviewed SVG", (reviewed_dir / "reviewed_profile.svg").read_bytes(), "reviewed_profile.svg", "image/svg+xml", key="reviewed-svg")
                    st.download_button("Download reviewed OpenSCAD model", (reviewed_dir / "reviewed_profile.scad").read_bytes(), "reviewed_profile.scad", "text/plain", key="reviewed-scad")
                    for artifact_name, artifact_bytes, artifact_type in stl_artifacts:
                        st.download_button(f"Download {artifact_name}", artifact_bytes, artifact_name, artifact_type, key=f"reviewed-{artifact_name}")
                    st.download_button("Download contour review manifest", (reviewed_dir / "contour_review_manifest.json").read_bytes(), "contour_review_manifest.json", "application/json", key="reviewed-manifest")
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
            st.download_button("Download baseline SVG (all candidates)", (output / "profile.svg").read_bytes(), "profile.svg", "image/svg+xml")
            st.download_button("Download baseline OpenSCAD model (all candidates)", (output / "profile.scad").read_bytes(), "profile.scad", "text/plain")
            st.download_button("Download baseline provenance manifest", (output / "manifest.json").read_bytes(), "manifest.json", "application/json")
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
