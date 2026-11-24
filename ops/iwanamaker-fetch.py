#!/usr/bin/env python3
"""
iwanamaker-fetch.py — Playwright-based iWanamaker data fetcher.

Single authoritative tool for all iWanamaker pulls.

Usage:
    # Fetch raw page text for a URL:
    python3 ops/iwanamaker-fetch.py <url>

    # Get Edina upcoming events (returns JSON):
    python3 ops/iwanamaker-fetch.py --edina-events

    # Get full event data for a specific event ID (returns JSON):
    python3 ops/iwanamaker-fetch.py --event-id <id>

    # Get hole-by-hole scorecards for named players at an event:
    python3 ops/iwanamaker-fetch.py --scorecards <event_id> --players "Name1,Name2,..."
    # Optional: --event-name, --course, --event-date (YYYY-MM-DD), --round N

Hardening (all entry points):
    - `page.set_default_timeout(30000)` — 30s floor on every Playwright op.
    - `browser.close()` in finally — no orphaned Chromium on error paths.
    - Outer `asyncio.wait_for(..., OVERALL_TIMEOUT)` — hard kill if a run wedges.

Credentials:
    Read from the environment or from a file outside this repo
    (default ~/.config/edina-golf/iwanamaker.env). See _load_iwanamaker_creds.
    Never hardcoded, never printed.
"""

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from playwright.async_api import async_playwright


def _load_iwanamaker_creds():
    """Find the iWanamaker login. It never lives in this repo and is never printed.

    Order:
      1. IWANAMAKER_EMAIL and IWANAMAKER_PASSWORD environment variables
      2. the file named by EDINA_GOLF_CRED_FILE
      3. ~/.config/edina-golf/iwanamaker.env
    The file holds two lines: IWANAMAKER_EMAIL=... and IWANAMAKER_PASSWORD=...
    """
    email = os.environ.get("IWANAMAKER_EMAIL", "")
    password = os.environ.get("IWANAMAKER_PASSWORD", "")
    if email and password:
        return email, password
    candidates = []
    if os.environ.get("EDINA_GOLF_CRED_FILE"):
        candidates.append(Path(os.environ["EDINA_GOLF_CRED_FILE"]).expanduser())
    candidates.append(Path.home() / ".config/edina-golf/iwanamaker.env")
    for p in candidates:
        if p.exists():
            creds = {}
            for line in p.read_text().splitlines():
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    creds[k.strip()] = v.strip()
            return creds.get("IWANAMAKER_EMAIL", ""), creds.get("IWANAMAKER_PASSWORD", "")
    return "", ""


EMAIL, PASSWORD = _load_iwanamaker_creds()

MSHSL_LEAGUE_ID = 35
PAGE_TIMEOUT_MS = 30000


async def _login(page) -> bool:
    """Log in to iWanamaker. Returns True on success."""
    if not EMAIL or not PASSWORD:
        print("ERROR: no iWanamaker login found. See docs/PLAYBOOK.md, section Setup.", file=sys.stderr)
        return False
    await page.goto(
        "https://www.iwanamaker.com/account/login",
        wait_until="load",
        timeout=30000,
    )
    # SPA renders login form after JS executes — wait for input to appear
    try:
        await page.wait_for_selector("input[type='text'], input[type='email']", timeout=10000)
    except Exception:
        await page.wait_for_timeout(3000)  # fallback: give JS time to render
    try:
        await page.click("text=ACCEPT", timeout=3000)
        await page.wait_for_timeout(500)
    except Exception:
        pass
    await page.fill("input[type='text']", EMAIL)
    await page.fill("input[type='password']", PASSWORD)
    await page.keyboard.press("Enter")
    await page.wait_for_timeout(6000)
    if "login" in page.url:
        print("ERROR: Login failed", file=sys.stderr)
        return False
    return True


GATE_EXIT_CODE = 3


