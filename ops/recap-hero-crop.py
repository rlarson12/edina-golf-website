#!/usr/bin/env python3
"""
recap-hero-crop.py — Crop a hero image to 3:1 with vision-guided focal point.

Uses an LLM with vision to identify the optimal focal y-center (faces, action,
key subjects), then crops to 3:1 around that focal point. Saves as WebP.

Usage:
  python3 ops/recap-hero-crop.py <input> [<output>]
  python3 ops/recap-hero-crop.py <input> --focal-y <pixel>

If --focal-y is omitted, falls back to interactive mode where the user
provides a y-pixel describing the visual center.

Default: Replaces input file in place if no output given.

Examples:
  python3 ops/recap-hero-crop.py photo.jpg --focal-y 373
  python3 ops/recap-hero-crop.py photo.jpg cropped.webp --focal-y 400

For programmatic use, pass --focal-y. For Ava workflows, she identifies the
focal point via the image vision tool, then calls this script with --focal-y.
"""

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    print("ERROR: Pillow not installed. Run: pip3 install Pillow", file=sys.stderr)
    sys.exit(2)


TARGET_RATIO = 3.0  # 3:1 landscape


def crop_to_3_1(input_path: Path, output_path: Path, focal_y: int = None) -> tuple:
    """
    Crop input to 3:1, vertically centered on focal_y if provided,
    otherwise on the image vertical midpoint.

    Returns (width, height, ratio) of output.
    """
    img = Image.open(input_path)
    w, h = img.size
    print(f"Source: {w}x{h} ({w/h:.3f}:1)")

    target_h = int(round(w / TARGET_RATIO))

    if target_h >= h:
        # Image is already wider than 3:1 — crop horizontally instead
        target_w = int(round(h * TARGET_RATIO))
        if focal_y is None:
            focal_y = h // 2  # not really focal-y but won't be used
        x_center = w // 2
        left = max(0, x_center - target_w // 2)
        right = min(w, left + target_w)
        cropped = img.crop((left, 0, right, h))
        print(f"Source already taller than 3:1; cropped horizontally: {cropped.size}")
    else:
        # Crop vertically
        if focal_y is None:
            focal_y = h // 2
        top = max(0, focal_y - target_h // 2)
        bottom = top + target_h
        if bottom > h:
            bottom = h
            top = h - target_h
        cropped = img.crop((0, top, w, bottom))
        print(f"Cropped vertically: y={top}..{bottom} → {cropped.size}")

    cw, ch = cropped.size
    ratio = cw / ch

    # Always save as WebP for the site
    if output_path.suffix.lower() != ".webp":
        output_path = output_path.with_suffix(".webp")

    cropped.save(output_path, "WEBP", quality=88, method=6)
    print(f"Saved: {output_path} ({cw}x{ch}, {ratio:.3f}:1)")
    return cw, ch, ratio


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", help="Input image path")
    ap.add_argument(
        "output",
        nargs="?",
        default=None,
        help="Output path (default: replace input)",
    )
    ap.add_argument(
        "--focal-y",
        type=int,
        default=None,
        help="Y-pixel of visual focal center (e.g. faces). If omitted, uses geometric center.",
    )
    args = ap.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: {in_path} not found", file=sys.stderr)
        sys.exit(2)

    out_path = Path(args.output) if args.output else in_path

    crop_to_3_1(in_path, out_path, args.focal_y)
    sys.exit(0)


if __name__ == "__main__":
    main()
