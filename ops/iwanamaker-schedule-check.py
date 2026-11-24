#!/usr/bin/env python3
"""
iwanamaker-schedule-check.py — Lightweight iWanamaker schedule checker (no Playwright)

The event-listing API is public. No auth needed for schedule monitoring.
This replaces the heavy Playwright-based approach for schedule checks.

Usage:
    python3 ops/iwanamaker-schedule-check.py                  # Check for Edina events, compare with cached
    python3 ops/iwanamaker-schedule-check.py --json            # Output JSON
    python3 ops/iwanamaker-schedule-check.py --team "Edina"    # Filter by team name
"""

import json
import sys
import hashlib
from datetime import datetime, timezone
from pathlib import Path

try:
    import requests
except ImportError:
    print("ERROR: requests not installed", file=sys.stderr)
    sys.exit(1)

MSHSL_LEAGUE_ID = 35
CACHE_PATH = Path(__file__).resolve().parents[1] / ".cache/iwanamaker-events.json"
API_BASE = "https://www.iwanamaker.com/api/v3.0/views/event-listing"
TEAM_FILTER = "edina"


def make_event_start_key(event: dict) -> str:
    """Build a stable event name/date key for start-time lookups."""
    return f"{event.get('name', '').strip()}|{(event.get('startDateUtc') or '')[:10]}"


def fetch_events(ordinal: int = 1, page_size: int = 200) -> list:
    """Fetch events from iWanamaker public API. ordinal=1 future, -1 past."""
    headers = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Accept": "application/json",
    }
    r = requests.get(
        API_BASE,
        params={
            "ordinal": ordinal,
            "leagueId": MSHSL_LEAGUE_ID,
            "hasOpenings": "false",
            "page": 0,
            "pageSize": page_size,
        },
        headers=headers,
        timeout=15,
    )
    r.raise_for_status()
    data = r.json()
    return data.get("collection", [])


def filter_team(events: list, team: str) -> list:
    """Filter events mentioning a specific team."""
    team_lower = team.lower()
    return [e for e in events if team_lower in json.dumps(e).lower()]


def get_event_start_times(event_list: list) -> dict:
    """Map event name/date to iWanamaker startDateUtc, allowing missing values."""
    start_times = {}
    for event in event_list or []:
        start_times[make_event_start_key(event)] = event.get("startDateUtc")
    return start_times


def events_hash(events: list) -> str:
    """Hash event list for change detection."""
    canonical = json.dumps(
        sorted([{
            "id": e.get("id"),
            "name": e.get("name"),
            "startDateUtc": e.get("startDateUtc"),
            "eventClub": e.get("eventClub"),
            "eventCourse": e.get("eventCourse"),
        } for e in events], key=lambda x: x.get("id", 0)),
        sort_keys=True,
    )
    return hashlib.sha256(canonical.encode()).hexdigest()[:16]


def load_cache() -> dict:
    """Load cached events."""
    if CACHE_PATH.exists():
        return json.loads(CACHE_PATH.read_text())
    return {}


def save_cache(data: dict):
    """Save events to cache."""
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    CACHE_PATH.write_text(json.dumps(data, indent=2, default=str))


def diff_events(old_events: list, new_events: list) -> dict:
    """Compare old and new event lists. Return changes."""
    old_ids = {e["id"]: e for e in old_events}
    new_ids = {e["id"]: e for e in new_events}

    added = [new_ids[i] for i in new_ids if i not in old_ids]
    removed = [old_ids[i] for i in old_ids if i not in new_ids]

    modified = []
    for eid in set(old_ids) & set(new_ids):
        old_e = old_ids[eid]
        new_e = new_ids[eid]
        changes = {}
        for key in ["name", "startDateUtc", "eventClub", "eventCourse", "eventType", "eventLevelType"]:
            if old_e.get(key) != new_e.get(key):
                changes[key] = {"old": old_e.get(key), "new": new_e.get(key)}
        if changes:
            modified.append({"id": eid, "name": new_e.get("name"), "changes": changes})

    return {"added": added, "removed": removed, "modified": modified}


def format_event(e: dict) -> str:
    """Format a single event for display."""
    start = e.get("startDateUtc", "")
    try:
        dt = datetime.fromisoformat(start.replace("Z", "+00:00"))
        date_str = dt.strftime("%b %d, %Y %I:%M %p UTC")
    except (ValueError, AttributeError):
        date_str = start
    return f"  - {e.get('name', 'Unknown')} @ {e.get('eventClub', '?')} ({date_str})"


def main():
    output_json = "--json" in sys.argv
    team = TEAM_FILTER

    for i, arg in enumerate(sys.argv):
        if arg == "--team" and i + 1 < len(sys.argv):
            team = sys.argv[i + 1]

    # Fetch upcoming + recent
    try:
        upcoming_all = fetch_events(ordinal=1)
        recent_all = fetch_events(ordinal=-1, page_size=50)
    except Exception as e:
        print(f"ERROR: Failed to fetch from iWanamaker: {e}", file=sys.stderr)
        sys.exit(1)

    upcoming = filter_team(upcoming_all, team)
    recent = filter_team(recent_all, team)

    # Load cache and compare
    cache = load_cache()
    old_upcoming = cache.get("upcoming", [])
    old_hash = cache.get("hash", "")
    new_hash = events_hash(upcoming)

    changes = diff_events(old_upcoming, upcoming)
    has_changes = bool(changes["added"] or changes["removed"] or changes["modified"])

    # Save new cache
    save_cache({
        "upcoming": upcoming,
        "recent": recent,
        "hash": new_hash,
        "checked_at": datetime.now(timezone.utc).isoformat(),
    })

    if output_json:
        print(json.dumps({
            "upcoming": upcoming,
            "recent": recent,
            "changes": changes if has_changes else None,
            "has_changes": has_changes,
            "checked_at": datetime.now(timezone.utc).isoformat(),
        }, indent=2, default=str))
    else:
        print(f"iWanamaker Schedule Check — {team.title()}")
        print(f"Checked: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
        print(f"Upcoming events: {len(upcoming)}")
        for e in upcoming:
            print(format_event(e))

        if recent:
            print(f"\nRecent events: {len(recent)}")
            for e in recent[:5]:
                print(format_event(e))

        if has_changes:
            print("\n⚠️ CHANGES DETECTED:")
            if changes["added"]:
                print(f"  NEW ({len(changes['added'])}):")
                for e in changes["added"]:
                    print(format_event(e))
            if changes["removed"]:
                print(f"  REMOVED ({len(changes['removed'])}):")
                for e in changes["removed"]:
                    print(format_event(e))
            if changes["modified"]:
                print(f"  MODIFIED ({len(changes['modified'])}):")
                for m in changes["modified"]:
                    print(f"  - {m['name']}: {json.dumps(m['changes'])}")
        else:
            if old_hash:
                print("\n✅ No changes since last check.")
            else:
                print("\n📋 First check — cache initialized.")


if __name__ == "__main__":
    main()