async def _fail_if_gated(page, wanted: str = "") -> None:
    """Stop with an error when iWanamaker shows something other than the page we asked for.

    Since late 2026 iWanamaker sends a logged-in spectator to a "Select your
    Golfer to Follow" page until the account follows at least one golfer in the
    league. The login succeeds and the event API still answers, so without this
    check a pull returns exit 0 with no leaderboard in it.
    """
    gated = "gallery-member" in page.url
    if not gated:
        try:
            gated = "Select your Golfer to Follow" in (await page.inner_text("body"))
        except Exception:
            gated = False
    if gated:
        print(
            "ERROR: iWanamaker is showing its 'Select your Golfer to Follow' page instead of the event. "
            "Log in at iwanamaker.com in a browser, choose a golfer to follow, save, then run this again.",
            file=sys.stderr,
        )
        sys.exit(GATE_EXIT_CODE)
    if wanted and wanted not in page.url:
        print(f"ERROR: iWanamaker redirected to {page.url} instead of the requested page.", file=sys.stderr)
        sys.exit(GATE_EXIT_CODE)


async def fetch_page_text(target_url: str) -> str:
    """Fetch a JS-rendered page and return its text content."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()
            page.set_default_timeout(PAGE_TIMEOUT_MS)
            if not await _login(page):
                sys.exit(1)
            await page.goto(target_url, wait_until="load", timeout=30000)
            await page.wait_for_timeout(3000)
            return await page.inner_text("body")
        finally:
            await browser.close()


async def get_edina_events() -> dict:
    """Return all upcoming + recent Edina events from MSHSL."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()
            page.set_default_timeout(PAGE_TIMEOUT_MS)
            if not await _login(page):
                sys.exit(1)

            # 'load' (not networkidle) — SPA never reaches true idle, but we
            # need JS auth tokens initialized before page.evaluate() API calls.
            await page.goto(
                f"https://www.iwanamaker.com/league/{MSHSL_LEAGUE_ID}/events",
                wait_until="load",
                timeout=60000,
            )
            await page.wait_for_timeout(5000)
            await _fail_if_gated(page)

            result = await page.evaluate(f"""
                async () => {{
                    const resp = await fetch(
                        '/api/v3.0/views/event-listing?ordinal=1&leagueId={MSHSL_LEAGUE_ID}&hasOpenings=false&page=0&pageSize=200'
                    );
                    if (!resp.ok) return {{"__fetch_error": resp.status, "__reason": "non_ok"}};
                    const ct = resp.headers.get("content-type") || "";
                    if (!ct.includes("json")) return {{"__fetch_error": 200, "__reason": "non_json", "__content_type": ct}};
                    const data = await resp.json();
                    if (!data || !Array.isArray(data.collection)) return {{"__fetch_error": 200, "__reason": "unexpected_shape"}};
                    return data;
                }}
            """)
            if isinstance(result, dict) and "__fetch_error" in result:
                reason = result.get("__reason", "")
                status = result["__fetch_error"]
                ct = result.get("__content_type", "")
                if reason == "non_json":
                    detail = f"non-JSON response (content-type: {ct!r}; likely login-page redirect)"
                elif reason == "unexpected_shape":
                    detail = "unexpected JSON shape — no 'collection' key (possible auth redirect)"
                else:
                    detail = f"HTTP {status}"
                print(f"ERROR: Login failed — event-listing (upcoming) returned {detail}", file=sys.stderr)
                sys.exit(1)
            all_events = result.get("collection", []) if isinstance(result, dict) else []
            edina_events = [e for e in all_events if "edina" in json.dumps(e).lower()]

            result_past = await page.evaluate(f"""
                async () => {{
                    const resp = await fetch(
                        '/api/v3.0/views/event-listing?ordinal=-1&leagueId={MSHSL_LEAGUE_ID}&hasOpenings=false&page=0&pageSize=50'
                    );
                    if (!resp.ok) return {{"__fetch_error": resp.status, "__reason": "non_ok"}};
                    const ct = resp.headers.get("content-type") || "";
                    if (!ct.includes("json")) return {{"__fetch_error": 200, "__reason": "non_json", "__content_type": ct}};
                    const data = await resp.json();
                    if (!data || !Array.isArray(data.collection)) return {{"__fetch_error": 200, "__reason": "unexpected_shape"}};
                    return data;
                }}
            """)
            if isinstance(result_past, dict) and "__fetch_error" in result_past:
                reason = result_past.get("__reason", "")
                status = result_past["__fetch_error"]
                ct = result_past.get("__content_type", "")
                if reason == "non_json":
                    detail = f"non-JSON response (content-type: {ct!r}; likely login-page redirect)"
                elif reason == "unexpected_shape":
                    detail = "unexpected JSON shape — no 'collection' key (possible auth redirect)"
                else:
                    detail = f"HTTP {status}"
                print(f"ERROR: Login failed — event-listing (recent) returned {detail}", file=sys.stderr)
                sys.exit(1)
            past_events = result_past.get("collection", []) if isinstance(result_past, dict) else []
            edina_past = [e for e in past_events if "edina" in json.dumps(e).lower()]

            return {"upcoming": edina_events, "recent": edina_past}
        finally:
            await browser.close()


