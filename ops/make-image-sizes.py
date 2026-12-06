#!/usr/bin/env python3
"""
make-image-sizes.py: make smaller copies of site photos so phones load less.

Run this after adding or replacing photos under public/images:

    .venv/bin/python ops/make-image-sizes.py

What it does:
  - For every .webp under public/images that a page uses and that is wider than
    1000 px, writes a 640 px wide copy to public/images/sized/640/<same path>. Grids, cards and album covers
    use these.
  - For the photos listed in BANNERS (the home page photo and the whole photo inside each page),
    also writes a 1200 px wide copy to public/images/sized/1200/<same path>.
  - Writes src/data/imageSizes.json, the list the site reads to know which
    copies exist. A photo with no entry is simply served at full size.

The originals are never changed. Copies that are already up to date are skipped.
If you change which photo a page shows at full width, add it to BANNERS and run again.
"""

import json
import sys
from pathlib import Path
from urllib.parse import quote

try:
    from PIL import Image
except ImportError:
    print("ERROR: Pillow is missing. Run: bash ops/setup.sh", file=sys.stderr)
    sys.exit(2)

REPO = Path(__file__).resolve().parents[1]
IMAGES = REPO / "public" / "images"
SIZED = IMAGES / "sized"
MANIFEST = REPO / "src" / "data" / "imageSizes.json"

SMALL = 640
LARGE = 1200
MIN_WIDTH_TO_RESIZE = 1000

# Photos shown at the full content width of a page: the Home photo and the one
# whole photo inside each page (PagePhoto). The name is from when these were banners.
BANNERS = [
    "home-hero-dacotah-ridge-2026.webp",  # Home (HERO_PHOTO in Home.jsx)
    "2026/may-par3-over-water.webp",  # Schedule
    "banner-walking-water-dacotah-ridge-2026.webp",  # Roster
    "banner-putt-read-dacotah-ridge-2026.webp",  # Stats
    "coaches-banner-dacotah-ridge-2026.webp",  # Coaches
    "banner-studying-hole-dacotah-ridge-2026.webp",  # Support Team
    "2026/may-team-silhouette-tee.webp",  # Past Seasons
]


def make_copy(src: Path, dest: Path, width: int, quality: int) -> bool:
    """Write a resized copy. Returns True if a file was written."""
    if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime:
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = im.convert("RGB")
        height = round(im.height * width / im.width)
        im = im.resize((width, height), Image.LANCZOS)
        im.save(dest, "WEBP", quality=quality, method=6)
    return True


def site_text() -> str:
    """All page code and data, to tell which photos the site actually uses."""
    parts = [(REPO / "index.html").read_text(errors="ignore")]
    for f in (REPO / "src").rglob("*"):
        if f.suffix in (".js", ".jsx", ".json", ".css") and f != MANIFEST:
            parts.append(f.read_text(errors="ignore"))
    return "\n".join(parts)


def main() -> int:
    manifest = {}
    written = 0
    text = site_text()
    for src in sorted(IMAGES.rglob("*.webp")):
        if SIZED in src.parents:
            continue
        rel = src.relative_to(IMAGES).as_posix()
        # Skip photos no page uses: a copy would only add to the build size.
        if f"/images/{rel}" not in text and quote(f"/images/{rel}") not in text:
            continue
        with Image.open(src) as im:
            width = im.width
        sizes = []
        if width > MIN_WIDTH_TO_RESIZE:
            written += make_copy(src, SIZED / str(SMALL) / rel, SMALL, 72)
            sizes.append(SMALL)
        if rel in BANNERS and width > LARGE:
            written += make_copy(src, SIZED / str(LARGE) / rel, LARGE, 75)
            sizes.append(LARGE)
        if sizes:
            manifest[f"/images/{rel}"] = {"w": width, "sizes": sizes}

    # Remove copies whose original is gone.
    removed = 0
    if SIZED.exists():
        for copy in sorted(SIZED.rglob("*.webp")):
            width_dir = copy.relative_to(SIZED).parts[0]
            rel = Path(*copy.relative_to(SIZED).parts[1:]).as_posix()
            entry = manifest.get(f"/images/{rel}")
            if entry is None or int(width_dir) not in entry["sizes"]:
                copy.unlink()
                removed += 1

    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    total_kb = sum(f.stat().st_size for f in SIZED.rglob("*.webp")) // 1024 if SIZED.exists() else 0
    print(f"{len(manifest)} photos have smaller copies ({total_kb} KB in public/images/sized).")
    print(f"Wrote {written} new or updated copies, removed {removed} stale ones.")
    print(f"Manifest: {MANIFEST.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
