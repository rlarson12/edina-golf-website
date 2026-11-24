#!/usr/bin/env python3
"""
recap-hero-screenshot.py — Capture how a recap hero actually renders.

Uses Playwright to load the recaps page at desktop + mobile widths, screenshot
just the first article's hero element, and save to /tmp/.

Run after every hero image change, before asking Reed to approve it.

Usage:
  python3 ops/recap-hero-screenshot.py
  python3 ops/recap-hero-screenshot.py --url https://edinaboysgolf.com/recaps
  python3 ops/recap-hero-screenshot.py --local        # http://localhost:5173/recaps

Default URL: https://edinaboysgolf.com/recaps/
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
    print(
        "ERROR: playwright not installed. Run: pip3 install playwright && playwright install chromium",
        file=sys.stderr,
    )
    sys.exit(2)


DEFAULT_URL = "https://edinaboysgolf.com/recaps/"
LOCAL_URL = "http://localhost:5173/recaps"

OUT_DIR = Path("/tmp")


async def screenshot_hero(url: str, viewport: dict, out_path: Path):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(viewport=viewport)
        page = await ctx.new_page()
        try:
            await page.goto(url, wait_until="networkidle", timeout=30000)
        except Exception as e:
            await browser.close()
            print(f"  goto failed for {url} @ {viewport}: {e}", file=sys.stderr)
            return False

        # First article's hero is the first <article> > <div class="relative h-48 ..."> > <img>
        # We screenshot the parent div so caption is captured too.
        hero = page.locator("article").first.locator("div.relative.overflow-hidden").first
        try:
            await hero.wait_for(state="visible", timeout=10000)
            await hero.screenshot(path=str(out_path))
        except Exception as e:
            await browser.close()
            print(f"  hero screenshot failed: {e}", file=sys.stderr)
            return False

        await browser.close()
        print(f"  ✅ {out_path}")
        return True




async def main_async():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--url", default=None)
    ap.add_argument("--local", action="store_true", help="Use http://localhost:5173/recaps")
    args = ap.parse_args()

    if args.local:
        url = LOCAL_URL
    elif args.url:
        url = args.url
    else:
        url = DEFAULT_URL

    ts = int(time.time())
    desktop_path = OUT_DIR / f"recap-hero-desktop-{ts}.png"
    mobile_path = OUT_DIR / f"recap-hero-mobile-{ts}.png"

    print(f"Screenshotting recap hero at: {url}")
    print(f"Desktop (1280x800):")
    ok_d = await screenshot_hero(url, {"width": 1280, "height": 800}, desktop_path)
    print(f"Mobile  (390x844):")
    ok_m = await screenshot_hero(url, {"width": 390, "height": 844}, mobile_path)

    paths = []
    if ok_d:
        paths.append(desktop_path)
    if ok_m:
        paths.append(mobile_path)


    if not paths:
        sys.exit(1)
    sys.exit(0)


def main():
    asyncio.run(main_async())


if __name__ == "__main__":
    main()