async def get_event_detail(event_id: int) -> dict:
    """Return full event detail including teams, individuals, and info."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()
            page.set_default_timeout(PAGE_TIMEOUT_MS)
            if not await _login(page):
                sys.exit(1)

            # Capture XHR responses while the SPA loads — the leaderboard endpoints
            # require fully-warmed auth, so we observe the page's own fetches as the
            # primary data path. The explicit page.evaluate() calls below are a fallback.
            captured: dict = {}
            event_id_str = str(event_id)

            async def _on_response(response):
                url = response.url
                if event_id_str not in url:
                    return
                try:
                    ct = (response.headers.get("content-type") or "").lower()
                    if "json" not in ct:
                        return
                    data = await response.json()
                except Exception:
                    return
                # Bucket by URL pattern.
                if "leaderboard-options" in url:
                    captured["options"] = data
                elif "/views/leaderboards/" in url:
                    # Determine team vs individual from leaderboardScoringMethod name.
                    try:
                        method = data["view"]["eventLeaderboardType"]["leaderboardScoringMethod"]["name"].lower()
                    except Exception:
                        method = ""
                    if "team" in method:
                        captured["teams"] = data
                    elif "individual" in method or "gross" in method:
                        captured.setdefault("individuals", data)
                elif f"/entities/events/{event_id_str}" in url and url.rstrip("/").endswith(event_id_str):
                    captured["info"] = data

            page.on("response", lambda r: asyncio.create_task(_on_response(r)))

            # Use 'load' instead of 'networkidle' — iWanamaker SPA never reaches
            # true network-idle; XHR observer + fallback evaluate() handles any
            # missed responses.
            await page.goto(
                f"https://www.iwanamaker.com/event/{event_id}",
                wait_until="load",
                timeout=30000,
            )
            await page.wait_for_timeout(4500)
            await _fail_if_gated(page, wanted=str(event_id))

            event_data = {}
            if captured.get("teams"):
                event_data["teams"] = captured["teams"]
            if captured.get("individuals"):
                event_data["individuals"] = captured["individuals"]
            if captured.get("options"):
                event_data["leaderboardOptions"] = captured["options"].get("view", captured["options"]) if isinstance(captured["options"], dict) else captured["options"]
            if captured.get("info"):
                event_data["info"] = captured["info"]

            # If observation missed any of the three (options / team / individual),
            # actively fetch what's missing. The UI defaults to Team Gross, so the
            # individual leaderboard typically must be requested explicitly.
            options_view = event_data.get("leaderboardOptions")
            if not options_view:
                opt_resp = await page.evaluate(f"""
                    async () => {{
                        const resp = await fetch('/api/v3.0/views/leaderboard-options/{event_id}', {{
                            headers: {{'Accept': 'application/json'}}
                        }});
                        if (!resp.ok) return null;
                        return await resp.json();
                    }}
                """)
                if opt_resp and isinstance(opt_resp, dict):
                    options_view = opt_resp.get("view", opt_resp)
                    event_data["leaderboardOptions"] = options_view

            if options_view:
                rounds = options_view.get("roundOptions", []) or []
                types = options_view.get("typeOptions", []) or []
                round_obj = max(rounds, key=lambda r: r.get("roundNumber", 0)) if rounds else None
                round_id = round_obj.get("eventRoundId") if round_obj else None

                team_type_id = None
                indiv_type_id = None
                for t in types:
                    name = (t.get("optionName") or "").lower()
                    if "team" in name and team_type_id is None:
                        team_type_id = t.get("eventLeaderboardTypeId")
                    if "individual" in name and indiv_type_id is None:
                        indiv_type_id = t.get("eventLeaderboardTypeId")

                if "teams" not in event_data and round_id and team_type_id:
                    team_lb = await page.evaluate(f"""
                        async () => {{
                            const resp = await fetch('/api/v3.0/views/leaderboards/{event_id}/{round_id}/{team_type_id}?', {{
                                headers: {{'Accept': 'application/json'}}
                            }});
                            if (!resp.ok) return null;
                            return await resp.json();
                        }}
                    """)
                    if team_lb:
                        event_data["teams"] = team_lb

                if "individuals" not in event_data and round_id and indiv_type_id:
                    # The SPA's leaderboard dropdown triggers the individual fetch
                    # with whatever auth headers (custom JWT) the page has wired up.
                    # Direct fetch from page.evaluate sometimes 401s because those
                    # headers aren't applied. Click the dropdown to force the SPA's
                    # own (auth-correct) fetch, then capture the response.
                    try:
                        await page.locator("text=Team Gross | Strokes | Full Field").click(timeout=5000)
                        await page.wait_for_timeout(800)
                        await page.locator("text=Individual Gross | Strokes | Full Field").click(timeout=5000)
                        await page.wait_for_timeout(3500)
                    except Exception:
                        pass
                    # The XHR observer set captured["individuals"] when the SPA fetched it.
                    if captured.get("individuals") and "individuals" not in event_data:
                        event_data["individuals"] = captured["individuals"]
                    elif "individuals" not in event_data:
                        # Last-resort direct fetch (may 401 in some auth states)
                        indiv_lb = await page.evaluate(f"""
                            async () => {{
                                const resp = await fetch('/api/v3.0/views/leaderboards/{event_id}/{round_id}/{indiv_type_id}?', {{
                                    headers: {{'Accept': 'application/json'}}
                                }});
                                if (!resp.ok) return null;
                                return await resp.json();
                            }}
                        """)
                        if indiv_lb:
                            event_data["individuals"] = indiv_lb

            if "info" not in event_data:
                event_info = await page.evaluate(f"""
                    async () => {{
                        const resp = await fetch('/api/v3.0/entities/events/{event_id}', {{
                            headers: {{'Accept': 'application/json'}}
                        }});
                        if (!resp.ok) return null;
                        return await resp.json();
                    }}
                """)
                if event_info:
                    event_data["info"] = event_info

            event_data["page_text"] = await page.inner_text("body")
            if "teams" not in event_data and "individuals" not in event_data:
                # Not fatal: an event that has not been played may have no leaderboard yet.
                print(
                    f"WARNING: event {event_id} loaded but iWanamaker returned no team or individual leaderboard.",
                    file=sys.stderr,
                )
            return event_data
        finally:
            await browser.close()


def _parse_scorecard_section(body, player_name):
    """Extract par[18] + scores[18] + total from an expanded scorecard section.

    iWanamaker renders an expanded player row as:
        First
        Last
        HOLE 1 2 3 ... 18 OUT IN TOT
        PAR  p p p ... p  P1 P2 P3
        GROSS g g g ... g  G1 G2 G3
    Plus subtotals we have to filter out.
    """
    first = player_name.split()[0]
    last = player_name.split()[-1]

    section = None
    for pattern in [f"{first}\n{last}\nHOLE", f"{player_name}\nHOLE", f"{player_name}"]:
        idx = body.find(pattern)
        if idx >= 0:
            section = body[idx : idx + 1200]
            break
    if section is None:
        return None

    par_idx = section.find("\nPAR\n")
    gross_idx = section.find("\nGROSS\n")
    if par_idx < 0 or gross_idx < 0:
        return None

    par_nums = []
    for t in section[par_idx + 5 : gross_idx].split("\n"):
        t = t.strip()
        if t.isdigit() and 3 <= int(t) <= 6:
            par_nums.append(int(t))
        if len(par_nums) >= 18:
            break

    gross_nums = []
    for t in section[gross_idx + 7 :].split("\n"):
        t = t.strip()
        if t.isdigit() and 1 <= int(t) <= 12:
            gross_nums.append(int(t))
        if len(gross_nums) >= 18:
            break

    if len(par_nums) < 18 or len(gross_nums) < 18:
        return None

    par_18 = par_nums[:18]
    gross_18 = gross_nums[:18]
    return {"par": par_18, "scores": gross_18, "total": sum(gross_18)}


async def get_event_scorecards(
    event_id: int,
    player_names: list,
    event_name: str = "",
    course_name: str = "",
    event_date: str = "",
    round_num: int = 1,
) -> list:
    """Extract hole-by-hole scorecards for named players at a stroke-play event.

    Returns a list of {playerName, eventDate, eventName, round, courseName,
    par[18], scores[18], total} dicts in the same order as `player_names`.
    Missing players return None at their index.

    Round selection: uses leaderboard-options API to find eventRoundId for the
    requested round, then clicks the round selector chip in the UI so the page
    shows the correct round before expanding scorecards.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        try:
            page = await browser.new_page()
            page.set_default_timeout(PAGE_TIMEOUT_MS)
            if not await _login(page):
                sys.exit(1)

            # Capture Bearer token from any outgoing API request (needed for
            # authenticated leaderboard-options call).
            captured_token = {"value": None}

            def _on_request(req):
                if "/api/v3.0/" in req.url and not captured_token["value"]:
                    auth = req.headers.get("authorization") or ""
                    if auth.startswith("Bearer "):
                        captured_token["value"] = auth

            page.on("request", _on_request)

            # Use 'load' instead of 'networkidle' — iWanamaker SPA never reaches
            # true network-idle. 5-second wait after load gives SPA time to render.
            await page.goto(
                f"https://www.iwanamaker.com/event/{event_id}",
                wait_until="load",
                timeout=30000,
            )
            await page.wait_for_timeout(5000)

            await _fail_if_gated(page, wanted=str(event_id))

            # --- Individual view + Round selection -------------------------
            # iWanamaker renders two filter-chip-dropdown elements:
            #   chip[0] = leaderboard type  (Team Gross / Individual Gross)
            #   chip[1] = round selector    (All Rounds / Round 1 / Round 2 …)
            #
            # Correct order: switch type first, then round.
            # Both chips must be set before expanding scorecard rows.

            # Step A: Switch to individual view (from team leaderboard default).
            try:
                chips = page.locator("div.filter-chip-dropdown")
                if await chips.count() > 0:
                    await chips.first.click(timeout=5000)
                    await page.wait_for_timeout(1500)
                    indiv = page.locator("text=Individual Gross | Strokes | Full Field").first
                    if await indiv.count() == 0:
                        indiv = page.locator("text=Individual Gross").first
                    if await indiv.count() > 0:
                        await indiv.click(timeout=3000)
                    else:
                        opts = page.locator("li, [role='option'], .MuiMenuItem-root")
                        for i in range(await opts.count()):
                            t = await opts.nth(i).inner_text()
                            if "Individual" in t:
                                await opts.nth(i).click()
                                break
                    await page.wait_for_timeout(3000)
                    print("Switched to Individual Gross view", file=sys.stderr)
            except Exception as e:
                print(f"View-switch error (non-fatal): {e}", file=sys.stderr)

            # Step B: Switch to the requested round.
            # chip[1] = round selector (shows "All Rounds" by default for multi-round events).
            # Must be done AFTER switching to individual view, not before.
            if round_num > 1:
                try:
                    round_chips = page.locator("div.filter-chip-dropdown")
                    chip_count = await round_chips.count()
                    print(f"Round switch: {chip_count} chips visible after view switch", file=sys.stderr)
                    if chip_count >= 2:
                        round_chip = round_chips.nth(1)
                        round_chip_text = await round_chip.inner_text()
                        print(f"Clicking round chip: {repr(round_chip_text)}", file=sys.stderr)
                        await round_chip.click(timeout=5000)
                        await page.wait_for_timeout(1500)
                        round_label = f"Round {round_num}"
                        round_opt = page.locator(f"text={round_label}").first
                        if await round_opt.count() > 0:
                            await round_opt.click(timeout=3000)
                            await page.wait_for_timeout(3000)
                            print(f"Switched to {round_label}", file=sys.stderr)
                        else:
                            print(f"WARNING: '{round_label}' option not found in dropdown", file=sys.stderr)
                    else:
                        print(f"WARNING: Only {chip_count} chips found — cannot switch round", file=sys.stderr)
                except Exception as e:
                    print(f"Round switch error (non-fatal): {e}", file=sys.stderr)
            # -----------------------------------------------------------------

            results = []
            for player_name in player_names:
                clicked = False
                for loc_str in [
                    f"text={player_name}",
                    f"text={player_name.split()[-1]}",
                ]:
                    try:
                        el = page.locator(loc_str).first
                        if await el.count() > 0:
                            await el.click(timeout=5000)
                            clicked = True
                            break
                    except Exception:
                        continue
                if not clicked:
                    print(f"  {player_name}: not found on page", file=sys.stderr)
                    results.append(None)
                    continue

                await page.wait_for_timeout(2500)
                body = await page.inner_text("body")
                sc = _parse_scorecard_section(body, player_name)
                if sc is None:
                    print(f"  {player_name}: scorecard section not parseable", file=sys.stderr)
                    results.append(None)
                    continue

                results.append(
                    {
                        "playerName": player_name,
                        "eventDate": event_date,
                        "eventName": event_name,
                        "round": round_num,
                        "courseName": course_name,
                        "par": sc["par"],
                        "scores": sc["scores"],
                        "total": sc["total"],
                    }
                )
            return results
        finally:
            await browser.close()


