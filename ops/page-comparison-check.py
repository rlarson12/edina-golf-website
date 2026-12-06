#!/usr/bin/env python3
"""
page-comparison-check.py: do the pages agree with each other?

Part of the pre-deploy check. Added December 2026 after three data errors were
found on the live site only because someone happened to compare two pages
(playbook section 16):

  - 17 JV rounds were in the player records (Home) but not in the score matrix
    (Stats), so the two pages showed different averages.
  - Four best-ball scores were counted in two players' averages.
  - Every 2025 date label was one day before the date stored beside it.

The site keeps each round in two places and works out averages in two ways:

  Home            reads playerStats<year>[].scores   mean of rounds, 9-hole rounds doubled
  Stats, Roster   read heatmap<year>.playerScores    strokes / holes * 18

This script works both out the way the pages do and fails when they differ.

Checks:
  1. Rounds       every player has the same rounds in the records and the matrix
  2. Averages     Home, Stats and Roster would show the same average (2026 on)
  3. Columns      every scored stroke-play event has its scores in the matrix (2026 on)
  4. Best ball    best-ball rounds are in nobody's records or matrix row
  5. Dates        every date label matches the date stored beside it, no event
                  falls on a Sunday, and every matrix column date is an event date

Exit 0 = the pages agree. Exit 1 = something differs.

Usage:
  python3 ops/page-comparison-check.py [--repo PATH] [--verbose] [--all]
"""
import argparse
import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

REPO_DEFAULT = Path(__file__).resolve().parents[1]

# 2025 uses the un-suffixed keys (players, events, ...). See src/data/seasons.js.
FIRST_SEASON = 2025
# First season whose player records and event player lists use the current
# shapes. 2025 is an archive: Home never shows it, its records use the older
# averaging method, and its event lists spell several names differently.
FIRST_FULL_SEASON = 2026

# Differences Reed knows about that wait for the next publish. Each one is
# printed on every run and does not fail the check. Remove the entry in the
# same change that fixes the data.
KNOWN = {
    "2025 matrix column '06/09 - MSHSL Boys AAA State Championship Day 1' has no event on that date":
        "The 2025 State dates were corrected to June 10 and 11 in December 2026. "
        "The two matrix column labels still read 06/09 and 06/10.",
}

# Dates of events confirmed with Reed to have been played on a Sunday.
# Format: 'YYYY-MM-DD'. Empty: high school golf here does not play Sundays,
# and a Sunday date has always been a slipped date.
SUNDAY_OK = set()

