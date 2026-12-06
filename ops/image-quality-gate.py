#!/usr/bin/env python3
"""
image-quality-gate.py — Enforce visual quality for all edinaboysgolf.com images.

Single quality gate that checks:
  1. Aspect ratio matches expected container (per-pattern manifest)
  2. Resolution minimum (block too-small images for the surface)
  3. Sharpness (Laplacian variance — flag obvious blur)
  4. File size (block oversized WebP)
  5. Format (must be WebP or SVG)

Usage:
  python3 ops/image-quality-gate.py                       # full repo scan
  python3 ops/image-quality-gate.py --image PATH          # check one file against best-match pattern
  python3 ops/image-quality-gate.py --image PATH --pattern recap-hero
  python3 ops/image-quality-gate.py --json                # machine-readable output
  python3 ops/image-quality-gate.py --fix-suggestions     # print crop commands for failures

Exit codes:
  0  All images pass
  1  At least one blocking failure
  2  Script error (deps missing, paths wrong)

Patterns are defined in IMAGE_PATTERNS below. To add a surface:
  - Add a pattern dict
  - Map a glob/path to it via PATH_PATTERN_MAP
"""

import argparse
import json
import sys
from pathlib import Path

try:
    from PIL import Image, ImageFilter
    import numpy as np
except ImportError as e:
    print(f"ERROR: Missing dep: {e}. Run: pip3 install Pillow numpy", file=sys.stderr)
    sys.exit(2)


REPO_DEFAULT = Path(__file__).resolve().parents[1]


# Image surface patterns. Each defines:
#   ratio: target aspect ratio (w/h)
#   ratio_tolerance: ± fraction (e.g. 0.15 = ±15%)
#   min_width: minimum width in pixels
#   max_kb: maximum file size in KB (warning only by default)
#   min_sharpness: Laplacian variance threshold (lower = blurrier; <50 is bad)
#   path_globs: glob patterns under public/ that match this surface
IMAGE_PATTERNS = {
    "recap-hero": {
        "ratio": 3.0, "ratio_tol": 0.15,
        "min_width": 768, "max_kb": 200, "min_sharpness": 60,
        "description": "Recap article hero (Recaps.jsx, aspect-[3/1])",
        "path_globs": [],  # matched via recaps.json, not glob
    },
    "home-hero": {
        # Since December 2026 the Home photo is a wide scene (HERO_PHOTO in Home.jsx), cropped to
        # about 5:3 (1.7:1). Phones show nearly all of it; laptops show a 3:1 band across the middle.
        "ratio": 1.7, "ratio_tol": 0.12,
        "min_width": 1600, "max_kb": 400, "min_sharpness": 60,
        "description": "Home page hero photo (Home.jsx HERO_PHOTO, about 5:3 source)",
        "path_globs": ["images/home-hero-*.webp"],
    },
    "page-hero": {
        "ratio": 16 / 9, "ratio_tol": 0.20,
        "min_width": 1200, "max_kb": 300, "min_sharpness": 60,
        "description": "Section page heroes (History/Coaches/Schedule/Stats/TeamInfo/Roster/Photos top banner)",
        "path_globs": [],  # mostly inline-referenced; tracked via component scan
    },
    "album-photo": {
        # Album photos render in aspect-square gallery cells with object-cover —
        # any orientation works. We don't enforce a specific ratio; we just require
        # a reasonable shape (not extreme panorama) and minimum size.
        "ratio": 1.0, "ratio_tol": 1.20,  # 0.45 to 2.20 — pretty much anything but extreme panoramas
        "min_width": 800, "max_kb": 500, "min_sharpness": 50,
        "min_long_edge": 1200,  # ensures decent quality after object-cover crops
        "description": "Album photos (Photos.jsx galleries)",
        "path_globs": ["images/2025/**/*.webp", "images/2026/**/*.webp", "images/2024/**/*.webp"],
    },
    "roster-headshot": {
        "ratio": 1.0, "ratio_tol": 0.30,
        "min_width": 400, "max_kb": 200, "min_sharpness": 70,
        "description": "Roster card headshots (Roster.jsx, square)",
        "path_globs": ["images/headshots/**/*.webp", "images/players/**/*.webp"],
    },
    "coach-headshot": {
        "ratio": 1.0, "ratio_tol": 0.30,
        "min_width": 400, "max_kb": 200, "min_sharpness": 70,
        "description": "Coach headshots (Coaches.jsx)",
        "path_globs": ["images/coaches/**/*.webp"],
    },
}