# Per-entry-point overall-timeout budgets (hard kill if run wedges).
TIMEOUTS = {
    "fetch_page_text": 90,
    "get_edina_events": 90,
    "get_event_detail": 90,
    "get_event_scorecards": 240,
}


def _run(coro, which: str):
    seconds = TIMEOUTS[which]
    try:
        return asyncio.run(asyncio.wait_for(coro, timeout=seconds))
    except asyncio.TimeoutError:
        print(f"ERROR: {which} exceeded {seconds}s overall timeout", file=sys.stderr)
        sys.exit(2)


def _usage():
    print("Usage:", file=sys.stderr)
    print("  iwanamaker-fetch.py <url>", file=sys.stderr)
    print("  iwanamaker-fetch.py --edina-events", file=sys.stderr)
    print("  iwanamaker-fetch.py --event-id <id>", file=sys.stderr)
    print("  iwanamaker-fetch.py --scorecards <id> --players 'A,B,C' [--event-name ...] [--course ...] [--event-date YYYY-MM-DD] [--round N]", file=sys.stderr)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        _usage()
        sys.exit(1)

    if sys.argv[1] == "--edina-events":
        print(json.dumps(_run(get_edina_events(), "get_edina_events"), indent=2, default=str))
    elif sys.argv[1] == "--event-id":
        if len(sys.argv) < 3:
            print("ERROR: --event-id requires an ID argument", file=sys.stderr)
            sys.exit(1)
        print(json.dumps(_run(get_event_detail(int(sys.argv[2])), "get_event_detail"), indent=2, default=str))
    elif sys.argv[1] == "--scorecards":
        parser = argparse.ArgumentParser()
        parser.add_argument("--scorecards", type=int, required=True)
        parser.add_argument("--players", type=str, required=True, help="Comma-separated player names")
        parser.add_argument("--event-name", type=str, default="")
        parser.add_argument("--course", type=str, default="")
        parser.add_argument("--event-date", type=str, default="")
        parser.add_argument("--round", type=int, default=1)
        args = parser.parse_args(sys.argv[1:])
        players = [p.strip() for p in args.players.split(",") if p.strip()]
        results = _run(
            get_event_scorecards(
                args.scorecards,
                players,
                event_name=args.event_name,
                course_name=args.course,
                event_date=args.event_date,
                round_num=args.round,
            ),
            "get_event_scorecards",
        )
        print(json.dumps(results, indent=2, default=str))
    else:
        print(_run(fetch_page_text(sys.argv[1]), "fetch_page_text"))
