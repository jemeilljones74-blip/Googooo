from __future__ import annotations

import io
import tempfile
import zipfile
from pathlib import Path

import streamlit as st

from lumencad.pipeline import PipelineConfig, run_pipeline


def main() -> None:
    st.set_page_config(page_title="LUMEN CAD", page_icon="📐", layout="wide")
    st.title("LUMEN CAD")
    st.caption("Image-to-profile CAD workspace • review all inferred geometry before use")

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

    st.image(upload, caption="Original source image", use_container_width=True)
    if st.button("Reconstruct profile", type="primary"):
        if low >= high:
            st.error("Canny high threshold must be greater than the low threshold.")
            return
        with tempfile.TemporaryDirectory(prefix="lumencad-") as tmp:
            root = Path(tmp)
            suffix = Path(upload.name).suffix.lower()
            source = root / ("source" + suffix)
            source.write_bytes(upload.getvalue())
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

            st.success(f"Generated {manifest['contour_count']} candidate contours.")
            st.write("Scale status:", manifest["calibration"]["status"])
            st.image(str(output / "profile_preview.png"), caption="Detected contours overlaid on the source image — inspect for missed or false edges.", use_container_width=True)
            st.caption("Generated vector profile is available as an SVG download; inspect it before using the extrusion script.")
            st.download_button("Download SVG profile", (output / "profile.svg").read_bytes(), "profile.svg", "image/svg+xml")
            st.download_button("Download OpenSCAD model", (output / "profile.scad").read_bytes(), "profile.scad", "text/plain")
            st.download_button("Download provenance manifest", (output / "manifest.json").read_bytes(), "manifest.json", "application/json")
            package = io.BytesIO()
            with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                for filename in ("profile.svg", "profile.scad", "profile_preview.png", "manifest.json"):
                    archive.write(output / filename, arcname=filename)
            st.download_button(
                "Download complete CAD package",
                package.getvalue(),
                "lumencad-project.zip",
                "application/zip",
                type="primary",
            )
            st.warning("This is a 2D outline extruded to a user-selected depth. It is not automatic recovery of hidden 3D geometry, editable feature recognition, dimensional inspection, or manufacturing qualification.")


if __name__ == "__main__":
    main()
