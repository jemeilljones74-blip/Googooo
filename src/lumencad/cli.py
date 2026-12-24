from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path

from .pipeline import PipelineConfig, run_pipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lumencad",
        description="Trace visible image outlines into SVG and editable OpenSCAD extrusion."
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
        (out / "manifest.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