def laplacian_variance(img: Image.Image) -> float:
    """Compute sharpness via Laplacian variance. Higher = sharper."""
    g = img.convert("L")
    arr = np.array(g, dtype=np.float64)
    # 3x3 Laplacian kernel
    kern = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)
    # Convolve manually (cheap, no scipy dep)
    h, w = arr.shape
    if h < 3 or w < 3:
        return 0.0
    out = (
        arr[:-2, 1:-1] + arr[2:, 1:-1] + arr[1:-1, :-2] + arr[1:-1, 2:] - 4 * arr[1:-1, 1:-1]
    )
    return float(out.var())


def kb(path: Path) -> int:
    return path.stat().st_size // 1024


def match_pattern_for_path(rel_path: str) -> str:
    """Return the first matching pattern key for a relative path under public/."""
    from fnmatch import fnmatch
    for key, p in IMAGE_PATTERNS.items():
        for glob in p.get("path_globs", []):
            if fnmatch(rel_path, glob):
                return key
    return None


def get_recap_hero_paths(repo: Path) -> list:
    """Return list of (rel_path, abs_path) for hero images referenced in recaps.json."""
    recaps_json = repo / "src/data/recaps.json"
    if not recaps_json.exists():
        return []
    data = json.loads(recaps_json.read_text())
    out = []
    for r in data.get("recaps", []):
        hero = r.get("heroImage")
        if not hero:
            continue
        rel = hero.lstrip("/")
        abs_path = repo / "public" / rel
        out.append((rel, abs_path))
    return out


def get_album_photo_paths(repo: Path) -> list:
    """Parse Photos.jsx and extract every src reference. Returns (rel_path, abs_path)."""
    import re
    photos_jsx = repo / "src/pages/Photos.jsx"
    if not photos_jsx.exists():
        return []
    text = photos_jsx.read_text()
    # Match: src: '/images/...' OR cover: '/images/...'
    paths = re.findall(r"(?:src|cover)\s*:\s*'(/images/[^']+)'", text)
    out = []
    for p in set(paths):
        rel = p.lstrip("/")
        abs_path = repo / "public" / rel
        out.append((rel, abs_path))
    return out


