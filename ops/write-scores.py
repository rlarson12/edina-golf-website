#!/usr/bin/env python3
import re
"""
write-scores.py — Write event scores to golfData.json correctly.
Handles all 4 arrays in the right order. Prevents the wrong-array mistakes from Apr 20.

Usage:
    python3 ops/write-scores.py --event <event_json_file>

Event JSON format (see below). After running, always run smoke-test.py before deploying.
"""

import json, sys, os, argparse
from datetime import datetime

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = f"{REPO}/src/data/golfData.json"

"""
EVENT JSON FORMAT:
{
  "scheduleId": "2026-JV0",           // Schedule.jsx hardcoded ID — REQUIRED
  "eventId": "2026-2026-04-21-JV-2",  // jvEvents2026 id — REQUIRED
  "level": "jv",                       // "varsity" or "jv"
  "date": "2026-04-21",               // YYYY-MM-DD
  "dateFormatted": "Apr 21",
  "name": "JV Invitational",
  "course": "Heritage Links Golf Course",
  "par": 72,
  "holes": 18,
  "teamScore": 315,                    // number
  "teamFinish": "2nd of 6",            // string
  "teamResult": null,                  // for matchplay only
  "format": "stroke",                  // "stroke" or "matchplay"
  "players": [
    {
      "name": "Drew Schiena",
      "score": 74,
      "position": 1,
      "individualFinish": "T2nd"
    }
  ],
  "scorecards": [
    {
      "playerName": "Drew Schiena",
      "courseName": "Heritage Links Golf Course",
      "par": [4,4,3,5,4,3,4,5,4,4,3,5,4,4,3,5,4,4],
      "scores": [4,4,3,5,4,3,5,5,4,5,3,5,4,4,3,5,4,4],
      "total": 74
    }
  ]
}
"""

def load_data():
    with open(DATA) as f:
        return json.load(f)

def save_data(d):
    with open(DATA, 'w') as f:
        json.dump(d, f, indent=2)
    print(f"✅ Saved {DATA}")

def verify_par_from_scorecards(event):
    """R3 par-verification gate (added 2026-05-11 per Alfred postmortem).

    Before writing ANY toPar value to golfData.json, the par claimed on the
    event MUST equal the sum of par-by-hole on a scorecard pulled from
    iWanamaker. Course-default par lies (Oak Ridge: nominal 72, men's tees 70).
    Fail closed: if no scorecards provided, raise. If any scorecard's
    sum(par_holes) disagrees with event['par'], raise with the diff.

    The only safe time to skip is if event['par'] is None AND no toPar values
    are computed downstream — but that path is rare and explicit.
    """
    claimed_par = event.get('par')
    scorecards = event.get('scorecards', []) or []
    if claimed_par is None:
        # No par claimed — nothing to verify, but warn loudly.
        print("⚠️  event['par'] is None — par-verification SKIPPED (downstream toPar values may be wrong)")
        return
    if not scorecards:
        raise AssertionError(
            f"R3 PAR-VERIFICATION FAILED: event['par']={claimed_par} but no scorecards provided.\n"
            f"Pull at least one scorecard via iwanamaker-fetch.py --scorecards "
            f"before writing scores. Course-default par is NOT trusted."
        )
    for sc in scorecards:
        if len(sc.get('par', [])) != 18:
            continue  # skip 9-hole or malformed scorecards
        sc_par_sum = sum(sc['par'])
        if sc_par_sum != claimed_par:
            raise AssertionError(
                f"R3 PAR-VERIFICATION FAILED: event['par']={claimed_par} but "
                f"scorecard for {sc.get('playerName','?')} sums to par {sc_par_sum} "
                f"(holes: {sc['par']}). One of them is wrong. Fix before writing."
            )
    print(f"✅ R3 par-verification: event['par']={claimed_par} confirmed against "
          f"{len([s for s in scorecards if len(s.get('par',[]))==18])} scorecard(s)")


