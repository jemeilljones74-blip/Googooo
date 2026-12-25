from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from .pipeline import PipelineConfig, run_pipeline
from .single_image import run_single_image_3d
from .depth import run_depth_estimation
from .pointcloud import backproject_depth_to_ply
from .segmentation import run_sam2_segmentation
from .mesh_validation import validate_triangle_mesh
from .stl_export import export_stl_from_scad
from .profile_repair import join_open_contours, validate_repaired_profile
from .calibration_uncertainty import propagate_scale_uncertainty, propagate_dimension_uncertainty, evaluate_tolerance
from .step_export import export_mesh_to_step
from .geometry_analysis import analyze_mesh_geometry
from .deviation_analysis import compare_registered_point_clouds
from .sonar import analyze_pulse_echo, build_c_scan, export_c_scan_point_cloud
from .registration import register_corresponding_points
from .cloud_fusion import fuse_registered_clouds
from .qualification import evaluate_manufacturing_qualification
from .multiview import run_multiview_reconstruction


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lumencad",
        description="Convert image outlines to SVG/SCAD and optionally infer 3D geometry."
    )
    parser.add_argument("image", nargs="?", help="Input image path (not required for sonar, registration, or fusion-only operations)")
    parser.add_argument("--out-dir", default="lumencad-output", help="Output directory")
    parser.add_argument("--extrusion", type=float, default=5.0, help="User-selected extrusion depth in mm")
    parser.add_argument("--reference-pixels", type=float, help="Pixel span of a known reference length")
    parser.add_argument("--reference-mm", type=float, help="Known reference length in millimeters")
    parser.add_argument("--canny-low", type=int, default=60)
    parser.add_argument("--canny-high", type=int, default=160)
    parser.add_argument("--min-area", type=float, default=100.0)
    parser.add_argument("--simplify", type=float, default=1.5)
    parser.add_argument("--export-stl", action="store_true",
                        help="Render SCAD to STL and reopen/verify the generated mesh")
    parser.add_argument("--openscad-executable", help="Optional explicit OpenSCAD executable path")
    parser.add_argument("--join-segments", help="JSON file containing an array of open 2D polyline arrays")
    parser.add_argument("--join-tolerance", type=float, default=2.0, help="Maximum endpoint gap to repair in source pixel units")
    parser.add_argument("--reference-uncertainty-mm", type=float, default=0.0)
    parser.add_argument("--pixel-uncertainty-px", type=float, default=0.0)
    parser.add_argument("--uncertainty-coverage-factor", type=float, default=2.0)
    parser.add_argument("--nominal-mm", type=float)
    parser.add_argument("--measured-mm", type=float)
    parser.add_argument("--measured-pixels", type=float, help="Pixel span corresponding to the measured dimension for uncertainty propagation")
    parser.add_argument("--measured-pixel-uncertainty-px", type=float, default=0.0, help="Standard uncertainty of the target feature pixel-span measurement")
    parser.add_argument("--tolerance-mm", type=float)
    parser.add_argument("--single-image-3d", action="store_true",
                        help="Run optional Stable Fast 3D single-image mesh backend")
    parser.add_argument("--sf3d-repo", help="Path to a separately installed stable-fast-3d repository")
    parser.add_argument("--estimate-depth", action="store_true",
                        help="Estimate relative monocular depth using Depth Anything V2")
    parser.add_argument("--depth-model", default="depth-anything/Depth-Anything-V2-Small-hf",
                        help="Hugging Face depth model ID")
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"])
    parser.add_argument("--backproject-depth", action="store_true",
                        help="Back-project a depth .npy file into a PLY point cloud")
    parser.add_argument("--depth-file", help="Depth .npy file; defaults to output/depth/depth_relative.npy")
    parser.add_argument("--fx", type=float, help="Camera focal length fx in pixels, required for back-projection")
    parser.add_argument("--fy", type=float, help="Camera focal length fy in pixels; defaults to fx")
    parser.add_argument("--cx", type=float, help="Camera principal point x in pixels; defaults to image center")
    parser.add_argument("--cy", type=float, help="Camera principal point y in pixels; defaults to image center")
    parser.add_argument("--mask", help="Optional foreground mask image")
    parser.add_argument("--point-stride", type=int, default=2, help="Pixel sampling stride for point cloud")
    parser.add_argument("--segment", action="store_true", help="Generate SAM2 segmentation mask candidates")
    parser.add_argument("--sam2-checkpoint", help="Path to locally installed SAM2 checkpoint")
    parser.add_argument("--sam2-config", help="SAM2 model config name/path from the official SAM2 installation")
    parser.add_argument("--sam2-points-per-side", type=int, default=32)
    parser.add_argument("--validate-mesh", action="store_true", help="Validate topology and bounds of an existing mesh")
    parser.add_argument("--mesh-file", help="Path to existing GLB, OBJ, STL or other Open3D-readable mesh")
    parser.add_argument("--export-step", action="store_true", help="Export a mesh as a faceted STEP B-rep using FreeCAD")
    parser.add_argument("--step-mesh", help="Input mesh path for STEP export; defaults to --mesh-file")
    parser.add_argument("--freecad-cmd", help="Path to FreeCADCmd/freecadcmd executable")
    parser.add_argument("--step-tolerance", type=float, default=0.1, help="Mesh-to-B-rep tolerance in source model units")
    parser.add_argument("--analyze-geometry", action="store_true", help="Measure mesh principal dimensions and candidate planar regions")
    parser.add_argument("--geometry-plane-distance", type=float, default=0.01, help="RANSAC plane threshold in mesh coordinate units")
    parser.add_argument("--compare-clouds", action="store_true", help="Register and compare two existing point clouds")
    parser.add_argument("--register-correspondences", action="store_true", help="Rigidly register explicitly paired 3D control points")
    parser.add_argument("--correspondence-file", help="JSON file containing coordinate_units and paired source/reference XYZ points")
    parser.add_argument("--registration-cloud-csv", help="Optional source XYZ CSV to register (overrides source_cloud_csv in JSON)")
    parser.add_argument("--fuse-registered-clouds", action="store_true", help="Concatenate clouds already registered into one common coordinate frame")
    parser.add_argument("--fusion-manifest", help="JSON manifest listing registered XYZ CSV clouds, shared units, and coordinate frame ID")
    parser.add_argument("--source-cloud", help="Source PLY point cloud")
    parser.add_argument("--reference-cloud", help="Reference PLY point cloud")
    parser.add_argument("--coordinate-units", choices=["mm", "cm", "m", "in", "ft"], help="Explicit shared coordinate units for point-cloud comparison")
    parser.add_argument("--icp-distance", type=float, default=10.0, help="ICP maximum correspondence distance in declared coordinate units")
    parser.add_argument("--project-tolerance", type=float, help="Optional project-supplied comparison tolerance in declared coordinate units")
    parser.add_argument("--comparison-voxel-size", type=float, help="Optional point-cloud downsampling size in declared coordinate units")
    parser.add_argument("--analyze-sonar", action="store_true", help="Screen a recorded NumPy pulse-echo A-scan for a candidate arrival")
    parser.add_argument("--sonar-waveform", help="Recorded one-dimensional A-scan .npy file")
    parser.add_argument("--sonar-sample-rate", type=float, help="A-scan sample rate in Hz")
    parser.add_argument("--sonar-velocity", type=float, help="Calibrated material sound velocity in m/s")
    parser.add_argument("--sonar-coupling-delay", type=float, default=0.0, help="Calibrated coupling delay in seconds")
    parser.add_argument("--sonar-blanking-time", type=float, default=0.0, help="Initial signal blanking time in seconds")
    parser.add_argument("--sonar-threshold", type=float, default=0.2, help="Candidate echo threshold as fraction of global peak")
    parser.add_argument("--build-cscan", action="store_true", help="Build a coordinate-tagged C-scan map from a JSON A-scan manifest")
    parser.add_argument("--sonar-scan-manifest", help="JSON manifest listing A-scan files and measured x/y probe positions")
    parser.add_argument("--export-sonar-point-cloud", action="store_true", help="Export measured C-scan candidate positions as an ASCII PLY point cloud")
    parser.add_argument("--sonar-cscan-report", help="Existing c_scan_report.json; defaults to the report generated by --build-cscan")
    parser.add_argument("--qualify-manifest", help="Evidence dossier JSON to screen for independent manufacturing-release review")
    parser.add_argument("--multiview-dir", help="Folder of overlapping photos for COLMAP multi-view reconstruction")
    parser.add_argument("--colmap-executable", default="colmap", help="COLMAP executable path or command name")
    parser.add_argument("--colmap-camera-model", default="OPENCV", help="COLMAP camera model, e.g. OPENCV or PINHOLE")
    parser.add_argument("--scale-reference", help="Description of an independently measured scale reference included in the capture")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    data_operations = (args.analyze_sonar or args.build_cscan or args.export_sonar_point_cloud
                       or args.register_correspondences or args.fuse_registered_clouds or args.qualify_manifest or args.multiview_dir or args.join_segments)
    data_only = data_operations and args.image is None
    image_operations = any((
        args.export_stl, args.single_image_3d, args.export_step,
        args.analyze_geometry, args.compare_clouds, args.validate_mesh,
        args.segment, args.estimate_depth, args.backproject_depth,
    ))
    if args.image is None and (not data_operations or image_operations):
        raise SystemExit("An input image is required unless running sonar-only analysis.")
    out = Path(args.out_dir).expanduser().resolve()
    if data_only:
        result = {"outputs": []}
    else:
        cfg = PipelineConfig(
            canny_low=args.canny_low,
            canny_high=args.canny_high,
            min_contour_area_px=args.min_area,
            simplify_epsilon_px=args.simplify,
            extrusion_mm=args.extrusion,
            reference_pixels=args.reference_pixels,
            reference_mm=args.reference_mm,
        )
        result = run_pipeline(args.image, args.out_dir, cfg)

    if args.export_stl:
        result["stl_export"] = export_stl_from_scad(
            out / "profile.scad", out / "profile.stl",
            openscad_executable=args.openscad_executable,
        )
        result["outputs"].extend(["profile.stl", "profile.verification.json"])

    if args.join_segments:
        segment_file = Path(args.join_segments).expanduser().resolve()
        raw_segments = json.loads(segment_file.read_text(encoding="utf-8"))
        if not isinstance(raw_segments, list):
            raise SystemExit("--join-segments JSON must contain an array of polylines.")
        joined = join_open_contours(raw_segments, tolerance_px=args.join_tolerance)
        repair_dir = out / "contour_repair"
        repair_dir.mkdir(parents=True, exist_ok=True)
        repair_payload = {
            "input_segment_count": len(raw_segments),
            "output_chain_count": len(joined),
            "join_tolerance_px": args.join_tolerance,
            "chains": [item.tolist() for item in joined],
            "profile_validation": [validate_repaired_profile(item) for item in joined],
            "warning": "Gap snapping is a geometric edit; inspect every repaired contour before use.",
        }
        (repair_dir / "contour_repair.json").write_text(json.dumps(repair_payload, indent=2), encoding="utf-8")
        result["contour_repair"] = repair_payload
        result["outputs"].append("contour_repair/contour_repair.json")

    if args.reference_pixels is not None and args.reference_mm is not None:
        uncertainty = propagate_scale_uncertainty(
            args.reference_mm, args.reference_pixels,
            args.reference_uncertainty_mm, args.pixel_uncertainty_px,
            args.uncertainty_coverage_factor,
        )
        result["calibration_uncertainty"] = uncertainty
        if args.nominal_mm is not None or args.measured_mm is not None or args.tolerance_mm is not None:
            if None in (args.nominal_mm, args.measured_mm, args.measured_pixels, args.tolerance_mm):
                raise SystemExit("Tolerance evaluation requires --nominal-mm, --measured-mm, and --tolerance-mm.")
            dimension_u = propagate_dimension_uncertainty(
                uncertainty, args.measured_pixels, args.measured_pixel_uncertainty_px,
            )
            result["dimension_uncertainty"] = dimension_u
            result["tolerance_evaluation"] = evaluate_tolerance(
                args.measured_mm, args.nominal_mm, args.tolerance_mm,
                dimension_u["expanded_dimension_uncertainty_mm"],
            )

    if args.single_image_3d:
        if not args.sf3d_repo:
            raise SystemExit("--single-image-3d requires --sf3d-repo pointing to an installed SF3D repository.")
        result["single_image_3d"] = run_single_image_3d(args.image, args.out_dir, args.sf3d_repo)
        result["outputs"].append(result["single_image_3d"]["backend_output"])

    if args.export_step:
        mesh_for_step = args.step_mesh or args.mesh_file
        if not mesh_for_step:
            raise SystemExit("--export-step requires --step-mesh or --mesh-file.")
        step_path = out / "mesh.step"
        result["step_export"] = export_mesh_to_step(
            mesh_for_step, step_path, freecad_cmd=args.freecad_cmd,
            tolerance=args.step_tolerance,
        )
        result["outputs"].append("mesh.step")

    if args.analyze_geometry:
        geometry_mesh = args.mesh_file or args.step_mesh
        if not geometry_mesh:
            raise SystemExit("--analyze-geometry requires --mesh-file or --step-mesh.")
        result["geometry_analysis"] = analyze_mesh_geometry(
            geometry_mesh, out / "geometry_analysis",
            plane_distance=args.geometry_plane_distance,
        )
        result["outputs"].append("geometry_analysis/geometry_analysis.json")

    if args.compare_clouds:
        if not args.source_cloud or not args.reference_cloud or not args.coordinate_units:
            raise SystemExit("--compare-clouds requires --source-cloud, --reference-cloud, and --coordinate-units.")
        result["deviation_analysis"] = compare_registered_point_clouds(
            args.source_cloud, args.reference_cloud, out / "deviation_analysis",
            max_correspondence_distance=args.icp_distance,
            coordinate_units=args.coordinate_units,
            project_tolerance=args.project_tolerance,
            voxel_size=args.comparison_voxel_size,
        )
        result["outputs"].append("deviation_analysis/deviation_report.json")


    if args.register_correspondences:
        if not args.correspondence_file:
            raise SystemExit("--register-correspondences requires --correspondence-file.")
        registration = register_corresponding_points(
            args.correspondence_file, out / "registration",
            source_cloud_csv=args.registration_cloud_csv,
        )
        result["registration"] = registration
        result["outputs"].extend("registration/" + name for name in registration["outputs"])

    if args.fuse_registered_clouds:
        if not args.fusion_manifest:
            raise SystemExit("--fuse-registered-clouds requires --fusion-manifest.")
        fusion = fuse_registered_clouds(args.fusion_manifest, out / "cloud_fusion")
        result["cloud_fusion"] = fusion
        result["outputs"].extend("cloud_fusion/" + name for name in fusion["outputs"])

    if args.qualify_manifest:
        result["manufacturing_qualification"] = evaluate_manufacturing_qualification(
            args.qualify_manifest, out / "manufacturing_qualification"
        )
        result["outputs"].append("manufacturing_qualification/manufacturing_qualification_report.json")

    if args.multiview_dir:
        reconstruction = run_multiview_reconstruction(
            args.multiview_dir, out / "multiview",
            colmap_executable=args.colmap_executable,
            camera_model=args.colmap_camera_model,
            scale_reference=args.scale_reference,
        )
        result["multiview_reconstruction"] = reconstruction
        result["outputs"].append("multiview/" + reconstruction["dense_point_cloud"])

    if args.build_cscan:
        if not args.sonar_scan_manifest or args.sonar_sample_rate is None or args.sonar_velocity is None:
            raise SystemExit("--build-cscan requires --sonar-scan-manifest, --sonar-sample-rate, and --sonar-velocity.")
        result["c_scan"] = build_c_scan(
            args.sonar_scan_manifest, out / "sonar_c_scan",
            sample_rate_hz=args.sonar_sample_rate,
            sound_velocity_m_s=args.sonar_velocity,
            coupling_delay_s=args.sonar_coupling_delay,
            blanking_time_s=args.sonar_blanking_time,
            threshold_fraction=args.sonar_threshold,
        )
        result["outputs"].extend(["sonar_c_scan/c_scan_points.csv", "sonar_c_scan/c_scan_report.json"])

    if args.analyze_sonar:
        if not args.sonar_waveform or args.sonar_sample_rate is None or args.sonar_velocity is None:
            raise SystemExit("--analyze-sonar requires --sonar-waveform, --sonar-sample-rate, and --sonar-velocity.")
        result["sonar_analysis"] = analyze_pulse_echo(
            args.sonar_waveform, out / "sonar_analysis",
            sample_rate_hz=args.sonar_sample_rate,
            sound_velocity_m_s=args.sonar_velocity,
            coupling_delay_s=args.sonar_coupling_delay,
            blanking_time_s=args.sonar_blanking_time,
            threshold_fraction=args.sonar_threshold,
        )
        result["outputs"].append("sonar_analysis/acoustic_echo_report.json")

    if args.validate_mesh:
        if not args.mesh_file:
            raise SystemExit("--validate-mesh requires --mesh-file.")
        result["mesh_validation"] = validate_triangle_mesh(args.mesh_file, out / "mesh_validation")
        result["outputs"].append("mesh_validation/mesh_validation.json")

    if args.segment:
        if not args.sam2_checkpoint or not args.sam2_config:
            raise SystemExit("--segment requires --sam2-checkpoint and --sam2-config.")
        segmentation = run_sam2_segmentation(
            args.image, out / "segmentation", args.sam2_checkpoint,
            args.sam2_config, device=args.device,
            points_per_side=args.sam2_points_per_side,
        )
        result["segmentation"] = segmentation
        result["outputs"].append("segmentation/segmentation_manifest.json")
        result["outputs"].extend(
            "segmentation/" + candidate["file"] for candidate in segmentation["candidates"]
        )

    if args.estimate_depth:
        depth_result = run_depth_estimation(
            args.image, out / "depth", model_id=args.depth_model, device=args.device
        )
        result["depth_estimation"] = depth_result
        result["outputs"].extend([f"depth/{name}" for name in depth_result["outputs"]])
        result["outputs"].append("depth/depth_manifest.json")

    if args.backproject_depth:
        if args.fx is None:
            raise SystemExit("--backproject-depth requires --fx (camera focal length in pixels).")
        depth_path = Path(args.depth_file).expanduser() if args.depth_file else out / "depth" / "depth_relative.npy"
        cloud_result = backproject_depth_to_ply(
            args.image, depth_path, out / "point_cloud",
            fx=args.fx, fy=args.fy, cx=args.cx, cy=args.cy,
            mask_path=args.mask, stride=args.point_stride
        )
        result["point_cloud"] = cloud_result
        result["outputs"].extend([
            "point_cloud/depth_point_cloud.ply",
            "point_cloud/point_cloud_manifest.json",
        ])

    out.mkdir(parents=True, exist_ok=True)
    (out / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
