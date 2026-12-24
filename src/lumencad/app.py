from __future__ import annotations

import io
import os
import tempfile
import zipfile
from pathlib import Path

import streamlit as st

from lumencad.pipeline import PipelineConfig, run_pipeline
from lumencad.multiview import run_multiview_reconstruction
from lumencad.single_image import run_single_image_3d
from lumencad.security import MAX_IMAGE_BYTES, validate_image_upload
from lumencad.entitlements import Feature, has_feature, require_feature, FeatureLockedError
from lumencad.project_store import UserProjectStore, ProjectStoreError, ProjectStoreConfigurationError
from lumencad.private_storage import PrivateProjectStorage
from lumencad.auth_supabase import AuthenticationError, AuthenticationConfigurationError
from supabase import create_client



def _render_authentication() -> UserProjectStore | None:
    """Authenticate with Supabase Auth; keep access tokens in server-side session state."""
    url = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
    key = os.environ.get("SUPABASE_ANON_KEY", "").strip()
    if not url or not key or not url.startswith("https://"):
        st.error("Account service is not configured. Set SUPABASE_URL and SUPABASE_ANON_KEY in the hosting secret manager.")
        st.stop()
    token = st.session_state.get("lumen_access_token")
    if token:
        try:
            store = UserProjectStore.from_access_token(token)
            st.sidebar.caption(f"Signed in · {store.identity.email or store.owner_id}")
            if st.sidebar.button("Sign out", use_container_width=True):
                try:
                    create_client(url, key).auth.sign_out()
                except Exception:
                    pass
                st.session_state.pop("lumen_access_token", None)
                st.session_state.pop("lumen_refresh_token", None)
                st.rerun()
            return store
        except (AuthenticationError, AuthenticationConfigurationError, ProjectStoreError, ProjectStoreConfigurationError):
            refresh_token = st.session_state.get("lumen_refresh_token")
            refreshed = None
            if refresh_token:
                try:
                    refreshed = create_client(url, key).auth.refresh_session(refresh_token)
                except Exception:
                    refreshed = None
            refreshed_session = getattr(refreshed, "session", None) if refreshed else None
            if refreshed_session and getattr(refreshed_session, "access_token", None):
                st.session_state["lumen_access_token"] = refreshed_session.access_token
                st.session_state["lumen_refresh_token"] = getattr(refreshed_session, "refresh_token", refresh_token)
                st.rerun()
            st.session_state.pop("lumen_access_token", None)
            st.session_state.pop("lumen_refresh_token", None)
            st.warning("Your session expired or could not be refreshed. Please sign in again.")

    st.subheader("Your LUMEN CAD account")
    login_tab, signup_tab = st.tabs(["Sign in", "Create account"])
    with login_tab:
        with st.form("lumen_sign_in"):
            email = st.text_input("Email address", key="lumen_login_email")
            password = st.text_input("Password", type="password", key="lumen_login_password")
            submitted = st.form_submit_button("Sign in", type="primary")
        if submitted:
            try:
                client = create_client(url, key)
                response = client.auth.sign_in_with_password({"email": email.strip(), "password": password})
                session = getattr(response, "session", None)
                if session is None or not getattr(session, "access_token", None):
                    st.error("The identity provider did not issue a session. Check your credentials and email verification.")
                else:
                    st.session_state["lumen_access_token"] = session.access_token
                    st.session_state["lumen_refresh_token"] = getattr(session, "refresh_token", None)
                    st.rerun()
            except Exception:
                st.error("Sign-in failed. Check your credentials, email verification, and account-service availability.")
    with signup_tab:
        with st.form("lumen_sign_up"):
            new_email = st.text_input("Email address", key="lumen_signup_email")
            new_password = st.text_input("Password (at least 12 characters)", type="password", key="lumen_signup_password")
            confirm = st.text_input("Confirm password", type="password", key="lumen_signup_confirm")
            submitted = st.form_submit_button("Create account")
        if submitted:
            if len(new_password) < 12:
                st.error("Choose a password with at least 12 characters.")
            elif new_password != confirm:
                st.error("The passwords do not match.")
            else:
                try:
                    client = create_client(url, key)
                    response = client.auth.sign_up({"email": new_email.strip(), "password": new_password})
                    session = getattr(response, "session", None)
                    if session is not None and getattr(session, "access_token", None):
                        st.session_state["lumen_access_token"] = session.access_token
                        st.session_state["lumen_refresh_token"] = getattr(session, "refresh_token", None)
                        st.rerun()
                    else:
                        st.success("Account request received. Verify your email, then sign in.")
                except Exception:
                    st.error("Account creation failed. Check the email address and identity-provider settings.")
    return None


