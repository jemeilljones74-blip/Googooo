from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from .pipeline import PipelineConfig, run_pipeline
from .single_image import run_single_image_3d\nfrom .depth import run_depth_estimation\nfrom .pointcloud import backproject_depth_to_ply


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lumencad",
        description="Convert image outlines to SVG/SCAD and optionally infer a 3D mesh from one image."
    )
    parser.add_argument("image", help="Input image path")
    parser.add_argument("--out-dir", default="lumencad-output", help="Output directory")
    parser.add_argument("--extrusion", type=float, default=5.0, help="User-selected extrusion depth in mm")
    parser.add_argument("--reference-pixels", type=float, help="Pixel span of a known reference length")
    parser.add_argument("--reference-mm", type=float, help="Known reference length in millimeters")
    parser.add_argument("--canny-low", type=int, default=60)
    parser.add_argument("--canny-high", type=int, default=160)
    parser.add_argument("--min-area", type=float, default=100.0)
    parser.add_argument("--simplify", type=float, default=1.5)
    parser.add_argument("--export-stl", action="store_true",
                        help="Render the generated SCAD to STL using the OpenSCAD CLI")
    parser.add_argument("--single-image-3d", action="store_true",
                        help="Run the optional Stable Fast 3D single-image mesh backend")
    parser.add_argument("--sf3d-repo", help="Path to a separately installed stable-fast-3d repository")\n    parser.add_argument("--estimate-depth", action="store_true", help="Estimate relative monocular depth using Depth Anything V2")\n    parser.add_argument("--depth-model", default="depth-anything/Depth-Anything-V2-Small-hf", help="Hugging Face depth model ID")\n    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"], help="Depth model inference device")\n    parser.add_argument("--backproject-depth", action="store_true", help="Back-project an existing depth .npy file into a PLY point cloud")\n    parser.add_argument("--depth-file", help="Depth .npy file; defaults to output/depth/depth_relative.npy")\n    parser.add_argument("--fx", type=float, help="Camera focal length fx in pixels, required for back-projection")\n    parser.add_argument("--fy", type=float, help="Camera focal length fy in pixels; defaults to fx")\n    parser.add_argument("--cx", type=float, help="Camera principal point x in pixels; defaults to image center")\n    parser.add_argument("--cy", type=float, help="Camera principal point y in pixels; defaults to image center")\n    parser.add_argument("--mask", help="Optional foreground mask image")\n    parser.add_argument("--point-stride", type=int, default=2, help="Pixel sampling stride for point cloud")
    return parser


def main() -> None:
    args = build_parser().parse_args()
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
        openscad = shutil.which("openscad")
        if not openscad:
            raise SystemExit("--export-stl requires OpenSCAD installed and available on PATH.")
        out = Path(args.out_dir).expanduser().resolve()
        stl = out / "profile.stl"
        completed = subprocess.run(
            [openscad, "-o", str(stl), str(out / "profile.scad")],
            cwd=out, capture_output=True, text=True, check=False
        )
        if completed.returncode != 0 or not stl.is_file() or stl.stat().st_size == 0:
            raise SystemExit("OpenSCAD STL export failed:\\n" + completed.stderr[-4000:])
        result["outputs"].append("profile.stl")
        result["stl_export"] = "success"
    if args.single_image_3d:
        if not args.sf3d_repo:
            raise SystemExit("--single-image-3d requires --sf3d-repo pointing to an installed SF3D repository.")
        result["single_image_3d"] = run_single_image_3d(args.image, args.out_dir, args.sf3d_repo)
        result["outputs"].append(result["single_image_3d"]["backend_output"])
    (Path(args.out_dir).expanduser().resolve() / "manifest.json").write_text(
        json.dumps(result, indent=2), encoding="utf-8"
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