def write_event(d, event):
    # R3 gate: verify par before ANY write. Fail closed.
    verify_par_from_scorecards(event)

    # PARTIAL-ROUND SAFEGUARD (Alfred 2026-05-12 canonical rule):
    # When an event is Day-1-only of a multi-day (event will be re-written when
    # R2 posts), individualFinish and teamFinish MUST be null. A finish position
    # before the event is final is a lie (player could be 1st after R1 and 8th
    # after R2). This is defense-in-depth: even if a caller mistakenly passes
    # 'individualFinish: "1st"' on a partial round, the writer strips it.
    #
    # Signal that an event is partial:
    #   - event['partial'] = True (explicit flag), OR
    #   - event['round'] < event['totalRounds'] (e.g. round=1, totalRounds=2)
    is_partial = bool(event.get('partial')) or (
        event.get('round') is not None
        and event.get('totalRounds') is not None
        and event['round'] < event['totalRounds']
    )
    if is_partial:
        stripped = 0
        if event.get('teamFinish') is not None:
            print(f"⚠️  Partial round: stripping teamFinish='{event.get('teamFinish')}'")
            event['teamFinish'] = None
            stripped += 1
        for p in event.get('players', []) or []:
            if p.get('individualFinish'):
                print(f"⚠️  Partial round: stripping {p.get('name')}.individualFinish='{p.get('individualFinish')}'")
                p['individualFinish'] = None
                stripped += 1
        for t in event.get('teams', []) or []:
            if t.get('teamFinish') is not None:
                print(f"⚠️  Partial round: stripping team[{t.get('teamName')}].teamFinish='{t.get('teamFinish')}'")
                t['teamFinish'] = None
                stripped += 1
            for p in t.get('players', []) or []:
                if p.get('individualFinish'):
                    print(f"⚠️  Partial round: stripping {p.get('name')}.individualFinish='{p.get('individualFinish')}' (nested)")
                    p['individualFinish'] = None
                    stripped += 1
        if stripped:
            print(f"✅ Partial-round safeguard: stripped {stripped} stale finish field(s). Finishes are only valid on the final round.")

    level = event['level']  # 'varsity' or 'jv'
    array_key = 'events2026' if level == 'varsity' else 'jvEvents2026'
    schedule_id = event['scheduleId']
    event_id = event['eventId']
    date_str = event['date']  # YYYY-MM-DD

    # 1. Update events2026 / jvEvents2026
    arr = d.get(array_key, [])
    existing = next((e for e in arr if e['id'] == event_id), None)
    if existing:
        existing['teamScore'] = event.get('teamScore')
        existing['teamFinish'] = event.get('teamFinish')
        existing['teamResult'] = event.get('teamResult')
        existing['players'] = event.get('players', [])
        print(f"✅ Updated {array_key}[{event_id}]")
    else:
        arr.append({
            'id': event_id,
            'date': f"{date_str}T00:00:00.000Z",
            'dateFormatted': event['dateFormatted'],
            'dateISO': date_str,
            'name': event['name'],
            'level': level.capitalize(),
            'course': event['course'],
            'par': event['par'],
            'holes': event['holes'],
            'teamScore': event.get('teamScore'),
            'teamFinish': event.get('teamFinish'),
            'teamResult': event.get('teamResult'),
            'format': event.get('format', 'stroke'),
            'players': event.get('players', [])
        })
        d[array_key] = arr
        print(f"✅ Added {array_key}[{event_id}]")

    # 2. Update scorecards2026
    # Supports single-day (eventDate = date_str) and multi-day (each scorecard has its own date)
    scorecards = d.get('scorecards2026', [])

    for sc in event.get('scorecards', []):
        # Multi-day: scorecard may specify its own date (round date)
        sc_date = sc.get('eventDate', date_str)
        assert re.match(r'^\d{4}-\d{2}-\d{2}$', sc_date), f"eventDate must be YYYY-MM-DD, got '{sc_date}'"
        assert len(sc['par']) == 18, f"par must be 18 holes for {sc['playerName']}"
        assert len(sc['scores']) == 18, f"scores must be 18 holes for {sc['playerName']}"
        assert sc['total'] == sum(sc['scores']), f"total={sc['total']} != sum={sum(sc['scores'])} for {sc['playerName']}"

        # Remove existing entry for this player+date (avoid dupes)
        scorecards = [s for s in scorecards if not (s['playerName'] == sc['playerName'] and s['eventDate'] == sc_date)]
        scorecards.append({
            'playerName': sc['playerName'],
            'eventDate': sc_date,
            'eventName': event['name'],
            'round': sc.get('round', 1),
            'courseName': sc['courseName'],
            'par': sc['par'],
            'scores': sc['scores'],
            'total': sc['total']
        })
        print(f"✅ Scorecard: {sc['playerName']} R{sc.get('round',1)} {sc_date} {sc['total']}")
    d['scorecards2026'] = scorecards

    # 3. Update playerStats2026
    stats = d.get('playerStats2026', [])
    for p in event.get('players', []):
        player_stat = next((x for x in stats if x['name'] == p['name']), None)
        if not player_stat:
            player_stat = {'name': p['name'], 'team': level, 'scores': []}
            stats.append(player_stat)
            print(f"✅ Created playerStats2026[{p['name']}]")

        # Ensure team is set
        if player_stat.get('team') not in ('varsity', 'jv'):
            player_stat['team'] = level
            print(f"✅ Set team={level} for {p['name']}")

        # Remove existing score for this scheduleId (avoid dupes)
        player_stat['scores'] = [s for s in player_stat.get('scores', []) if s['eventId'] != schedule_id]
        # Per partial-round safeguard above: individualFinish is None on a partial
        # round. Use None (not empty string) so the field is semantically empty.
        fin = p.get('individualFinish')
        if is_partial:
            fin = None
        player_stat['scores'].append({
            'eventId': schedule_id,   # Schedule.jsx hardcoded ID
            'score': p['score'],
            'individualFinish': fin if fin else None
        })
        print(f"✅ playerStats2026[{p['name']}] score={p['score']} eventId={schedule_id}")

    d['playerStats2026'] = stats

    # 4. Sync teamScore + teamFinish to schedule2026 / jvSchedule2026
    # This eliminates the dual-update requirement: write-scores.py is now
    # the single source of truth for score fields. Schedule.jsx reads from
    # these arrays via golfData.json. The scheduleId is the join key.
    if not is_partial:  # Only write final results to schedule
        sched_key = 'jvSchedule2026' if level == 'jv' else 'schedule2026'
        sched_arr = d.get(sched_key, [])
        # Try by scheduleId first (works for JV where IDs are shared with Schedule.jsx).
        # Fall back to eventId (works for varsity where schedule2026 uses timestamp-based IDs).
        sched_entry = next((e for e in sched_arr if e['id'] == schedule_id), None)
        if not sched_entry:
            sched_entry = next((e for e in sched_arr if e['id'] == event_id), None)
        if sched_entry is not None:
            # Schedule.jsx calls String.prototype.includes on teamScore — MUST be string.
            # If event['teamScore'] is a number, format with par delta where par is known.
            # If both score and par-baseline are known, render as 'NNN (+/-D)' / 'NNN (E)'.
            ts = event.get('teamScore')
            if ts is not None and not isinstance(ts, str):
                par = sched_entry.get('par') or event.get('par')
                holes = sched_entry.get('holes', event.get('holes', 18))
                # Team baseline = par * 4 (top-4 of 5 scorers) for stroke play
                if par and not event.get('format') in ('matchplay', 'bestball'):
                    par_total = par * 4
                    diff = ts - par_total
                    if diff == 0:
                        ts = f"{ts} (E)"
                    else:
                        sign = '+' if diff > 0 else '-'
                        ts = f"{ts} ({sign}{abs(diff)})"
                else:
                    ts = str(ts)
            sched_entry['teamScore'] = ts
            sched_entry['teamFinish'] = event.get('teamFinish')
            if event.get('teamResult'):  # matchplay
                sched_entry['teamResult'] = event['teamResult']
            # Store scheduleJsxId so Schedule.jsx overlay can find this entry by schedule2026 id
            if sched_entry.get('id') != schedule_id:
                sched_entry['scheduleJsxId'] = schedule_id
            print(f"✅ {sched_key}[{sched_entry['id']}].teamScore={event.get('teamScore')}")
        else:
            print(f"⚠️  {sched_key} has no entry with id={schedule_id} or {event_id} — Schedule.jsx inline array will need manual update")
        d[sched_key] = sched_arr

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--event', required=True, help='Path to event JSON file')
    parser.add_argument('--dry-run', action='store_true', help='Print what would happen without writing')
    args = parser.parse_args()

    with open(args.event) as f:
        event = json.load(f)

    d = load_data()

    if args.dry_run:
        print("DRY RUN — no changes written")
        print(f"Would write: level={event['level']} date={event['date']} team={event.get('teamScore')} players={len(event.get('players',[]))} scorecards={len(event.get('scorecards',[]))}")
        return

    write_event(d, event)
    save_data(d)
    print(f"\nNext: run smoke-test.py, then build and deploy")

if __name__ == '__main__':
    main()