def main() -> None:
    st.set_page_config(page_title="LUMEN CAD", page_icon="📐", layout="wide")
    st.title("LUMEN CAD")
    st.caption("Image-to-profile CAD workspace • review all inferred geometry before use")

    store = _render_authentication()
    if store is None:
        st.info("Sign in or create an account to use your private cloud project workspace. Multi-view reconstruction remains free.")
        return

    entitlement = store.get_entitlement()
    st.sidebar.caption(f"Current access: {entitlement.plan.value.upper()} plan")
    st.sidebar.info("Free access includes profile processing, on-screen review, and multi-view 3D reconstruction. Paid downloads remain disabled until verified billing and server-side entitlements are deployed.")
    with st.sidebar.expander("Compare plans", expanded=True):
        st.markdown("**FREE — $0**")
        st.write("Create projects, process profile images, inspect contour previews, and use multi-view 3D reconstruction.")
        st.markdown("**PROJECT — paid upgrade (not yet available)**")
        st.write("Planned SVG, OpenSCAD, provenance manifest, and complete CAD package downloads.")
        st.markdown("**STUDIO — premium (not yet available)**")
        st.write("Planned advanced inference, team workspace, priority processing, and advanced reports.")
        st.caption("Subscriptions are activated only after a signed Stripe webhook updates your account entitlement. A checkout return URL alone never unlocks paid features.")
        if entitlement.plan.value == "free":
            st.markdown("**Upgrade your account**")
            checkout_col1, checkout_col2 = st.columns(2)
            with checkout_col1:
                if st.button("Upgrade to Project", use_container_width=True):
                    try:
                        response = store.client.functions.invoke("create-checkout", options={"body": {"plan": "project"}, "headers": {"Authorization": f"Bearer {store.access_token}"}})
                        data = getattr(response, "data", None) or {}
                        checkout_url = data.get("checkout_url") if isinstance(data, dict) else None
                        if checkout_url and checkout_url.startswith("https://checkout.stripe.com/"):
                            st.link_button("Continue to secure checkout", checkout_url, use_container_width=True)
                        else:
                            st.error("Checkout is not configured or did not return a trusted Stripe Checkout URL.")
                    except Exception:
                        st.error("Checkout is unavailable. The billing service may not yet be deployed or configured.")
            with checkout_col2:
                if st.button("Upgrade to Studio", use_container_width=True):
                    try:
                        response = store.client.functions.invoke("create-checkout", options={"body": {"plan": "studio"}, "headers": {"Authorization": f"Bearer {store.access_token}"}})
                        data = getattr(response, "data", None) or {}
                        checkout_url = data.get("checkout_url") if isinstance(data, dict) else None
                        if checkout_url and checkout_url.startswith("https://checkout.stripe.com/"):
                            st.link_button("Continue to secure checkout", checkout_url, use_container_width=True)
                        else:
                            st.error("Checkout is not configured or did not return a trusted Stripe Checkout URL.")
                    except Exception:
                        st.error("Checkout is unavailable. The billing service may not yet be deployed or configured.")
        else:
            st.success(f"Your {entitlement.plan.value.upper()} subscription is active.")

    st.header("Private project workspace")
    st.caption("Projects are stored in the authenticated Supabase account. Database Row-Level Security remains the enforcement boundary.")
    try:
        projects = store.list_projects()
        with st.expander("Create a project", expanded=not projects):
            with st.form("create_lumencad_project"):
                new_name = st.text_input("Project name", max_chars=120)
                new_description = st.text_area("Project description", max_chars=2000)
                create_clicked = st.form_submit_button("Create project")
            if create_clicked:
                try:
                    created = store.create_project(new_name, new_description)
                    st.success(f"Created project {created['id']}")
                    st.rerun()
                except (ValueError, ProjectStoreError) as exc:
                    st.error(str(exc))
        projects = store.list_projects()
        if projects:
            labels = {
                f"{item['project_name']} · {item['status']} · {item['id'][:8]}": item
                for item in projects
            }
            selected = labels[st.selectbox("Open project", list(labels))]
            st.write(f"Project ID: {selected['id']} · Revision: {selected['revision']}")
            with st.form("update_lumencad_project"):
                edit_name = st.text_input("Project name", value=selected["project_name"], max_chars=120)
                edit_description = st.text_area("Project description", value=selected["description"], max_chars=2000)
                statuses = ["draft", "in_review", "customer_accepted", "archived"]
                edit_status = st.selectbox("Workflow status", statuses, index=statuses.index(selected["status"]))
                save_clicked = st.form_submit_button("Save project")
            if save_clicked:
                try:
                    store.update_project(selected["id"], expected_revision=selected["revision"],
                                          name=edit_name, description=edit_description, status=edit_status)
                    st.success("Project record updated.")
                    st.rerun()
                except (ValueError, ProjectStoreError) as exc:
                    st.error(str(exc))
            with st.expander("Project change history"):
                events = store.list_project_events(selected["id"])
                if events:
                    st.dataframe(events, use_container_width=True, hide_index=True)
                else:
                    st.info("No project events recorded yet.")
            with st.expander("Private project files"):
                st.caption("Files are stored in the private LUMEN bucket under your verified account and project. Links expire quickly.")
                upload = st.file_uploader(
                    "Upload a project asset",
                    type=["png", "jpg", "jpeg", "webp", "stl", "obj", "zip", "scad", "svg", "json"],
                    key=f"private_asset_{selected['id']}",
                )
                if upload is not None and st.button("Store private file", key=f"store_asset_{selected['id']}"):
                    try:
                        stored = PrivateProjectStorage(store).upload(
                            selected["id"], upload.name, upload.getvalue(), upload.type or None
                        )
                        st.success(f"Stored {stored.size_bytes:,} bytes securely.")
                        st.code(stored.object_key)
                        st.session_state["lumen_last_object_key"] = stored.object_key
                    except (ValueError, ProjectStoreError) as exc:
                        st.error(str(exc))
                last_key = st.session_state.get("lumen_last_object_key")
                if last_key and last_key.startswith(f"{store.owner_id}/projects/{selected['id']}/"):
                    if st.button("Create temporary download link", key=f"download_asset_{selected['id']}"):
                        try:
                            signed_url = PrivateProjectStorage(store).create_download_url(last_key)
                            st.link_button("Download private file (expires in 2 minutes)", signed_url)
                        except ProjectStoreError as exc:
                            st.error(str(exc))
        else:
            st.info("Create your first cloud project to begin.")
    except ProjectStoreError as exc:
        st.error(f"Cloud project workspace unavailable: {exc}")
        st.stop()

    st.header("Multi-view 3D reconstruction")
    if not has_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION):
        st.warning("Multi-view reconstruction is temporarily unavailable for this account. Free access includes this capability; check account status or contact support.")
    if has_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION):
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
            colmap_executable = os.environ.get("LUMENCAD_COLMAP_EXECUTABLE", "colmap")
            st.caption("COLMAP executable is configured by the hosting environment.")
            scale_reference = st.text_input("Scale reference note (recorded only; does not calibrate)", placeholder="e.g. 100 mm calibration bar visible in every view", help="This text is stored as provenance only. It does not apply metric scale to the reconstruction; independently calibrate the resulting point cloud before dimensional use.")
        run_mesh = st.checkbox("Attempt dense Poisson surface meshing", value=True)
        if st.button("Run multi-view 3D reconstruction", type="primary", disabled=not multi_uploads):
            require_feature(entitlement, Feature.MULTIVIEW_RECONSTRUCTION)
            if len(multi_uploads) < 3:
                st.error("At least three overlapping photographs are required.")
            elif len(multi_uploads) > 20:
                st.error("A maximum of 20 photographs is allowed per reconstruction.")
            else:
                with st.spinner("Running camera calibration, feature matching, sparse reconstruction and dense stereo. This can take several minutes and may require a GPU."):
                    try:
                        with tempfile.TemporaryDirectory(prefix="lumen-multiview-") as tmp:
                            root = Path(tmp)
                            image_dir = root / "images"
                            image_dir.mkdir()
                            allowed = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
                            total_upload_bytes = 0
                            for index, item in enumerate(multi_uploads):
                                suffix = Path(item.name).suffix.lower()
                                if suffix not in allowed:
                                    raise ValueError(f"Unsupported image type: {suffix}")
                                payload = item.getvalue()
                                validate_image_upload(item.name, payload, max_bytes=MAX_IMAGE_BYTES)
                                total_upload_bytes += len(payload)
                                if total_upload_bytes > 200 * 1024 * 1024:
                                    raise ValueError("Combined multi-view upload exceeds the 200 MiB session limit.")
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
                            if has_feature(entitlement, Feature.MULTIVIEW_EXPORT):
                                require_feature(entitlement, Feature.MULTIVIEW_EXPORT)
                                st.download_button(
                                    "Download multi-view reconstruction package",
                                    package.getvalue(),
                                    "lumen-multiview-reconstruction.zip",
                                    "application/zip",
                                    type="primary",
                                )
                            else:
                                st.info("🔒 Project upgrade: download the multi-view reconstruction package. Free access includes reconstruction and on-screen results.")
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

    upload = st.file_uploader("Upload a source photograph or drawing", type=["png", "jpg", "jpeg", "bmp", "tif", "tiff"])
    if upload is None:
        st.info("Upload one image to extract visible 2D outlines and generate SVG and OpenSCAD files.")
        st.warning("A single image cannot reveal hidden geometry or establish metric scale without a known reference.")
        return

    try:
        source_payload = upload.getvalue()
        validate_image_upload(upload.name, source_payload, max_bytes=MAX_IMAGE_BYTES)
    except ValueError as exc:
        st.error(f"Upload rejected by security validation: {exc}")
        return
    st.image(source_payload, caption="Original source image", use_container_width=True)

    with st.expander("Optional single-image AI 3D preview"):
        st.write("This uses a separately installed Stable Fast 3D backend to infer a plausible visual mesh from one image. Hidden surfaces and absolute dimensions are model-inferred, not measured.")
        sf3d_repo = os.environ.get("LUMENCAD_SF3D_REPO", "").strip()
        sf3d_python = os.environ.get("LUMENCAD_SF3D_PYTHON", "").strip() or None
        if not sf3d_repo:
            st.info("Single-image 3D inference is disabled until the hosting environment sets LUMENCAD_SF3D_REPO to an operator-managed backend directory.")
        if not has_feature(entitlement, Feature.SINGLE_IMAGE_3D):
            st.info("🔒 Studio upgrade: unlock single-image AI 3D inference, subject to backend availability.")
        if st.button("Generate single-image 3D preview", disabled=(not sf3d_repo or not has_feature(entitlement, Feature.SINGLE_IMAGE_3D))):
            require_feature(entitlement, Feature.SINGLE_IMAGE_3D)
            try:
                with tempfile.TemporaryDirectory(prefix="lumen-single-view-") as tmp:
                    root = Path(tmp)
                    suffix = Path(upload.name).suffix.lower()
                    source = root / ("source" + suffix)
                    payload = upload.getvalue()
                    validate_image_upload(upload.name, payload, max_bytes=MAX_IMAGE_BYTES)
                    source.write_bytes(payload)
                    result = run_single_image_3d(
                        source, root / "output", sf3d_repo, python_executable=sf3d_python
                    )
                    mesh_path = root / "output" / result["backend_output"]
                    st.success("Single-image visual mesh generated.")
                    st.json({key: value for key, value in result.items() if key not in {"command", "stdout_tail"}})
                    st.download_button("Download inferred GLB mesh", mesh_path.read_bytes(), "lumen-single-image-inferred.glb", "model/gltf-binary")
            except Exception as exc:
                st.error(f"Single-image 3D inference failed: {exc}")
                st.info("Check the operator-managed Stable Fast 3D backend path, model weights, and compatible PyTorch environment.")
    if st.button("Reconstruct profile", type="primary"):
        if low >= high:
            st.error("Canny high threshold must be greater than the low threshold.")
            return
        with tempfile.TemporaryDirectory(prefix="lumencad-") as tmp:
            root = Path(tmp)
            suffix = Path(upload.name).suffix.lower()
            source = root / ("source" + suffix)
            payload = upload.getvalue()
            try:
                validate_image_upload(upload.name, payload)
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
            if has_feature(entitlement, Feature.SVG_EXPORT):
                require_feature(entitlement, Feature.SVG_EXPORT)
                st.download_button("Download SVG profile", (output / "profile.svg").read_bytes(), "profile.svg", "image/svg+xml")
            else:
                st.info("🔒 Project upgrade: download the editable SVG profile.")
            if has_feature(entitlement, Feature.OPENSCAD_EXPORT):
                require_feature(entitlement, Feature.OPENSCAD_EXPORT)
                st.download_button("Download OpenSCAD model", (output / "profile.scad").read_bytes(), "profile.scad", "text/plain")
                st.download_button("Download provenance manifest", (output / "manifest.json").read_bytes(), "manifest.json", "application/json")
            else:
                st.info("🔒 Project upgrade: unlock OpenSCAD, provenance manifest, and complete project downloads.")
            if has_feature(entitlement, Feature.OPENSCAD_EXPORT):
                require_feature(entitlement, Feature.OPENSCAD_EXPORT)
                package = io.BytesIO()
                with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                    for filename in ("profile.svg", "profile.scad", "profile_preview.png", "manifest.json"):
                        archive.write(output / filename, arcname=filename)
                    archive.write(source, arcname=f"source/source_image{source.suffix.lower()}")
                st.download_button(
                    "Download complete CAD package",
                    package.getvalue(),
                    "lumencad-project.zip",
                    "application/zip",
                    type="primary",
                )
            else:
                st.info("🔒 Complete CAD packages are available on the Project plan and above. Your free preview remains visible above.")
            st.warning("This is a 2D outline extruded to a user-selected depth. It is not automatic recovery of hidden 3D geometry, editable feature recognition, dimensional inspection, or manufacturing qualification.")


if __name__ == "__main__":
    main()
