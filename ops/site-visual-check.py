#!/usr/bin/env python3
"""
site-visual-check.py — Screenshot every public page at desktop + mobile widths.

Captures the full page (or just the hero/banner area, configurable per route)
for every page on edinaboysgolf.com. Saves to /tmp/ unless --out is given.

Routes covered:
  /, /roster, /schedule, /stats, /coaches, /history, /photos, /support-team, /past-seasons

Usage:
  python3 ops/site-visual-check.py                          # all routes, screenshots only
  python3 ops/site-visual-check.py --route /recaps/         # one route
  python3 ops/site-visual-check.py --hero-only              # just top-of-page hero crops
  python3 ops/site-visual-check.py --base http://localhost:5173

The photo review (playbook section 12, Part 5) uses the first screen at four widths:
  npm run build && npx vite preview --port 4173 &
  python3 ops/site-visual-check.py --base http://localhost:4173 --photo-review --out /tmp/photo-review

Exit codes: 0 success, 1 partial failure, 2 setup error
"""

import argparse
import asyncio
import os
import sys
import time
from pathlib import Path

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("ERROR: playwright not installed. pip3 install playwright && playwright install chromium", file=sys.stderr)
    sys.exit(2)


DEFAULT_BASE = "https://edinaboysgolf.com"

ROUTES = [
    ("/", "home"),
    ("/roster", "roster"),
    ("/schedule", "schedule"),
    ("/stats", "stats"),
    ("/coaches", "coaches"),
    ("/history", "history"),
    ("/photos", "photos"),
    ("/support-team", "support-team"),
    ("/past-seasons", "past-seasons"),
]

VIEWPORTS = [
    ("desktop", {"width": 1280, "height": 800}),
    ("mobile", {"width": 390, "height": 844}),
]

# The four widths every new or changed photo is looked at before Reed sees it.
PHOTO_REVIEW_VIEWPORTS = [
    ("phone", {"width": 390, "height": 844}),
    ("tablet", {"width": 820, "height": 1180}),
    ("laptop", {"width": 1440, "height": 900}),
    ("wide", {"width": 1920, "height": 1080}),
]


async def screenshot_route(page, base_url: str, route: str, label: str, viewport_name: str, hero_only: bool, out_dir: Path, ts: int, first_screen: bool = False):
    full_url = base_url.rstrip("/") + route
    out = out_dir / f"site-{label}-{viewport_name}-{ts}.png"
    try:
        await page.goto(full_url, wait_until="networkidle", timeout=30000)
    except Exception as e:
        print(f"  ❌ {label} ({viewport_name}): goto failed: {e}", file=sys.stderr)
        return None

    try:
        if first_screen:
            # What a visitor sees before scrolling, at this width.
            await page.screenshot(path=str(out))
            return out
        if hero_only:
            # Try common hero selectors. Different pages use different patterns.
            hero_selectors = [
                "article div.relative.overflow-hidden",         # recap article hero
                "div.relative.h-80",                             # team-info, etc
                "div.relative.h-64",
                "header",
                "main > section:first-of-type",
                "main > div:first-of-type",
            ]
            for sel in hero_selectors:
                try:
                    el = page.locator(sel).first
                    if await el.count() > 0:
                        await el.wait_for(state="visible", timeout=3000)
                        await el.screenshot(path=str(out))
                        return out
                except Exception:
                    continue
            # Fallback: first 800px of page
            await page.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": viewport_name == "mobile" and 390 or 1280, "height": 800})
        else:
            await page.screenshot(path=str(out), full_page=True)
        return out
    except Exception as e:
        print(f"  ❌ {label} ({viewport_name}): screenshot failed: {e}", file=sys.stderr)
        return None




async def main_async():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", default=DEFAULT_BASE)
    ap.add_argument("--route", help="Just this route (e.g. /recaps/)")
    ap.add_argument("--hero-only", action="store_true")
    ap.add_argument("--photo-review", action="store_true",
                    help="First screen of each page at phone, tablet, laptop and wide widths")
    ap.add_argument("--out", default="/tmp", help="Folder for the screenshots")
    args = ap.parse_args()

    routes = [(r, l) for (r, l) in ROUTES if not args.route or r == args.route]
    if not routes:
        print(f"No matching route. Available: {[r for (r, _) in ROUTES]}", file=sys.stderr)
        sys.exit(2)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    viewports = PHOTO_REVIEW_VIEWPORTS if args.photo_review else VIEWPORTS
    ts = int(time.time())
    captured = []

    print(f"Visual check: base={args.base}, routes={[l for (_, l) in routes]}, hero_only={args.hero_only}")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            for vp_name, vp in viewports:
                ctx = await browser.new_context(viewport=vp)
                page = await ctx.new_page()
                for route, label in routes:
                    out = await screenshot_route(page, args.base, route, label, vp_name, args.hero_only, out_dir, ts, first_screen=args.photo_review)
                    if out:
                        captured.append(out)
                        print(f"  ✅ {label} ({vp_name}): {out}")
                await ctx.close()
        finally:
            await browser.close()


    sys.exit(0 if captured else 1)


def main():
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