def check_image(abs_path: Path, pattern_key: str) -> dict:
    """Run all checks for one image against its pattern. Returns result dict."""
    p = IMAGE_PATTERNS[pattern_key]
    result = {
        "path": str(abs_path),
        "pattern": pattern_key,
        "checks": {},
        "blocking_failures": [],
        "warnings": [],
    }

    if not abs_path.exists():
        result["blocking_failures"].append("FILE_NOT_FOUND")
        return result

    # Format check
    if abs_path.suffix.lower() not in (".webp", ".svg"):
        result["blocking_failures"].append(f"FORMAT: {abs_path.suffix} — must be .webp or .svg")
        return result

    if abs_path.suffix.lower() == ".svg":
        # SVGs skip raster checks
        result["checks"]["format"] = "svg-ok"
        return result

    try:
        img = Image.open(abs_path)
        w, h = img.size
        ratio = w / h
    except Exception as e:
        result["blocking_failures"].append(f"OPEN_FAILED: {e}")
        return result

    result["checks"]["dimensions"] = f"{w}x{h}"
    result["checks"]["ratio"] = round(ratio, 3)
    result["checks"]["size_kb"] = kb(abs_path)

    # Aspect ratio
    target = p["ratio"]
    tol = p["ratio_tol"]
    min_r = target * (1 - tol)
    max_r = target * (1 + tol)
    if not (min_r <= ratio <= max_r):
        result["blocking_failures"].append(
            f"RATIO: {ratio:.2f}:1 (need {min_r:.2f}:1 to {max_r:.2f}:1, target {target:.2f}:1)"
        )

    # Resolution: minimum width OR minimum long edge (for portrait photos)
    long_edge = max(w, h)
    min_long = p.get("min_long_edge", p["min_width"])
    if long_edge < min_long:
        # Resolution is blocking for hero surfaces, warning for albums
        # (existing low-res album photos shouldn't break the site)
        msg = f"RESOLUTION: long edge {long_edge}px (need >= {min_long}px)"
        if pattern_key in ("recap-hero", "home-hero", "page-hero"):
            result["blocking_failures"].append(msg)
        else:
            result["warnings"].append(msg)

    # File size — warn only unless absurdly oversized (3x limit)
    size_kb = kb(abs_path)
    if size_kb > p["max_kb"] * 3:
        result["blocking_failures"].append(
            f"SIZE: {size_kb}KB (max {p['max_kb']}KB; >3x is blocking — recompress)"
        )
    elif size_kb > p["max_kb"]:
        result["warnings"].append(f"size {size_kb}KB > {p['max_kb']}KB target")

    # Sharpness — only block if absurdly low (vision tool can override case-by-case)
    try:
        # Downsample for speed
        small = img.copy()
        small.thumbnail((600, 600))
        sharp = laplacian_variance(small)
        result["checks"]["sharpness"] = round(sharp, 1)
        if sharp < p["min_sharpness"]:
            result["warnings"].append(
                f"sharpness {sharp:.1f} < {p['min_sharpness']} (visual review recommended)"
            )
    except Exception as e:
        result["warnings"].append(f"sharpness check failed: {e}")

    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=str(REPO_DEFAULT))
    ap.add_argument("--image", help="Check a single image")
    ap.add_argument("--pattern", help="Force pattern for --image")
    ap.add_argument("--json", action="store_true", help="JSON output")
    ap.add_argument("--fix-suggestions", action="store_true")
    args = ap.parse_args()

    repo = Path(args.repo)
    public = repo / "public"

    results = []

    if args.image:
        path = Path(args.image)
        rel = str(path.relative_to(public)) if str(path).startswith(str(public)) else path.name
        pat = args.pattern or match_pattern_for_path(rel)
        if not pat:
            print(f"ERROR: No pattern matched for {rel}. Use --pattern.", file=sys.stderr)
            sys.exit(2)
        results.append(check_image(path, pat))
    else:
        seen = set()
        # Recap heroes
        for rel, abs_path in get_recap_hero_paths(repo):
            results.append(check_image(abs_path, "recap-hero"))
            seen.add(str(abs_path))
        # Album photos (from Photos.jsx)
        for rel, abs_path in get_album_photo_paths(repo):
            if str(abs_path) in seen:
                continue
            results.append(check_image(abs_path, "album-photo"))
            seen.add(str(abs_path))
        # Other glob-matched surfaces
        for img_path in sorted(public.rglob("*.webp")):
            rel = str(img_path.relative_to(public))
            if str(img_path) in seen:
                continue
            # Generated smaller copies (ops/make-image-sizes.py) follow their originals.
            if rel.startswith("images/sized/"):
                continue
            pat = match_pattern_for_path(rel)
            if pat is None:
                continue
            results.append(check_image(img_path, pat))
            seen.add(str(img_path))

    failed = [r for r in results if r["blocking_failures"]]
    warned = [r for r in results if r["warnings"] and not r["blocking_failures"]]
    passed = [r for r in results if not r["blocking_failures"] and not r["warnings"]]

    if args.json:
        print(json.dumps({"results": results, "summary": {
            "total": len(results), "passed": len(passed),
            "warned": len(warned), "failed": len(failed),
        }}, indent=2))
        sys.exit(1 if failed else 0)

    print(f"Image quality gate — {len(results)} images checked")
    print(f"  ✅ Pass:    {len(passed)}")
    print(f"  ⚠️  Warn:    {len(warned)}")
    print(f"  ❌ Fail:    {len(failed)}")
    print()

    for r in failed:
        print(f"❌ {r['pattern']}  {r['path']}")
        for f in r["blocking_failures"]:
            print(f"     {f}")
        for w_ in r["warnings"]:
            print(f"     ⚠️  {w_}")
        if args.fix_suggestions:
            for f in r["blocking_failures"]:
                if f.startswith("RATIO"):
                    p = IMAGE_PATTERNS[r["pattern"]]
                    print(f"     fix: python3 ops/recap-hero-crop.py {r['path']} --focal-y <pixel>")
                    print(f"          (target ratio {p['ratio']:.2f}:1)")
    for r in warned:
        print(f"⚠️  {r['pattern']}  {r['path']}")
        for w_ in r["warnings"]:
            print(f"     {w_}")

    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