MONTHS = {m: i + 1 for i, m in enumerate(
    "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
LABEL_RE = re.compile(
    r"^([A-Z][a-z]{2}) (\d{1,2})(?:\s*-\s*(?:([A-Z][a-z]{2}) )?(\d{1,2}))?$")
ISO_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
HEADER_RE = re.compile(r"^(\d{2})/(\d{2}) - (.*)$")

failures = defaultdict(list)   # group -> messages, in the order found
known_seen = []
GROUPS = ("Rounds", "Averages", "Score matrix", "Best ball", "Dates")
SHOWN_PER_GROUP = 4


def fail(msg, group):
    """Record a problem. Returns 1 for a real failure, 0 for a known one."""
    if msg in KNOWN:
        known_seen.append(msg)
        return 0
    failures[group].append(msg)
    return 1


def rounds_of(rec):
    """The rounds of a multi-day event. (In 2025 player records, rounds is a count.)"""
    value = rec.get("rounds")
    return [r for r in value if isinstance(r, dict)] if isinstance(value, list) else []


def js_fixed1(x):
    """What JavaScript's x.toFixed(1) shows. Ties round up, as in the browser."""
    return str(Decimal(x).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def iso_of(rec):
    for key in ("dateISO", "date", "eventDate"):
        v = rec.get(key)
        if isinstance(v, str):
            m = ISO_RE.match(v)
            if m:
                return m.group(0)
    return None


def mmdd(iso):
    return f"{iso[5:7]}/{iso[8:10]}"


def seasons_in(data):
    out = []
    for key in data:
        m = re.fullmatch(r"heatmap(\d{4})?", key)
        if m:
            sfx = m.group(1) or ""
            out.append((int(sfx) if sfx else FIRST_SEASON, sfx))
    return sorted(out)


def lists(data, sfx, *names):
    out = []
    for n in names:
        out += [r for r in (data.get(f"{n}{sfx}") or []) if isinstance(r, dict)]
    return out


# ---------------------------------------------------------------- averages

def holes_lookup(events):
    """Mirror of eventInfoMap / getEventHoles in Stats.jsx and Roster.jsx."""
    info = {}
    for e in events:
        if e.get("name"):
            info[e["name"].lower()] = e.get("holes") or 18

    def holes(header):
        name = re.sub(r"^\d{2}/\d{2} - ", "", header or "").lower()
        if name in info:
            return info[name]
        for key in info:
            if key.startswith(name) or name.startswith(key):
                return info[key]
        return 18
    return holes


def matrix_average(scores, headers, holes):
    """Stats.jsx calculateWeightedAverage and Roster.jsx playerAveragesMap."""
    strokes = total_holes = 0
    for i, s in enumerate(scores):
        if s is not None and s > 0:
            strokes += s
            total_holes += holes(headers[i] if i < len(headers) else "")
    return (strokes / total_holes) * 18 if total_holes else None


def records_average(score_entries):
    """Home.jsx calculateLeaderboard: mean of rounds, a score under 50 doubled."""
    vals = [e["score"] for e in score_entries if isinstance(e.get("score"), (int, float))]
    if not vals:
        return None
    return sum(v * 2 if v < 50 else v for v in vals) / len(vals)


def entry_date(entry, id_dates):
    iso = iso_of(entry)
    if iso:
        return iso
    eid = entry.get("eventId") or ""
    m = ISO_RE.search(eid)
    if m:
        return m.group(0)
    return id_dates.get(eid)


def entry_name(entry, id_names=None):
    return (entry.get("event") or entry.get("eventName")
            or (id_names or {}).get(entry.get("eventId"))
            or entry.get("eventId") or "unnamed event")


def check_season(data, year, sfx, verbose):
    hm = data.get(f"heatmap{sfx}") or {}
    headers = hm.get("eventHeaders") or []
    rows = {r["name"]: r.get("scores") or [] for r in hm.get("playerScores") or []}
    records = {p["name"]: p.get("scores") or [] for p in lists(data, sfx, "playerStats")}
    events = lists(data, sfx, "events", "jvEvents")
    scheds = lists(data, sfx, "schedule", "jvSchedule")
    holes = holes_lookup(events)

    id_dates, id_names = {}, {}
    for rec in events + scheds:
        iso = iso_of(rec)
        label = rec.get("name") or rec.get("event")
        for key in ("id", "scheduleJsxId"):
            if rec.get(key) and iso:
                id_dates[rec[key]] = iso
            if rec.get(key) and label:
                id_names[rec[key]] = label
        for rnd in rounds_of(rec):
            if rnd.get("id") and iso_of(rnd):
                id_dates[rnd["id"]] = iso_of(rnd)

    cols_by_date = defaultdict(list)
    for i, h in enumerate(headers):
        m = HEADER_RE.match(h)
        if m:
            cols_by_date[f"{m.group(1)}/{m.group(2)}"].append(i)
        else:
            fail(f"{year} matrix column '{h}' does not start with a date (MM/DD - name)", "Score matrix")

    for name, scores in rows.items():
        if len(scores) != len(headers):
            fail(f"{year} {name}: matrix row has {len(scores)} scores for {len(headers)} columns", "Score matrix")

    # 1. Rounds: the records and the matrix hold the same scores for each player.
    rounds_bad = 0
    for name in sorted(set(rows) | set(records)):
        mat = [(headers[i] if i < len(headers) else "?", s)
               for i, s in enumerate(rows.get(name, [])) if s is not None and s > 0]
        rec = [e for e in records.get(name, []) if isinstance(e.get("score"), (int, float))]
        only_rec = Counter(e["score"] for e in rec) - Counter(s for _, s in mat)
        only_mat = Counter(s for _, s in mat) - Counter(e["score"] for e in rec)
        if not only_rec and not only_mat:
            continue
        rounds_bad += 1
        parts = []
        left = Counter(only_rec)
        for e in rec:
            if left[e["score"]] > 0:
                left[e["score"]] -= 1
                d = entry_date(e, id_dates)
                parts.append(f"{e['score']} on {mmdd(d) if d else 'an unknown date'} ({entry_name(e, id_names)}) "
                             f"is in the player records (Home) but not the score matrix (Stats)")
        left = Counter(only_mat)
        for h, s in mat:
            if left[s] > 0:
                left[s] -= 1
                parts.append(f"{s} in matrix column '{h}' (Stats) is not in the player records (Home)")
        for p in parts:
            fail(f"{year} {name}: {p}", "Rounds")

    # 2. Averages: what each page would show, to one decimal.
    avg_bad = 0
    compared = 0
    if year >= FIRST_FULL_SEASON:
        for name in sorted(set(rows) | set(records)):
            a = matrix_average(rows.get(name, []), headers, holes)
            b = records_average(records.get(name, []))
            if a is None and b is None:
                continue
            compared += 1
            sa = js_fixed1(a) if a is not None else "none"
            sb = js_fixed1(b) if b is not None else "none"
            if verbose:
                print(f"     {year} {name:24} Home {sb:>6}   Stats/Roster {sa:>6}")
            if sa != sb:
                avg_bad += 1
                why = ""
                same_rounds = (Counter(s for s in rows.get(name, []) if s) ==
                               Counter(e["score"] for e in records.get(name, [])
                                       if isinstance(e.get("score"), (int, float))))
                if same_rounds:
                    why = (" The rounds are the same on both pages, so the two formulas differ: "
                           "Home doubles a 9-hole round and averages rounds, Stats and Roster "
                           "divide strokes by holes.")
                fail(f"{year} {name}: Home would show {sb}, Stats and Roster would show {sa}.{why}", "Averages")

    # 3. Columns: each scored stroke-play event has its scores in the matrix.
    col_bad = 0
    events_checked = 0
    if year >= FIRST_FULL_SEASON:
        for e in events:
            if e.get("format") in ("bestball", "matchplay"):
                continue
            scored = [p for p in e.get("players") or []
                      if isinstance(p, dict) and isinstance(p.get("score"), (int, float))]
            iso = iso_of(e)
            if not scored or not iso:
                continue
            events_checked += 1
            cols = cols_by_date.get(mmdd(iso), [])
            missing = [p for p in scored
                       if not any(i < len(rows.get(p["name"], [])) and rows[p["name"]][i] == p["score"]
                                  for i in cols)]
            if not missing:
                continue
            col_bad += 1
            label = f"{year} {e.get('name')} ({mmdd(iso)})"
            if not cols:
                fail(f"{label}: the score matrix has no column on that date, "
                     f"so {len(scored)} scores are missing from Stats", "Score matrix")
            else:
                who = ", ".join(f"{p['name']} {p['score']}" for p in missing[:8])
                more = f" and {len(missing) - 8} more" if len(missing) > 8 else ""
                fail(f"{label}: {len(missing)} of {len(scored)} scores are not in the "
                     f"score matrix: {who}{more}", "Score matrix")

    # 4. Best ball: those rounds are in nobody's average.
    bb_bad = 0
    bb_events = [e for e in events + scheds if e.get("format") == "bestball"]
    bb_names = set()
    bb_players = defaultdict(set)   # date -> players in a best-ball pair that day
    for e in bb_events:
        base = re.sub(r"\s+(day|round)\s*\d+$", "", (e.get("name") or e.get("event") or ""),
                      flags=re.I).strip().lower()
        if base:
            bb_names.add(base)
        days = [e] + rounds_of(e)
        for day in days:
            iso = iso_of(day)
            for pair in day.get("pairs") or []:
                for pl in (pair.get("players") or []) if isinstance(pair, dict) else []:
                    if iso and isinstance(pl, str):
                        bb_players[iso].add(pl)
    for name, entries in records.items():
        for e in entries:
            if e.get("counting") is False or not isinstance(e.get("score"), (int, float)):
                continue
            d = entry_date(e, id_dates)
            ename = entry_name(e, id_names).lower()
            by_name = any(ename.startswith(b) for b in bb_names)
            by_pair = d is not None and name in bb_players.get(d, ())
            if by_name or by_pair:
                bb_bad += 1
                fail(f"{year} {name}: {e['score']} on {mmdd(d) if d else 'an unknown date'} "
                     f"({entry_name(e, id_names)}) is a best-ball round counted in his average", "Best ball")
    for iso, names in bb_players.items():
        for name in sorted(names):
            for i in cols_by_date.get(mmdd(iso), []):
                s = rows.get(name, [])[i] if i < len(rows.get(name, [])) else None
                if s:
                    bb_bad += 1
                    fail(f"{year} {name}: {s} in matrix column '{headers[i]}' is on a day he "
                         f"played best ball, so it counts a best-ball round in his average", "Best ball")

    # 5c. Matrix column dates are event dates.
    season_dates = set()
    for rec in events + scheds + lists(data, sfx, "seasonResults"):
        iso = iso_of(rec)
        if iso:
            season_dates.add(mmdd(iso))
        for rnd in rounds_of(rec):
            if iso_of(rnd):
                season_dates.add(mmdd(iso_of(rnd)))
    hdr_bad = 0
    for h in headers:
        m = HEADER_RE.match(h)
        if m and f"{m.group(1)}/{m.group(2)}" not in season_dates:
            hdr_bad += fail(f"{year} matrix column '{h}' has no event on that date", "Dates")

    players_n = len(set(rows) | set(records))
    note = "" if year >= FIRST_FULL_SEASON else "  (archive season: rounds and dates only)"
    print(f"\n{year} season: {players_n} players, {len(headers)} matrix columns{note}")
    line("Rounds match in the player records and the score matrix", rounds_bad)
    if year >= FIRST_FULL_SEASON:
        line(f"Home, Stats and Roster show the same average ({compared} players compared)", avg_bad)
        line(f"Every scored event is in the score matrix ({events_checked} events)", col_bad)
    line(f"Best-ball rounds are in nobody's average ({len(bb_events)} best-ball records)", bb_bad)
    line("Every matrix column date is an event date", hdr_bad)


def line(text, bad):
    print(f"  {'✅' if not bad else '❌'} {text}" + (f": {bad} problem(s)" if bad else ""))


# ------------------------------------------------------------------- dates

def label_dates(label, year):
    """'May 2-3' or 'Apr 30-May 1' -> (start date, end date or None)."""
    m = LABEL_RE.match(label.strip())
    if not m:
        return None
    start = datetime.date(year, MONTHS[m.group(1)], int(m.group(2)))
    end = None
    if m.group(4):
        end = datetime.date(year, MONTHS[m.group(3) or m.group(1)], int(m.group(4)))
    return start, end


def check_label(where, label, iso, end_iso=None):
    """One date label against the date stored beside it. Returns problems found."""
    day = datetime.date.fromisoformat(iso)
    parsed = None
    try:
        parsed = label_dates(label, day.year)
    except (KeyError, ValueError):
        parsed = None
    if parsed is None:
        fail(f"{where}: cannot read the date label '{label}'", "Dates")
        return 1
    start, end = parsed
    bad = 0
    if start != day:
        bad += 1
        fail(f"{where}: the label says '{label}' but the stored date is "
             f"{day.strftime('%a %b')} {day.day}, {day.year}", "Dates")
    if end_iso and end and end != datetime.date.fromisoformat(end_iso):
        bad += 1
        e = datetime.date.fromisoformat(end_iso)
        fail(f"{where}: the label '{label}' ends on a different day than the last "
             f"stored round, {e.strftime('%b')} {e.day}", "Dates")
    return bad


def check_sunday(where, iso, seen):
    if iso in SUNDAY_OK or (where, iso) in seen:
        return 0
    seen.add((where, iso))
    if datetime.date.fromisoformat(iso).weekday() == 6:
        fail(f"{where}: {iso} is a Sunday. Dates here have slipped a day before. "
             f"Confirm with Reed, then add the date to SUNDAY_OK in this script", "Dates")
        return 1
    return 0


def check_dates(data, repo):
    labels = bad = 0
    seen = set()
    for key, value in data.items():
        if not isinstance(value, list):
            continue
        for rec in value:
            if not isinstance(rec, dict):
                continue
            what = rec.get("name") or rec.get("event") or rec.get("eventName") or rec.get("id") or "entry"
            where = f"{key}: {what}"
            a, b = rec.get("date"), rec.get("dateISO")
            if isinstance(a, str) and isinstance(b, str) and a[:10] != b[:10]:
                bad += 1
                fail(f"{where}: date is {a[:10]} but dateISO is {b[:10]}", "Dates")
            iso = iso_of(rec)
            rounds = rounds_of(rec)
            last = iso_of(rounds[-1]) if rounds else None
            if iso:
                bad += check_sunday(where, iso, seen)
                if isinstance(rec.get("dateFormatted"), str):
                    labels += 1
                    bad += check_label(where, rec["dateFormatted"], iso, last)
            for r in rounds:
                r_iso = iso_of(r)
                if not r_iso:
                    continue
                r_where = f"{where}, round {r.get('round', '?')}"
                bad += check_sunday(r_where, r_iso, seen)
                if isinstance(r.get("dateFormatted"), str):
                    labels += 1
                    bad += check_label(r_where, r["dateFormatted"], r_iso)

    # The pages' own schedule lists (playbook section 8).
    pair_re = re.compile(
        r"\bdate:\s*'(\d{4}-\d{2}-\d{2})'(?:,\s*endDate:\s*'(\d{4}-\d{2}-\d{2})')?"
        r",\s*dateFormatted:\s*'([^']*)'")
    for rel in ("src/pages/Schedule.jsx", "src/pages/Home.jsx"):
        path = repo / rel
        if not path.exists():
            bad += 1
            fail(f"{rel} not found, so its date labels were not checked", "Dates")
            continue
        src = path.read_text()
        total = len(re.findall(r"\bdateFormatted:\s*'", src))
        found = list(pair_re.finditer(src))
        if len(found) != total:
            bad += 1
            fail(f"{rel}: {total} date labels in the file but only {len(found)} could be read "
                 f"beside a date. Update the pattern in ops/page-comparison-check.py", "Dates")
        for m in found:
            line_no = src.count("\n", 0, m.start()) + 1
            where = f"{rel} line {line_no}"
            labels += 1
            bad += check_label(where, m.group(3), m.group(1), m.group(2))
            bad += check_sunday(where, m.group(1), seen)

    print("\nDates, all seasons")
    line(f"Every date label matches the date stored beside it ({labels} labels), "
         f"and no event is on a Sunday", bad)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", type=Path, default=REPO_DEFAULT)
    ap.add_argument("--verbose", action="store_true", help="print every player's two averages")
    ap.add_argument("--all", action="store_true", help="list every problem, not the first few of each kind")
    args = ap.parse_args()

    data_path = args.repo / "src/data/golfData.json"
    data = json.loads(data_path.read_text())

    print("=== Page comparison check: do Home, Stats, Roster and Schedule agree? ===")
    seasons = seasons_in(data)
    if not seasons:
        print("❌ No heatmap keys found in golfData.json. Nothing was compared.")
        return 1
    for year, sfx in seasons:
        check_season(data, year, sfx, args.verbose)
    check_dates(data, args.repo)

    if known_seen:
        print("\nKnown, waiting for the next publish (does not fail the check):")
        for k in known_seen:
            print(f"  ⏳ {k}\n     {KNOWN[k]}")
    for k in KNOWN:
        if k not in known_seen:
            fail(f"A KNOWN entry no longer happens. Remove it from ops/page-comparison-check.py: {k}", "Dates")

    print()
    total = sum(len(v) for v in failures.values())
    if total:
        print(f"❌ PAGES DISAGREE: {total} problem(s). Run with --all to list every one.")
        for group in GROUPS:
            msgs = failures.get(group) or []
            if not msgs:
                continue
            limit = len(msgs) if args.all else SHOWN_PER_GROUP
            print(f"  {group} ({len(msgs)}):")
            for m in msgs[:limit]:
                print(f"    ❌ {m}")
            if len(msgs) > limit:
                print(f"    ... and {len(msgs) - limit} more")
        return 1
    print("✅ The pages agree: same rounds, same averages, dates match.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
