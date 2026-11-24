#!/usr/bin/env python3
"""
score-check.py: are tonight's scores posted, and are they already on the site?

Read-only. It never writes golfData.json, never commits, never deploys, and
sends no messages. It prints one JSON list, one entry per event on the date.

Status values:
  already_published   golfData.json already has this event's scores. No network call is made.
  scores_live         iWanamaker has scores that are not on the site yet. Ready to pull.
  not_posted          iWanamaker has no scores yet. Try again later.
  no_match            no iWanamaker event matched and no ID is pinned.
  fetch_failed        iWanamaker could not be reached or the login failed.
  no_scores_expected  the event is marked rained_out or cancelled.

Usage:
  python3 ops/score-check.py --date 2026-05-20
  python3 ops/score-check.py --date 2026-05-20 --level jv
  python3 ops/score-check.py --date 2026-05-20 --no-fetch    # site-side check only

Exit codes: 0 normal, 2 at least one fetch_failed.

The matching and detection functions below are carried over from the 2026 score
checker, where they ran all season. One fix: a schedule entry with no dateISO
now falls back to its date field (one 2026 JV entry was invisible without it).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Chicago")
REPO_PATH = Path(__file__).resolve().parents[1]
GOLF_DATA_PATH = REPO_PATH / "src/data/golfData.json"
IWANAMAKER_SCRIPT = Path(__file__).resolve().parent / "iwanamaker-fetch.py"

ERROR_RETRY_LIMIT = 2
# Stroke play counts as published once this many Edina players have a score for the event.
IDEMPOTENCY_MIN_STROKE_PLAYERS = 5


def now_ct() -> datetime:
    return datetime.now(TZ)


def log(message: str) -> None:
    # Progress goes to stderr so stdout stays clean JSON.
    print(f"[{now_ct().strftime('%Y-%m-%d %H:%M:%S %Z')}] {message}", file=sys.stderr, flush=True)


def load_events_for_date(event_date: str, level: str) -> list[dict]:
    """Load all events on event_date from golfData.json (both varsity and JV if level='both')."""
    data = json.loads(GOLF_DATA_PATH.read_text())
    events = []

    schedule_keys = []
    if level in ("varsity", "both"):
        schedule_keys.append("schedule2026")
    if level in ("jv", "both"):
        schedule_keys.append("jvSchedule2026")

    for key in schedule_keys:
        for event in data.get(key, []):
            date_iso = event.get("dateISO") or (event.get("date") or "")[:10]
            if date_iso == event_date:
                event_copy = dict(event)
                # Ensure level field is set
                if "level" not in event_copy:
                    event_copy["level"] = "JV" if key == "jvSchedule2026" else "Varsity"
                events.append(event_copy)

    return events


class IwanamakerError(Exception):
    pass


def run_command(command: list[str], timeout: int = 90) -> subprocess.CompletedProcess:
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout)


def run_iwanamaker_json(command: list[str]) -> dict:
    try:
        result = run_command(command, timeout=90)
    except subprocess.TimeoutExpired as exc:
        raise IwanamakerError(f"Timeout calling iWanamaker: {' '.join(command)}") from exc
    except OSError as exc:
        raise IwanamakerError(f"Could not start iWanamaker command: {exc}") from exc

    stderr_lower = (result.stderr or "").lower()
    stdout = (result.stdout or "").strip()

    if result.returncode != 0:
        raise IwanamakerError(
            f"iWanamaker command failed (exit {result.returncode}): {(result.stderr or stdout or '').strip()[:300]}"
        )
    if any(tok in stderr_lower for tok in ("timeout", "timed out", "connection", "login failed")):
        raise IwanamakerError((result.stderr or stdout or "Unknown iWanamaker error").strip()[:300])
    try:
        return json.loads(stdout)
    except json.JSONDecodeError as exc:
        raise IwanamakerError(f"Invalid JSON from iWanamaker: {stdout[:300]}") from exc


def with_retries(callback, label: str):
    """Retry iWanamaker calls up to ERROR_RETRY_LIMIT times."""
    last_error = None
    for attempt in range(1, ERROR_RETRY_LIMIT + 1):
        try:
            return callback()
        except IwanamakerError as exc:
            last_error = exc
            log(f"iWanamaker error for {label} (attempt {attempt}/{ERROR_RETRY_LIMIT}): {exc}")
    return None  # caller decides whether to alert


def get_edina_events(label: str) -> dict | None:
    return with_retries(
        lambda: run_iwanamaker_json([sys.executable, str(IWANAMAKER_SCRIPT), "--edina-events"]),
        label,
    )


def get_event_detail(event_id, label: str) -> dict | None:
    return with_retries(
        lambda: run_iwanamaker_json([sys.executable, str(IWANAMAKER_SCRIPT), "--event-id", str(event_id)]),
        label,
    )


def normalize_text(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def extract_strings(node, found: list[str]) -> None:
    if isinstance(node, str):
        found.append(node)
    elif isinstance(node, dict):
        for v in node.values():
            extract_strings(v, found)
    elif isinstance(node, list):
        for item in node:
            extract_strings(item, found)


def extract_date_strings(node, found: set[str]) -> None:
    if isinstance(node, str) and re.search(r"\d{4}-\d{2}-\d{2}", node):
        found.add(node[:10])
    elif isinstance(node, dict):
        for v in node.values():
            extract_date_strings(v, found)
    elif isinstance(node, list):
        for item in node:
            extract_date_strings(item, found)


def get_event_id(candidate: dict):
    for key in ("id", "eventId", "event_id"):
        val = candidate.get(key)
        if val is not None:
            return val
    return None


def score_event_candidate(candidate: dict, local_event: dict, target_date: str) -> int:
    """Score how well an iWanamaker candidate matches a local event. Higher = better match."""
    score = 0
    all_strings: list[str] = []
    extract_strings(candidate, all_strings)
    all_text = " ".join(all_strings).lower()
    date_strings: set[str] = set()
    extract_date_strings(candidate, date_strings)

    local_name_norm = normalize_text(local_event.get("name", ""))
    local_course_norm = normalize_text(local_event.get("course", ""))
    local_level = (local_event.get("level") or "").lower()

    if target_date in date_strings:
        score += 5
    for word in local_name_norm.split():
        if len(word) > 3 and word in normalize_text(all_text):
            score += 2
    if local_course_norm and any(
        normalize_text(s) == local_course_norm or local_course_norm in normalize_text(s)
        for s in all_strings
    ):
        score += 3
    if local_level == "jv" and any(tok in all_text for tok in ("jv", "junior varsity", "j.v.")):
        score += 2
    elif local_level == "varsity" and "varsity" in all_text:
        score += 1

    return score


def find_matching_event(edina_events: dict, local_event: dict, target_date: str) -> dict | None:
    candidates = []
    for bucket in ("upcoming", "recent"):
        for candidate in edina_events.get(bucket, []) or []:
            eid = get_event_id(candidate)
            if eid is None:
                continue
            s = score_event_candidate(candidate, local_event, target_date)
            candidates.append((s, candidate))
    if not candidates:
        return None
    best_score, best = max(candidates, key=lambda x: x[0])
    return best if best_score >= 8 else None


def has_actual_scores(event_detail: dict) -> bool:
    """Detect whether iWanamaker has posted real scores for an event.

    Recognizes both legacy field names (score/totalScore/strokes) and the
    current leaderboard-options shape (grossTotal/scoreTotal/grossScore).
    Verified 2026-04-28 against event 209318 (JV Invite @ Heritage Links).
    """
    SCORE_KEYS = (
        "score", "totalScore", "strokes", "scoreDisplay", "roundScore",
        "grossTotal", "scoreTotal", "grossScore",
    )

    def walk(node) -> bool:
        if isinstance(node, dict):
            for k in SCORE_KEYS:
                if k in node:
                    v = node[k]
                    if isinstance(v, (int, float)) and v > 0:
                        return True
                    if isinstance(v, str) and re.search(r"\b\d{2,3}\b", v):
                        return True
            return any(walk(v) for v in node.values())
        if isinstance(node, list):
            return any(walk(item) for item in node)
        return False

    # Either teams or individuals can carry the signal in the new shape.
    individuals = event_detail.get("individuals")
    teams = event_detail.get("teams")
    if individuals and walk(individuals):
        return True
    if teams and walk(teams):
        return True
    return False


def already_published(local_event: dict, event_date: str) -> tuple[bool, str]:
    """R2 idempotency gate: return (True, reason) if scores for this event/round are
    already published to golfData.json.

    Cheap (single JSON parse, zero network, zero LLM tokens). Runs BEFORE any
    iWanamaker auth/fetch in check_event(). When True, the caller reports
    already_published and makes no network call.

    Detection rules (Alfred postmortem, CADDIE-RCA-2026-05-11.md):
      - Best-ball / match-play: event.teamScore truthy in events2026/jvEvents2026
        is the published signal (team-row teamScore is what the renderer shows).
      - Stroke-play single-day: ≥IDEMPOTENCY_MIN_STROKE_PLAYERS distinct Edina
        players have a score entry with matching eventId in playerStats2026.
      - Multi-day: this function is single-round; multi-day events get a
        per-round check in the caller via the day's schedule entry. The
        per-round teamScore on the rounds[] element is the signal.

    Returns (published, reason). Reason is short, log-friendly.
    """
    try:
        data = json.loads(GOLF_DATA_PATH.read_text())
    except Exception as exc:
        # If we can't read golfData.json, don't block — let the normal path run.
        return False, f"could not read golfData.json ({exc})"

    event_id = local_event.get("id")
    # scheduleJsxId is the shorter key stored in playerStats2026[*].scores[].eventId
    # (e.g. '2026-V15'); the full internal id ('2026-2026-05-18-VAR-20') is different.
    jsx_id = local_event.get("scheduleJsxId")
    event_name = local_event.get("name", "")
    if not event_id:
        return False, "local event has no id"

    # Find the matching events2026 / jvEvents2026 record (the one with teamScore).
    events_record = None
    for key in ("events2026", "jvEvents2026"):
        for ev in data.get(key, []) or []:
            if ev.get("id") == event_id or (
                ev.get("name") == event_name and ev.get("dateISO") == event_date
            ):
                events_record = ev
                break
        if events_record:
            break

    # Match-play / best-ball: team-row teamScore is the published signal.
    fmt = (local_event.get("format") or "").lower()
    if not fmt and events_record:
        fmt = (events_record.get("format") or "").lower()
    if fmt in ("matchplay", "bestball"):
        team_score = events_record.get("teamScore") if events_record else None
        if team_score not in (None, "", 0):
            return True, f"{fmt} published (teamScore={team_score})"
        return False, f"{fmt} not yet published (teamScore empty)"

    # Stroke-play: count distinct Edina players with scores for this eventId.
    # Match against BOTH the internal id AND scheduleJsxId — playerStats scores
    # historically store the shorter scheduleJsxId (e.g. '2026-V15'), not the
    # full internal id ('2026-2026-05-18-VAR-20'). The mismatch caused a gate
    # bypass and unnecessary iWanamaker fetch (bug found 2026-05-18).
    matched_id = event_id
    player_score_count = 0
    for player in data.get("playerStats2026", []) or []:
        for s in player.get("scores", []) or []:
            sid = s.get("eventId")
            if sid in (event_id, jsx_id) and isinstance(s.get("score"), int):
                if player_score_count == 0:
                    matched_id = sid  # record which ID actually matched
                player_score_count += 1
                break  # one hit per player is enough
    if player_score_count >= IDEMPOTENCY_MIN_STROKE_PLAYERS:
        return True, f"stroke-play published ({player_score_count} player scores for {matched_id})"

    return False, f"only {player_score_count} player scores for {event_id}/{jsx_id} (need ≥{IDEMPOTENCY_MIN_STROKE_PLAYERS})"


def check_event(local_event: dict, event_date: str, fetch: bool) -> dict:
    name = local_event.get("name", "Unknown event")
    result = {
        "event": name,
        "level": local_event.get("level", "?"),
        "date": event_date,
        "localId": local_event.get("id"),
        "iWanaMakerId": local_event.get("iWanaMakerId"),
    }

    if local_event.get("status") in ("rained_out", "cancelled"):
        result["status"] = "no_scores_expected"
        result["detail"] = f"event is marked {local_event.get('status')}"
        return result

    published, reason = already_published(local_event, event_date)
    result["detail"] = reason
    if published:
        result["status"] = "already_published"
        return result
    if not fetch:
        result["status"] = "not_published_on_site"
        return result

    event_id = local_event.get("iWanaMakerId")
    if event_id is None:
        listing = get_edina_events(name)
        if listing is None:
            result["status"] = "fetch_failed"
            result["detail"] = "could not load the Edina event listing"
            return result
        match = find_matching_event(listing, local_event, event_date)
        if match is None:
            result["status"] = "no_match"
            result["detail"] = "no iWanamaker event matched this name and date; pin iWanaMakerId"
            return result
        event_id = get_event_id(match)
        result["iWanaMakerId"] = event_id
        result["matchedBy"] = "name and date"

    detail = get_event_detail(event_id, name)
    if detail is None:
        result["status"] = "fetch_failed"
        result["detail"] = f"could not load event {event_id}"
        return result

    result["status"] = "scores_live" if has_actual_scores(detail) else "not_posted"
    result["detail"] = f"iWanamaker event {event_id}"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--date", required=True, help="Event date, YYYY-MM-DD")
    parser.add_argument("--level", choices=("varsity", "jv", "both"), default="both")
    parser.add_argument("--no-fetch", action="store_true", help="Only check golfData.json; make no network call")
    args = parser.parse_args()

    events = load_events_for_date(args.date, args.level)
    results = [check_event(ev, args.date, fetch=not args.no_fetch) for ev in events]
    print(json.dumps(results, indent=2))
    return 2 if any(r["status"] == "fetch_failed" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
