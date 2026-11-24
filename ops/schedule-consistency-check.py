#!/usr/bin/env python3
"""
edina-schedule-consistency-check.py

Catches the failure mode where score-pull writes results to golfData.json
(jvEvents2026 / events2026 / seasonResults2026) but the inline schedule2026
hardcoded in src/pages/Schedule.jsx still shows the event as upcoming
(no teamScore / no teamFinish).

This script is the bandaid until Schedule.jsx is refactored to read
schedule data from golfData.json directly. Once that refactor lands,
this script can be deleted.

Exit 0 = clean. Exit 1 = divergence found.

Usage:
  python3 edina-schedule-consistency-check.py [--repo PATH]
"""
import json
import re
import sys
from pathlib import Path
from datetime import datetime, timezone, timedelta

REPO_DEFAULT = Path(__file__).resolve().parents[1]


def load_golf_data(repo: Path) -> dict:
    return json.loads((repo / "src/data/golfData.json").read_text())


def parse_inline_schedule(repo: Path) -> list[dict]:
    """
    Parse the hardcoded schedule2026 array from Schedule.jsx.
    Returns a list of {id, date, event, teamScore, teamFinish}.
    Best-effort regex parser — if the file shape changes, this will warn.
    """
    src = (repo / "src/pages/Schedule.jsx").read_text()
    # Find the schedule2026 = [ ... ] block
    m = re.search(r"const schedule2026\s*=\s*\[(.*?)\n  \]\s*\n", src, re.DOTALL)
    if not m:
        return []
    body = m.group(1)
    entries = []
    # Each entry is one { ... } object literal at top level.
    # Use a simple brace tracker that respects nested arrays/objects.
    depth = 0
    start = None
    for i, ch in enumerate(body):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0 and start is not None:
                obj_text = body[start : i + 1]
                entry = {}
                for key in ("id", "date", "event", "teamScore", "teamFinish", "status"):
                    km = re.search(rf"\b{key}\s*:\s*'([^']*)'", obj_text)
                    if km:
                        entry[key] = km.group(1)
                if entry.get("id"):
                    entries.append(entry)
                start = None
    return entries


def check(repo: Path) -> tuple[bool, list[str]]:
    """
    Returns (ok, messages).
    For every event in inline schedule2026 whose date is yesterday or earlier
    AND has no teamScore AND no status (rained_out / postponed / cancelled),
    check whether jvEvents2026 / events2026 / seasonResults2026 has a result
    for that date. If yes → divergence.
    """
    issues: list[str] = []

    data = load_golf_data(repo)
    inline = parse_inline_schedule(repo)
    if not inline:
        issues.append("⚠️  Could not parse schedule2026 inline array — Schedule.jsx shape may have changed.")
        return False, issues

    # Today (Central time, but UTC date is fine for day-granularity check)
    today = datetime.now(timezone.utc).date()

    # Build lookup by ISO date for known results
    results_by_date: dict[str, list[dict]] = {}
    for src_key in ("events2026", "jvEvents2026"):
        for ev in data.get(src_key, []) or []:
            d = (ev.get("dateISO") or (ev.get("date") or "")[:10])
            if not d:
                continue
            if ev.get("teamScore") not in (None, "", 0):
                results_by_date.setdefault(d, []).append({
                    "source": src_key,
                    "name": ev.get("name") or ev.get("event"),
                    "level": ev.get("level"),
                    "teamScore": ev.get("teamScore"),
                    "teamFinish": ev.get("teamFinish"),
                })

    # Schedule.jsx overlays teamScore/teamFinish from the golfData schedule arrays,
    # matched by id or scheduleJsxId. A row the overlay covers renders its result,
    # so it is not a divergence even when the inline row has no score.
    overlay_ids = set()
    for sched_key in ("schedule2026", "jvSchedule2026"):
        for se in data.get(sched_key, []) or []:
            if se.get("teamScore") is not None or se.get("teamFinish") is not None:
                overlay_ids.add(se.get("id"))
                if se.get("scheduleJsxId"):
                    overlay_ids.add(se.get("scheduleJsxId"))

    for ev in inline:
        date_str = ev.get("date", "")
        if not date_str:
            continue
        try:
            ev_date = datetime.strptime(date_str[:10], "%Y-%m-%d").date()
        except ValueError:
            continue

        # Only flag past events
        if ev_date >= today:
            continue
        # Skip events that already have a score
        if ev.get("teamScore"):
            continue
        # Skip events with explicit status (rained_out, postponed, cancelled)
        if ev.get("status"):
            continue
        # Skip rows whose result arrives through the golfData overlay
        if ev.get("id") in overlay_ids:
            continue

        # Look for matching result in golfData.json by date
        matches = results_by_date.get(date_str[:10], [])
        if matches:
            for m in matches:
                # Loose name match (inline vs golfData may differ slightly)
                inline_name = (ev.get("event") or "").lower()
                gd_name = (m.get("name") or "").lower()
                # Match if names share at least 4 chars or both clearly the same level on same date
                if (
                    inline_name and gd_name
                    and (
                        inline_name in gd_name
                        or gd_name in inline_name
                        or any(token in gd_name for token in inline_name.split() if len(token) >= 4)
                    )
                ):
                    issues.append(
                        f"❌ Inline schedule shows '{ev['event']}' ({date_str[:10]}) as upcoming, "
                        f"but golfData.json has result: teamScore={m['teamScore']} "
                        f"teamFinish={m['teamFinish']} (source={m['source']}). "
                        f"Update Schedule.jsx entry id={ev.get('id')}."
                    )
                    break

    return (len(issues) == 0), issues


def main() -> int:
    repo = REPO_DEFAULT
    if "--repo" in sys.argv:
        i = sys.argv.index("--repo")
        if i + 1 < len(sys.argv):
            repo = Path(sys.argv[i + 1])

    if not repo.exists():
        print(f"❌ Repo not found: {repo}")
        return 2

    ok, issues = check(repo)
    if ok:
        print("✅ Schedule.jsx inline schedule2026 is consistent with golfData.json results")
        return 0

    print("❌ Schedule consistency check FAILED:")
    for msg in issues:
        print(f"  {msg}")
    print("")
    print("Fix: edit src/pages/Schedule.jsx, set teamScore/teamFinish on the listed entries, then rebuild.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
