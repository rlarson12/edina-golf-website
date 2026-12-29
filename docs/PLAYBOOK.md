# Edina Boys Golf: Operating Playbook

Last updated: 2026-12-28. Entries in Standing decisions and Open Items carry their own dates, and adding one does not change this line.

This is the one current operating document for edinaboysgolf.com. It replaces the
2026 docs that were written for the OpenClaw agents (SCORE-UPDATE-RUNBOOK,
DATA-ARCHITECTURE, AGENT-RULES, OPERATING-INSTRUCTIONS, HORNET-FAIRWAY-PROMPT,
PHOTO-RULES, CADDIE-RCA-2026-05-11, SITE-MANAGEMENT, IWANAMAKER-WORKFLOW).
If any other document disagrees with this one, this one wins.

Part 1 is how the site runs. Part 2 is reference. Part 3 is history.

---

# Part 1: How the site runs

## Standing decisions

Reed made each of these. Do not reopen one unless he does, or a new fact
contradicts it; then name the decision and the fact. A decision is added here
only when Reed made it in his own words or on a card, with its date. This repo
is public: no contact details and no costs in this section.

1. **Hosting stays on Netlify.** No move to another host. Which Netlify plan
   to use is still decided before each season (section 2). December 5, 2026.
2. **Stats has one combined leaderboard.** It opens on all players, with
   Varsity and JV as filters on the same board. It is not split into two
   boards, because players cross between varsity and JV events. December 2026.
3. **Best-ball rounds never count in anyone's scoring average.**
   December 2026. Section 7, rule 10.
4. **Chase Larson is listed first when two averages tie to the tenth.**
   December 6, 2026. Section 10, "Scoring averages".
5. **Every schedule lists oldest to newest.** December 6, 2026. Section 13.
6. **The main tabs show the current season only.** Schedule, Stats and Roster
   show the current season. Every older season is on Past Seasons. No season's
   data is deleted. A finished season comes off the main tabs in the first
   offseason publish. December 6, 2026. Section 13.
7. **No posed team pictures on the main pages.** That covers page headers,
   photo bands and Home. Scene and detail shots only. December 6, 2026.
   Section 12.
8. **"Chasing 11" is retired.** The Home headline is "Edina Boys Golf" until
   the coach and captains choose a 2027 motto. No motto is invented.
   December 6, 2026.
9. **No weekly recap articles.** None is written or published unless Reed
   asks. December 2026. Section 4.3.
10. **Parents are shown by name only.** No phone numbers or email addresses
    for parents on the site or in the repo. December 5, 2026.

## Open Items

What is waiting, who it waits on, and the date it was added. Remove an item
when it is done. This repo is public: no contact details and no costs.

### Riding with the next planned publish

- Search descriptions still say 2026 and name a head coach (`netlify/edge-functions/prerender.js`, lines 21 to 41). Added December 20, 2026.
- Home's pre-season numbers row says "Est. 1956" (`src/pages/Home.jsx`, line 113). The credential line on the same page says "Est. 1954". Added December 20, 2026.
- The 2025 State columns in the score matrix still read 06/09 and 06/10 (section 5). Added December 20, 2026.
- Home and Stats use two averaging formulas; Home moves to the per-hole method (section 5). Added December 20, 2026.

### Waiting on Reed

- After the 2027 season: hand the site to its next manager, or shut it down if nobody can take it on. Reed raised this on December 29, 2026. Not decided, and not started before the season ends unless he asks. Added December 29, 2026.
- The domain edinaboysgolf.com is registered at Namecheap in Reed's own account and expires January 29, 2029 (read December 29, 2026 in Namecheap's annual contact reminder). Whether auto-renew is on is not known; Reed has been asked to check. A handoff would need the domain transferred to the next manager. Added December 29, 2026.

### Waiting on the coach

- Nothing recorded yet.

## 1. Rules that override everything

1. **Reed Larson runs the website and its data. He is not the coach.** "Ask Reed" means him. Coaching decisions belong to the coaching staff.
2. **Nothing reaches `main` without Reed's yes, with one exception.** `main` auto-deploys to the live site. All work happens on a branch. Any permission in an older document to push, publish, or act without asking is void. The exception, in Reed's words of December 20, 2026: "Claude may merge to main without asking only when the diff touches docs/PLAYBOOK.md and nothing else, and every changed line is inside Open Items or is a new entry in Standing decisions that quotes what I said in that session. Changing or removing an existing standing decision, or any other part of the playbook, needs my yes. After each such merge, check that the live site did not redeploy, and say in the report what was merged and what the check showed." Such a merge is still a pull request merged on GitHub, never a direct push. Read the whole diff first, including for anything rule 5 keeps out of this public repo. Section 2, rule 4 says how to check that the live site did not redeploy.
3. **The weekly recaps are retired** (section 4.3). None is written or published unless Reed asks.
4. **Recaps do not force a mention of every player.** See section 11.
5. **This repo is public.** No credentials, tokens, chat IDs, or personal contact details go in. The secret scan runs before every commit and is part of the pre-deploy check.
6. **Roster team assignments are locked.** A player's varsity or JV designation never changes without Reed's explicit confirmation, no matter which event he played in.
7. **iWanamaker is the source of truth** for schedule, scores, tee times, and scorecards. Nothing is inferred or invented: not weather, not conditions, not postseason qualification.
8. **One production deploy per event night.** See section 2.
9. **Say what you checked.** Label claims VERIFIED (read it or ran it) or INFERRED. Never report something as done without checking the result.
10. **Photos are reviewed on the page before Reed sees them.** Every new, replaced or re-cropped photo is looked at on the built site at phone, tablet, laptop and wide widths, and fixed until all four pass. See section 12, Part 5.
11. **A plan is not a yes.** A plan document, a note from an earlier session, or a label on a preview is not Reed's approval of what visitors will see. Run the start check (section 4.4) before building anything bigger than a score update.
12. **Design calls are Reed's, and he hears them before the publish question.** Anything that differs from the rest of the site on purpose, and any design choice he did not ask for, is asked as its own question first. The same part looks the same on every page unless he approved the difference.
13. **Run the publish check before asking Reed to publish.** Section 2.1.

Always ask Reed before:

- removing an event from the schedule
- adding a player who is not on the roster
- setting an event to `counting: false`
- changing the rankings or tie-break order
- any structural or design change to the site
- posting a score that looks wrong (a player 20 or more strokes over his average, a team total that seems off)

## 2. Deploy budget

Facts, checked against Netlify's pricing docs in November 2026:

- The site is on Netlify's Free plan: 300 credits a month, hard limit.
- Every successful production deploy costs 15 credits. That is 20 production deploys a month at most.
- Bandwidth and web requests draw on the same 300 credits.
- Deploy previews and branch deploys are free.

What happened in 2026: 64 production deploys in under three weeks used 960 credits and took the site down until add-on credits were bought. May 2026 had 16 event dates.

Rules:

1. **One merge to `main` per event night**, covering every event played that day, varsity and JV together. Never one per event, never one per fix.
2. **Photos and fixes ship with a score deploy** whenever the timing allows.
3. **Corrections are batched.** If a deploy is wrong, find every problem before the next merge. In 2026 one bug was fixed in three separate deploys in one night.
4. **Docs and ops changes do not start a build.** `ops/netlify-ignore.sh` skips the build when a push touches only `docs/`, `ops/`, `.githooks/`, or markdown. Netlify skipped both docs-only merges on December 6, 2026. The script builds whenever it cannot prove the change is docs only, for example when Netlify has no stored copy of the last built commit. That happened on December 28, 2026: a docs-only merge built and deployed when the last production build was 22 days old, and a second one merged 14 minutes later did not. When the last production build is more than about two weeks old, tell Reed before any docs-only merge that it may deploy, including a merge under section 1, rule 2. After any docs-only merge, check that the live site did not redeploy: read the id of Netlify's current production deploy before the merge and again a few minutes after, and confirm it is the same.
5. **Never deploy with the Netlify CLI.** Deploys happen only through a merge to `main`.
6. Review work on a deploy preview (free) before it merges.
7. **A correction deploy carries only the correction.** On December 6, 2026 the fix for a wrong season went out ten minutes after Reed reported it, with a new design change attached (taller banners). That change then needed its own correction. A new design change goes through the full publish check or waits for the next planned publish.
8. **One open pull request per publish, with one owner.** Check open pull requests before starting any site change, and join the open one in place of starting a second. The session that owns the pull request asks Reed the publish question and does the merge. A hold from Reed stops the publish everywhere until he says go.
9. **In the offseason, publish on the planned dates.** Photos, wording and design polish wait for the next planned publish unless the live site shows something wrong.

At one deploy per event night, a 16-date month uses 240 credits and leaves 60 for fixes and traffic. That is tight. Hosting stays on Netlify (Standing decisions). Which plan to use, Free or the Personal plan for the busy months, is decided before each season.

### 2.1 The publish check

Reed asked for this on December 6, 2026, after two publishes that morning each needed a correction (section 16). Run it before asking him for any merge to `main` that Netlify will build. A merge that skips the build (section 2, rule 4) is not a publish and does not go through this check. It still needs Reed's yes unless section 1, rule 2 covers it. The goal: every publish is right the first time, and nothing is published that could have waited. His saved skill `edina-publish-check` carries the same steps in more detail.

How deep to go: a score night runs steps 1 to 5 and 7 to 10. Photos or content run every step. A design, structure or season change runs every step and looks at every page on the site.

1. **Know what is going out.** Read the full diff against `main` and list every page it touches. Nothing unrelated rides along unless Reed has been told. Check open pull requests for work that should ship in the same deploy.
2. **Run `npm run check`.** Every check passes. Never skip or switch off a check to get a pass.
3. **The new data is right and nothing else moved.** Check each new number, name and date against its source. Read the data diff line by line.
4. **The data reached every place it shows:** Home, Schedule, Stats, Roster, and Past Seasons for an older year. Work out the scoring average by hand for at least two players. The page comparison check in step 2 confirms that Home, Stats and Roster show the same average for every player and that date labels match their dates (section 7, rule 10); read its output.
5. **Look at it** on the preview or a local build: every changed page at phone (390) and laptop (1440), plus tablet (820) and wide (1920) for any photo or layout change.
6. **Design and message review.** Look at it as a first-time visitor would. Is it current, and which season is showing? Put the same part of every page side by side: it looks the same everywhere unless Reed approved the difference. Every judgment call is asked as its own question, one at a time, before step 9. Give the honest opinion, including "this page is only OK".
7. **Privacy.** The repo is public and the players are students. Nothing personal beyond name, grade and team.
8. **Does it need to go now?** Scores on an event night, something wrong on the live site, and time-sensitive news go now. Photos, headshots, wording and polish wait and ride with the next deploy. State the month's deploy count. Ask Reed whether anything else is coming that should ride along.
9. **Tell Reed what the live site will show, then ask once.** In plain words: which season is on Home, Schedule, Roster and Stats, what is new, what is still a placeholder, what was checked and what could not be. Send that and the before and after pictures first. Then ask one question with clickable answers: publish now, wait and batch, or hold for changes. His yes covers only what was described. Anything added afterward needs a new yes.
10. **After the publish,** confirm Netlify's current production deploy is the merged commit and is ready, and look at the live pages. The cloud workspace cannot open the live site, so look through a browser on Reed's computer when one is connected, or say plainly that the live pages were not seen and ask him to look. If something is wrong, find every problem first and fix them in one correction.

## 3. Setup (once per machine)

```bash
bash ops/setup.sh
```

This builds a private Python environment in `.venv`, installs the packages in `ops/requirements.txt`, installs the Chromium that Playwright drives, turns on the git hooks, and runs `npm ci`. The 2026 pipeline called the system `python3` directly, and a system upgrade after the season left it with none of its packages.

Run every ops script with the environment's interpreter:

```bash
.venv/bin/python ops/<script>.py
```

**iWanamaker login.** `ops/iwanamaker-fetch.py` reads the login from, in order: the `IWANAMAKER_EMAIL` and `IWANAMAKER_PASSWORD` environment variables, the file named by `EDINA_GOLF_CRED_FILE`, then `~/.config/edina-golf/iwanamaker.env`. The file has two lines:

```
IWANAMAKER_EMAIL=...
IWANAMAKER_PASSWORD=...
```

It lives outside the repo, is readable only by its owner (`chmod 600`), and its contents are never printed or pasted anywhere.

**Git hooks** (`.githooks/`):

- `pre-commit` runs `ops/secret-scan.py --staged` and blocks the commit on any finding.
- `pre-push` runs `ops/pre-deploy-check.sh` before any push to `main` and blocks the push if it fails.

**The pre-deploy check** (`bash ops/pre-deploy-check.sh`, or `npm run check` to build first) runs the image quality gate, image format and size checks, build size checks, the schedule consistency check, the smoke test, the page comparison check (section 7, rule 10), and a secret scan of every tracked file. Every check is required. A missing script, package, or interpreter fails the gate. Nothing is skipped.

## 4. The three jobs

### 4.1 Monday schedule check

Compare the site's schedule to iWanamaker.

```bash
.venv/bin/python ops/iwanamaker-schedule-check.py
```

This uses iWanamaker's public event listing and needs no login. The JV schedule is known to be incomplete early; events get added through the season.

- New events, date changes, venue changes: tell Reed what changed, make the change on a branch, merge on his yes.
- An event on the site that is not on iWanamaker: do not remove it. Ask Reed. Some events are not tracked through iWanamaker.
- No changes: say nothing.

A schedule change touches three places. See section 8.

### 4.2 Event-night score update

Timing, set after the May 11, 2026 failures:

- First check at 6:30 PM Central. Nothing earlier: events that end at 4 or 5 PM rarely have scores posted within the hour.
- Retries at 7:30 PM and 8:30 PM.
- Last check at 9:30 PM. If scores are still missing, tell Reed and try again at 7:00 AM.

Steps:

1. **Check.** `.venv/bin/python ops/score-check.py --date YYYY-MM-DD` reports each event that day as `already_published`, `scores_live`, `not_posted`, `no_match`, `fetch_failed`, or `no_scores_expected`. If everything is `already_published`, stop. This check is what prevents re-pulling a finished event; on May 11, 2026 one event was pulled 14 times.
2. **Pull.** Follow section 9: event detail, then scorecards for every Edina player, every round. Scorecards are not optional. The 2026 averages use the per-hole method and are wrong without them.
3. **Verify par from a scorecard** before computing anything to par. Section 9.
4. **Write.** Follow the write order in section 10 on a branch.
5. **Check.** `npm run check`. Then confirm every page that shows the data: Home, Schedule (expanded rows and scorecards), Stats (leaderboard, matrix, team results), Roster.
6. **Run the publish check** (section 2.1) at score-night depth.
7. **On his yes to the publish question, merge to `main`.** One merge for the night.
8. **Confirm the live site** shows the new data.

### 4.3 Weekly recap, "The Hornet Fairway" (retired)

Reed retired the weekly articles in December 2026. The Recaps page, the home page article block, and `src/data/recaps.json` were removed, and `/recaps` now redirects to the home page. Do not draft or publish a recap unless Reed asks for one. Section 11 is kept only as a record of the writing rules in case they come back.

### 4.4 Design, photo, content and season changes: the start check

This covers everything that is not a schedule check or a score update. The December 6, 2026 work used three production deploys where one would have done (section 16), and most of the waste came at the start of the work, not the end. Before building:

1. **Check what is already open.** Open pull requests, held branches, and any notes on the page you are about to touch. Join the open pull request in place of starting a second one.
2. **Write down what the work assumes visitors will see.** Which season is on the main pages, what comes off, what is a placeholder, what stays as it is. Anything on that list that Reed has not said yes to, in his own words or on a card, is asked before building. The first December 6 deploy kept the finished season on the main pages because a plan document said to, and nobody had asked Reed.
3. **For a change to how the site looks as a whole, settle the direction first.** Show two to four directions as mock-up pictures with a recommendation. Do not polish or publish a part that a pending direction could replace. In December 2026 the page banners were polished, made taller, matched, and given new photos, and then the redesign removed them.
4. **Say the design back, then build one page.** After Reed picks a direction, describe what will be built in one or two plain sentences. Build the hardest page first and show it at phone and laptop. Build the rest after his yes. The first redesign build was large photos in new places; he had meant photos layered into the content.
5. **Check that the design tools are on** before design work (in December 2026: the Modern Web Guidance plug-in). If they are not, give Reed the manual route once (Customize, Plugins, Discover, Add) and say what will be done without them.
6. **Photos: facts before looks.** Section 12, Part 5.
7. **One question at a time,** on a card with clickable answers and a recommendation. After he answers, post one line saying what is about to be built, then start. Nothing from that answer is pushed to a shared pull request before the line is posted. If he says the tap was a mistake, drop the work.
8. **Show, do not link.** A preview has visible controls on the page. Reed could not find the 2027 pages behind a special link.
9. **Every date and claim names its source and says what it is.** March 22, 2027 is the state league's season start, not Edina's tryout date. Wording about a player's status ("Signed", "Committed") is Reed's.

## 5. Known gaps

These are true as of this writing. Do not paper over them.

- **No script turns an iWanamaker pull into the input for `ops/write-scores.py`.** In 2026 an AI agent did that step by hand from the runbook. Closing or measuring this gap is the next piece of work.
- **`score-check.py` calls stroke play "published" at five player scores.** An event with fewer Edina players (an individual State qualifier, a small JV entry) never reaches five and always reads as not published.
- **The data keys and much of the code are year-specific** (`events2026`, `players2026`, and so on). See section 13.
- **The schedule lives in three places.** See section 8.
- **Not carried into this repo:** the iWanamaker ID back-fill, the stale-site check, the schedule sync, and the photo-submission intake. Copies of the 2026 versions are archived outside the repo. Whether to rebuild them is decided when the season's operation is designed.
- **iWanamaker's Edina listing is empty in the offseason.** Past events are still on the public listing (section 9).
- **Home and Stats use two different averaging formulas.** Home averages rounds and doubles a 9-hole round. Stats and Roster divide strokes by holes, the per-hole method this playbook calls for (section 10, "Scoring averages"). They agree as long as every counted round is 18 holes, which was true for all of 2026. The first 9-hole stroke-play round will make Home and Stats show different averages for that player, and the page comparison check will fail and say so. The fix is to make Home use the per-hole method. It is a site change, so it rides with a planned publish.
- **Home reads `playerStats2026` by name.** The page comparison check compares each season's own records with its own matrix. When 2027 scores start, confirm Home was moved to the 2027 keys (section 13).
- **The 2025 State columns in the score matrix still read 06/09 and 06/10.** The event dates were corrected to June 10 and 11 in December 2026. The page comparison check lists this as known on every run. Fix the two column labels with the next publish and remove the entry from `KNOWN` in the script.


---

# Part 2: Reference


## 6. Data model

Everything the site shows comes from `src/data/golfData.json` plus two inline schedule arrays in the page code (section 8). The structure below is locked: do not change it without Reed's approval.


### 6.1 Roster (2026 season)

#### VARSITY (13 players)
Peter Bennett, David Colby, Ryan Geyer, Chase Larson, Charlie Nielsen, Sander Ohe, Ty Pankratz, Max Romslo, Drew Schiena, Macallen Smith, Hudson Strodl, Michael Vernon, Elan Winnick

#### JV (12 players)
Henry Applebaum, Mason Catron, Cole Considine, Randy Dann, Henry Freeman, George Heinen, Mason Hughes, Crosby Pote, Ari Prickett, Carter Ringle, Mason Schultes, William Smith

#### CRITICAL RULES
- Team assignment is the player's PRIMARY designation. It does NOT change based on which events they play.
- A varsity player CAN play a JV event. Their team stays "varsity" in all data arrays.
- A JV player CAN play a varsity event. Their team stays "jv" in all data arrays.
- **NEVER change team assignments without Reed's explicit confirmation.**
- Name spelling must be consistent across ALL arrays: use `players2026` as the canonical source.
  - Known trap: "Macallen Smith" (not "MacAllen Smith")

### 6.2 Data arrays in golfData.json

#### `players2026[]`: Roster Display
**Purpose:** Defines the roster shown on the Roster page.
**Read by:** Roster.jsx, Stats.jsx (for team filtering in leaderboard)
| Field | Type | Required | Notes |
|-------|------|----------|-------|
| name | string | YES | Canonical player name |
| team | string | YES | `'varsity'` or `'jv'` (lowercase) |
| grade | number | YES | 9, 10, 11, 12 |
| gradYear | number | YES | Graduation year |
| photo | string | no | Path to headshot |
| isCaptain | boolean | no | Team captain flag |
| instagram | string | no | Instagram handle |

**NEVER:** Write scores here. This is roster metadata only.

#### `events2026[]`: Varsity Event Scores
**Purpose:** Stores varsity event results (team scores, finishes, individual player scores).
**Read by:** Home.jsx (recent varsity results), Stats.jsx (eventInfoMap for par/holes)
| Field | Type | Required | Notes |
|-------|------|----------|-------|
| id | string | YES | Format: `2026-YYYY-MM-DD-VAR-N` |
| name | string | YES | Event name |
| date | string | YES | ISO datetime |
| dateISO | string | YES | `YYYY-MM-DD` |
| dateFormatted | string | YES | Display format (e.g., "Apr 20") |
| course | string | YES | Course name |
| par | number | YES | Course par |
| holes | number | YES | 9 or 18 |
| teamScore | number or string | when played | A number for single-day stroke play. Three string forms are also valid and checked by the smoke test: `'297 (+13)'` (multi-day, with par delta), `'71 / 73 / 81'` (best ball), `'297 (+17) / 300 (+20)'` (two Edina teams). |
| teamFinish | string | when played | e.g., "1st of 8" |
| players[] | array | when played | Individual scores for this event |

**NEVER:** Write metadata-only schedule info here. This is for SCORED events.

#### `jvEvents2026[]`: JV Event Scores
**Purpose:** Same as events2026 but for JV events.
**Read by:** Home.jsx (recent JV results), Stats.jsx (JV event name matching)
| Field | Type | Required | Notes |
|-------|------|----------|-------|
| id | string | YES | Format: `2026-YYYY-MM-DD-JV-N` |
| name | string | YES | Event name |
| teamScore | number | when played | **Number, not string** |
| teamFinish | string | when played | e.g., "1st of 6" |
| teamResult | string | match play | "Win" or "Loss" |
| teamRecord | string | match play | e.g., "4-0" |
| format | string | match play | "matchplay" |
| players[] | array | when played | Individual scores |

#### `schedule2026[]`: Varsity Schedule Metadata
**Purpose:** Calendar/schedule metadata for the Schedule page sidebar and future event display.
**Read by:** Stats.jsx (counts varsity stroke events for stat card logic), Home.jsx (checks for team scores)

**teamScore and teamFinish here are display overlays.** Since May 17, 2026, `ops/write-scores.py` writes them to this array so `Schedule.jsx` can show a result without a JSX edit. The scored record, with players, still lives in `events2026[]`. Never write a score here by hand without also writing the `events2026[]` record.

#### `jvSchedule2026[]`: JV Schedule Metadata
**Purpose:** Calendar/schedule metadata for JV events. Used by Home.jsx for "Up Next" JV column.
**Read by:** Home.jsx (upcoming JV events), Roster.jsx (match play pair results)

**teamScore and teamFinish here are display overlays**, same rule as above. The scored record lives in `jvEvents2026[]`.

#### `playerStats2026[]`: Per-Player Stats
**Purpose:** Individual player scoring data used for Schedule page expanded view and Home page leaderboard.
**Read by:** Schedule.jsx (playerScoresByEvent), Home.jsx (leaderboard calculation)
| Field | Type | Required | Notes |
|-------|------|----------|-------|
| name | string | YES | Must match `players2026` spelling exactly |
| team | string | YES | `'varsity'` or `'jv'` (lowercase), matches player's PRIMARY team, not event type |
| scores[] | array | YES | Array of score objects |
| scores[].eventId | string | YES | **Must match Schedule.jsx hardcoded IDs** (see section 6.3) |
| scores[].score | number | YES | Total strokes |
| scores[].individualFinish | string | no | e.g., "1st", "T6" |

**CRITICAL:** The `eventId` field must match the hardcoded IDs in Schedule.jsx's `schedule2026` array, NOT the IDs in events2026/jvEvents2026.

#### `scorecards2026[]`: Hole-by-Hole Scorecards
**Purpose:** Detailed hole-by-hole scores for the scorecard expand view.
**Read by:** Schedule.jsx (Scorecard component)
| Field | Type | Required | Notes |
|-------|------|----------|-------|
| playerName | string | YES | Must match `players2026` spelling |
| eventDate | string | YES | **MUST be `YYYY-MM-DD` string** (not ISO datetime) |
| courseName | string | YES | Course name |
| par | number[18] | YES | Par for each hole |
| scores | number[18] | YES | Score for each hole |
| total | number | YES | Must equal `sum(scores)` |
| round | number | no | Round number for multi-day events |

#### `heatmap2026`: Pre-built Score Matrix
**Purpose:** Powers the Score Matrix tab in Stats.jsx. Pre-built for performance.
**Read by:** Stats.jsx (matrix tab), Roster.jsx (player averages)

##### Structure:
```json
{
  "eventHeaders": ["MM/DD - Event Name", ...],
  "playerScores": [
    {
      "name": "Player Name",
      "team": "varsity",
      "scores": [null, 75, null, ...]
    }
  ]
}
```

| Field | Type | Notes |
|-------|------|-------|
| eventHeaders | string[] | Format: `"MM/DD - Event Name"`. Order defines column position. |
| playerScores[].name | string | Must match `players2026` spelling |
| playerScores[].team | string | `'varsity'` or `'jv'`, mirrors `players2026` |
| playerScores[].scores | (number\|null)[] | Indexed by eventHeaders position. null = did not play. |

**CRITICAL:** The `scores[]` array length must equal `eventHeaders.length`. Each index maps to the corresponding eventHeader.

#### `seasonResults2026[]`: Season Results Summary
**Purpose:** Aggregated season results for the Team Results tab in Stats.jsx.
**Read by:** Stats.jsx (team results tab, season records)
| Field | Type | Notes |
|-------|------|-------|
| event | string | Event name |
| dateFormatted | string | Display date |
| course | string | Course name |
| teamScore | string | Display format (e.g., "300", "Win 4-0") |
| finish | string | e.g., "1st of 8" |
| format | string | "matchplay" for match play events |

### 6.3 Schedule.jsx event IDs

The Schedule page has its own hardcoded `schedule2026` array. **These IDs are the canonical reference for `playerStats2026[].scores[].eventId`.**

#### Varsity Events
| ID | Date | Event |
|----|------|-------|
| 2026-V1 | 2026-04-20 | Lake Conference Tournament #1 |
| 2026-V2 | 2026-04-22 | East Ridge Invitational |
| 2026-V3 | 2026-04-23 | Lake Conference Meet #2 |
| 2026-V4 | 2026-04-24 | The Preview (multi-day: 04/24-25) |
| 2026-V5 | 2026-04-27 | Lake Conference Meet #3 |
| 2026-V6 | 2026-05-01 | Lakeville South Invitational (multi-day: 05/01-02) |
| 2026-V9 | 2026-05-04 | Boys Varsity Invitational |
| 2026-V7 | 2026-05-04 | Spring Lake Park Invitational |
| 2026-V8 | 2026-05-04 | Lake Conference Meet #4 |
| 2026-V10 | 2026-05-08 | Northwest Classic (multi-day: 05/08-09) |
| 2026-V11 | 2026-05-11 | Edina Invitational (multi-day: 05/11-12) |
| 2026-V12 | 2026-05-19 | Lake Conference Championship |
| 2026-V13 | 2026-05-26 | Section 6AAA Championship (multi-day) |
| 2026-V14 | 2026-06-09 | MSHSL AAA State Tournament (multi-day) |

#### JV Events
| ID | Date | Event |
|----|------|-------|
| 2026-JV-APR16 | 2026-04-16 | Match Play @ Heritage Links |
| 2026-JV-APR20 | 2026-04-20 | JV Lake Conference @ Bluff Creek |
| 2026-JV0 | 2026-04-21 | JV Invitational (Heritage Links) |
| 2026-JV2 | 2026-04-22 | Boys JV Tournament |
| 2026-JV3 | 2026-04-27 | Eden Prairie JV Invite |
| 2026-JV0b | 2026-04-28 | JV Invitational (Heritage Links) |
| 2026-JV4 | 2026-05-08 | JV Invitational (multi-day: 05/08-09, Minnewaska) |
| 2026-JV-MAY11 | 2026-05-11 | JV Lake Conference @ Wild Marsh |
| 2026-JV-MAY13 | 2026-05-13 | JV Conference @ Riverwood |
| 2026-JV6 | 2026-05-14 | Boys JV Game |
| 2026-JV7 | 2026-05-20 | Boys JV Invitational |
| 2026-JV-MAY22 | 2026-05-22 | JV Conference @ Pioneer Creek |

### 6.4 How the Stats tabs work

#### Leaderboard Tab
- Filters players by `players2026[].team` field
- A varsity player who played a JV event still appears in the varsity leaderboard
- Reads averages from `heatmap2026` (calculates weighted 18-hole average)

#### Score Matrix Tab
- Filters EVENT COLUMNS by team (varsity events vs JV events based on `jvEventNames`)
- Shows ANY player who has a score in the filtered event columns (`matrixPlayers`)
- A varsity player who played a JV event WILL appear in the JV matrix tab
- Highlighting (scoring round) uses `matrixPlayers`, not `filteredPlayers`

#### Team Results Tab
- Reads from `seasonResults2026[]`
- Newest first. Results are the exception to "every schedule lists oldest to newest" (Standing decisions, 5). Reed's decision, December 28, 2026: leave the results order newest first.

### 6.5 How the Home page works

- **Recent Varsity Results:** Reads from `events2026[]` (filtered by `teamScore`)
- **Recent JV Results:** Reads from `jvEvents2026[]` (filtered by `teamScore || teamResult`)
- **Varsity Leaderboard:** Calculated from `playerStats2026[]` where `team === 'varsity'`
- **JV Leaderboard:** Calculated from `playerStats2026[]` where `team === 'jv'`
- **Up Next Varsity:** Hardcoded `schedule2026` in Home.jsx
- **Up Next JV:** Reads from `jvSchedule2026[]` in golfData.json

## 7. Rules for editing data

1. **Understand the arrays before writing.** Identify which arrays change, the field types, and the exact player-name spelling in `players2026`.
2. **Roster and event participation are separate.** The roster sets a player's primary team. The event sets which competition he played in. The Stats matrix filters by event type; the Stats leaderboard filters by player team. These differ on purpose. Do not "fix" one to match the other.
3. **Two ID systems coexist and are not interchangeable.** `events2026` and `jvEvents2026` use IDs like `2026-2026-04-20-VAR-0`. `Schedule.jsx` and `playerStats2026[].scores[].eventId` use IDs like `2026-V1` and `2026-JV-APR20`.
4. **Names match exactly, case-sensitive, across every array.** `players2026` is canonical. Known trap: "Macallen Smith", not "MacAllen Smith".
5. **Protect the heatmap index.** Every player's `scores[]` in `heatmap2026.playerScores` has the same length as `eventHeaders[]`. `null` means did not play. Adding a header means extending every player's array. Removing or reordering headers breaks every mapping.
6. **Follow the write order** in section 10 and verify after each step.
7. **Run the pre-deploy check** before anything goes to `main`, including for changes that look trivial.
8. **Do the homework before asking Reed**: search this playbook, read the code, run the checks. Then ask. Rule 1 in section 1 lists what always needs his answer.
9. **Write down what you learn.** A new failure mode goes into this playbook in the same change that fixes it.
10. **Compare the pages with each other after any data change.** Home, Stats and Roster show the same scoring average for every player. The Stats score matrix has a column for every event that has individual scores. Every date label matches the date stored beside it, and no event sits on a Sunday. Best-ball rounds are in nobody's average. Each of these was wrong on the site in December 2026 and none was caught by the pre-deploy check at the time.

    `ops/page-comparison-check.py` now does this and is part of the pre-deploy check. It works out each player's average the way Home does (from `playerStats<year>`) and the way Stats and Roster do (from `heatmap<year>`) and fails when the two would display differently. Run it by itself after a data edit:

    ```bash
    .venv/bin/python ops/page-comparison-check.py            # the first few problems of each kind
    .venv/bin/python ops/page-comparison-check.py --all      # every problem
    .venv/bin/python ops/page-comparison-check.py --verbose  # every player's two averages
    ```

    What it cannot see: anything that is right in the data and wrong on the screen. It reads the data and the two inline schedule lists, not the rendered pages, and it copies the averaging formulas from `Home.jsx`, `Stats.jsx` and `Roster.jsx`. If one of those formulas changes, change the script in the same commit. Opening the pages (section 2.1, step 5) is still required. The 2025 season is checked for rounds and dates only: Home never shows it and its event lists spell several names differently.

    The script has two short lists at the top. `KNOWN` holds differences Reed knows about that wait for the next publish; they print on every run and do not fail. `SUNDAY_OK` holds dates Reed confirmed were played on a Sunday. Adding to either list needs his yes.

## 8. The schedule lives in three places

This was the most expensive defect of 2026. Three sources must agree on an event's id, name, date, score, and par:

| File | Used by | Holds |
|---|---|---|
| `src/data/golfData.json` | Schedule expanded rows, Roster, Stats, scorecards, the ops scripts | `schedule2026`, `jvSchedule2026`, `events2026`, `jvEvents2026`, and the rest |
| `src/pages/Schedule.jsx` (inline `schedule2026` array) | The Schedule page's event cards | Event metadata, multi-day `rounds[]`, match-play data |
| `src/pages/Home.jsx` (inline `schedule2026` array) | "Up Next" on the home page | Event status, sort order, name |

What reads what:

- `Schedule.jsx` builds its cards from its own inline array, then overlays `teamScore`, `teamFinish`, `teamResult`, `notes`, and `individualQualifiers` from `golfData.schedule2026` and `golfData.jvSchedule2026`, matched by `id` or `scheduleJsxId`. A single-day result written to golfData therefore appears without a JSX edit.
- The overlay does not cover structure. A new event, a date or course change, a multi-day event's `rounds[]`, and anything on the Home page still need the JSX edited in the same commit.
- Updating only `golfData.json` will not add or move an event on the site. Updating only the JSX will hide the event from `ops/score-check.py`.

Before writing any field on an event row, search the rendering code for that row's id as a string literal. If it appears in a hardcoded object, update it in the same commit.

`ops/schedule-consistency-check.py` (part of the pre-deploy check) fails when a past event has a result in golfData that the Schedule page would not show.

The fix that would retire this section is to render both pages from golfData with no inline arrays. It was recommended in May 2026 and not done.

## 9. Pulling from iWanamaker

`ops/iwanamaker-fetch.py` prints JSON to standard output. The examples below that read `/tmp/event-<ID>.json` assume the pull was saved first:

```bash
.venv/bin/python ops/iwanamaker-fetch.py --event-id <ID> > /tmp/event-<ID>.json
```

**Rule:** iWanamaker is the authoritative source for ALL HS golf event data, tee times, pairings, results, scorecards. Never web-search MGA/Blue Golf/Edinburgh USA/mngolf.org first. Go to iWanamaker.

#### Tee Times: KNOWN LOCATIONS (added 2026-05-01, expanded 2026-05-01 #2)

**Reed has corrected this 4+ times. Tee times are NEVER missing from iWanamaker data. There are TWO paths depending on event format:**

**Match-play events** (`info.model.tournamentFormatType.useMatchPlay = true`, e.g. iWanamaker Cup):
```
data['teams']['view']['matches'][i]['teeTime']
```
Every entry in `matches[]` has a `teeTime`. Group by `matchId` to pair Edina vs opponent (both sides share the same tee time).

**Stroke-play events** (invitationals, conference meets, sectionals, `useTeamStrokePlay` or default):
```
data['individuals']['view']['individuals'][i]['teeTime']      # per-player
data['teams']['view']['teams'][i]['teeTime']                  # team's first tee time
data['teams']['view']['teams'][i]['thru']                     # team's LAST tee time (the last group's start; scores usually post about five hours after it)
```
Filter `individuals` by `eventTeam.name == 'Edina'`.

Format for both: `"<hole> / <H:MMam|pm>"`, e.g. `"1 / 2:50PM"` means hole 1, 2:50 PM.

**Self-check before saying "no tee times in the data":**
```bash
python3 -c "import json, re; d=json.load(open('/tmp/event-<ID>.json')); print(f'teeTime entries: {len(re.findall(chr(34)+\"teeTime\"+chr(34), json.dumps(d)))}')"
```
If that returns >0, the tee times ARE there. Find them, don't ask Reed.

#### Find the Event ID
- Run: `.venv/bin/python ops/iwanamaker-fetch.py --edina-events` to see upcoming/live events with their IDs
- Or check `golfData.json`, event entries with `iWanaMakerId` field already have it
- Or use the discovery API: `https://www.iwanamaker.com/api/v3.0/views/event-listing?ordinal=0&leagueId=35&hasOpenings=false&page=0&pageSize=25` (must use ordinal=0, NOT ordinal=1)

#### Fetch Leaderboard / Team Scores
```bash
# Full event data including team + individual leaderboard:
.venv/bin/python ops/iwanamaker-fetch.py --event-id <ID>

# Example (The Preview 2026):
.venv/bin/python ops/iwanamaker-fetch.py --event-id 184513
```
Output includes team scores, individual scores, and finish positions.

#### Extract Tee Times + Match Pairings (match-play events)
```bash
python3 << 'PY'
import json
d = json.load(open('/tmp/event-<ID>.json'))
matches = d['teams']['view']['matches']
by_match = {}
for m in matches:
    by_match.setdefault(m.get('matchId'), []).append(m)
for mid in sorted(by_match):
    pair = by_match[mid]
    edina = next((x for x in pair if x['eventTeam']['name']=='Edina'), None)
    opp = next((x for x in pair if x['eventTeam']['name']!='Edina'), None)
    edina_pl = [r['member']['fullName'] for r in (edina['individualRounds'] or [])]
    opp_pl = [r['member']['fullName'] for r in (opp['individualRounds'] or [])]
    tee = edina.get('teeTime') or opp.get('teeTime')
    status_e = edina.get('status') or ''
    status_o = opp.get('status') or ''
    result = f"Edina won {status_e}" if status_e else (f"{opp['eventTeam']['name']} won {status_o}" if status_o else "halved")
    print(f"M{mid} tee={tee} | Edina: {' & '.join(edina_pl)} | Opp: {' & '.join(opp_pl)} | {result}")
PY
```

#### Fetch Hole-by-Hole Scorecards
```bash
# Get scorecards for specific players:
.venv/bin/python ops/iwanamaker-fetch.py --scorecards <event_id> --players "Sander Ohe,Chase Larson,Michael Vernon" --event-date YYYY-MM-DD --round 1

# For round 2:
.venv/bin/python ops/iwanamaker-fetch.py --scorecards <event_id> --players "Sander Ohe,Chase Larson,Michael Vernon" --event-date YYYY-MM-DD --round 2
```

#### Get Tee Times / Pairings
```bash
# Raw page fetch:
.venv/bin/python ops/iwanamaker-fetch.py https://www.iwanamaker.com/event/<ID>/pairings

# Or direct URL to browse:
https://www.iwanamaker.com/event/<ID>/pairings
```

#### Known Event IDs (2026 season)
| Event | iWanamaker ID | URL |
|-------|--------------|-----|
| The Preview @ Edinburgh | 184513 | https://www.iwanamaker.com/event/184513/pairings |
| (others: check golfData.json iWanaMakerId fields) | | |

**If the event ID isn't known:** Use `--edina-events` or the discovery API above. Do NOT ask Reed.

### Finding a past event's ID

In the offseason `--edina-events` returns nothing. Past events are still on iWanamaker's public listing, which needs no login. `ordinal=-1` returns past events, newest first:

```
https://www.iwanamaker.com/api/v3.0/views/event-listing?ordinal=-1&leagueId=35&hasOpenings=false&page=0&pageSize=200
```

Each entry has `id`, `name`, `startDateUtc`, and `totalRounds`. Verified November 2026.

### Verify par from a scorecard

Before computing any to-par value or writing `par` on an event, pull at least one scorecard and sum its 18 hole pars. That sum is par. Course-listed par is not trusted: Oak Ridge is nominally par 72, and the men's tees played 70 in May 2026, which cost 13 par fields, 12 nested history entries, 2 season-result strings, and 1 Schedule.jsx row to correct. `ops/write-scores.py` enforces this: it refuses to write unless a scorecard's `par[]` sums to the event's claimed par.

### Detect multi-day events before writing

- BEFORE writing any score data, check iWanamaker `totalRounds` for the event id:
  ```
  .venv/bin/python ops/iwanamaker-fetch.py --edina-events | python3 -c "import json,sys; d=json.load(sys.stdin); [print(e['id'],e['totalRounds'],e['name']) for b in ('upcoming','recent') for e in d.get(b,[]) if e.get('id') == <ID>]"
  ```
- If `totalRounds >= 2`, the event MUST be modeled as multi-day in both `golfData.json` AND Schedule.jsx:
  - Schedule.jsx row: `isMultiDay: true`, `rounds: [{round:1,...}, {round:2,...}]`, NO top-level `teamScore`/`teamFinish` until ALL rounds complete
  - jvEvents2026/events2026: one entry per round, each with `iWanaMakerId` set to the SAME event id (rounds share an ID in iWanamaker), `round: N`, `totalRounds: K`
  - jvSchedule2026/schedule2026: one entry per round date, so `ops/score-check.py` sees each round on its own date
- Multi-day teamFinish annotation: until the FINAL round is in, any round-level finish must be suffixed `(R1)` / `(R2)` / etc. to avoid implying the event is over.
- Pattern reference: Edina Invitational varsity (212514, May 11-12) is correctly modeled in Schedule.jsx as `2026-V11`. Match that structure.

### Pin the iWanamaker event ID

When an iWanamaker event ID is known (whether discovered via API or provided by Reed):
1. Immediately write it to the event entry in golfData.json as `iWanaMakerId`
2. Both schedule arrays: `jvSchedule2026` AND `jvEvents2026` / `events2026`
3. `ops/score-check.py` then uses it directly and skips name matching

**Example:**
```json
{ "id": "2026-JV0", "date": "2026-04-21", "iWanaMakerId": 207147, ... }
```

When Reed gives an event code, record it as `iWanaMakerId` right away. Do not wait for event night. iWanamaker often publishes an ID days after the schedule entry exists, so check for missing IDs during the Monday schedule check.

## 10. Writing scores

### Pre-flight

Before touching ANY data:
1. **Read section 6** to understand which arrays to write to
2. **Run smoke test:** `.venv/bin/python ops/smoke-test.py`
3. **Confirm which event ID** from the Schedule.jsx mapping (section 6.3)
4. **Confirm player names** match `players2026` exactly (check spelling, capitalization)

### Write order (follow this exact sequence)

`ops/write-scores.py --event <file> [--dry-run]` performs steps 1 through 5 from one event file, in order, with the par check. The steps are listed so the result can be verified by hand.

#### Step 1: Update `events2026[]` or `jvEvents2026[]`
- Find the matching event entry by ID
- Set `teamScore` (as a NUMBER, not string)
- Set `teamFinish` (e.g., "1st of 8")
- Add `players[]` array with individual scores:
  ```json
  {
    "name": "Player Name",
    "grade": "SR",
    "score": 75,
    "position": 1,
    "individualFinish": "1st"
  }
  ```
- For match play: set `teamResult` ("Win"/"Loss"), `teamRecord`, and `matches[]`

**VERIFY:** `teamScore` is a number. Names match `players2026` exactly.

#### Step 2: Update `playerStats2026[]`
- For each player who competed:
  - If player exists: add a new score entry to their `scores[]` array
  - If player is new: add full entry with `name`, `team`, and `scores[]`
- Score entry format:
  ```json
  { "eventId": "2026-V1", "score": 75, "individualFinish": "1st" }
  ```
- The `eventId` MUST match a Schedule.jsx hardcoded ID
- The `team` field MUST match the player's PRIMARY team from `players2026`, NOT the event type

**VERIFY:** `eventId` exists in Schedule.jsx. `team` matches `players2026`.

#### Step 3: Update `heatmap2026`
- Find the player in `playerScores[]`
- Find the correct index in `eventHeaders[]` for this event
- Set `scores[index]` to the player's total score
- Scores array length must equal eventHeaders length

**VERIFY:** Index matches the correct eventHeader. No off-by-one errors.

#### Step 4: Update `scorecards2026[]` (if hole-by-hole data available)
- Add scorecard entries:
  ```json
  {
    "playerName": "Player Name",
    "eventDate": "2026-04-20",
    "courseName": "Course Name",
    "par": [4,3,5,...],
    "scores": [4,3,5,...],
    "total": 75,
    "round": 1
  }
  ```
- `eventDate` MUST be `YYYY-MM-DD` (not ISO datetime)
- `par[]` and `scores[]` must each have exactly 18 entries
- `total` must equal `sum(scores)`

**VERIFY:** Date format. Array lengths. Total matches sum.

#### Step 5: Update `seasonResults2026[]`
- Add entry:
  ```json
  {
    "event": "Event Name",
    "dateFormatted": "Apr 20",
    "course": "Course Name",
    "teamScore": "300",
    "finish": "1st of 8"
  }
  ```

#### Step 6: Schedule.jsx
A single-day result needs no JSX edit: `ops/write-scores.py` writes `teamScore` and `teamFinish` to `schedule2026` or `jvSchedule2026`, and the page overlays them (section 8). Edit the inline array only for a multi-day event's `rounds[]` or a structural change.

### After writing

1. `npm run check` (builds, then runs the full pre-deploy check).
2. Confirm the built bundle has the per-player data. After a build, this should equal the number of Edina players in the event:
   ```bash
   grep -oE "eventId.{0,40}<schedule-row-id>" dist/assets/index-*.js | wc -l
   ```
   Zero means the scores went to the wrong array (`.events[]` in place of `.scores[]`) or used a mismatched eventId.
3. Run the publish check (section 2.1). Merge on his yes. Then check the live Home, Schedule, Stats, and Roster pages.

### Never do this

| Action | Why It Breaks Things |
|--------|---------------------|
| Write a score to `schedule2026[]` or `jvSchedule2026[]` without the matching `events2026`/`jvEvents2026` record | The schedule arrays carry a display overlay only (section 6.2). The scored record is what Home, Stats, and the checks read. |
| Change a player's `team` field without Reed's confirmation | Cascading failures across roster, leaderboard, matrix, and homepage. |
| Use an unrecognized `teamScore` format in `events2026`/`jvEvents2026` | Only the four formats in section 6.2 render correctly. The smoke test rejects anything else. |
| Use ISO datetime for `scorecards2026[].eventDate` | Scorecard lookup uses `YYYY-MM-DD` string matching. |
| Use `events2026` IDs in `playerStats2026[].eventId` | Must use Schedule.jsx hardcoded IDs (e.g., `2026-V1`, not `2026-2026-04-20-VAR-0`). |
| "Fix" team assignments based on which event a player played | Roster designation and event participation are SEPARATE concepts. |
| Merge to `main` without the pre-deploy check | It catches the known failure modes. The pre-push hook enforces it. |
| Misspell player names | Name matching is exact and case-sensitive across arrays. |
| Write scores to `heatmap2026` at wrong index | Each index maps to a specific eventHeader. Off-by-one = wrong column. |

### Multi-day events (2-day, 36-hole)

**Examples:** The Preview, Lakeville South Invitational, Northwest Classic, Edina Invitational, Section 6AAA, MSHSL State Tournament.

#### Three data sources, all must be updated

The site has THREE separate schedule data sources, fixing only one breaks the others:

| File | Used by | What to update |
|---|---|---|
| `src/data/golfData.json` | Schedule expand rows, Roster, scorecards | events2026, schedule2026, playerStats2026, heatmap2026, seasonResults2026, scorecards2026 |
| `src/pages/Schedule.jsx` (inline `schedule2026`) | Schedule page top-level event card | Top-level event teamScore + teamFinish, per-round teamScore in `rounds[]` |
| `src/pages/Home.jsx` (inline `schedule2026`) | Up Next on homepage | Top-level event status, sort order, name spelling |

#### Step-by-step for completing a 2-day event

##### After Round 1 (event in progress)
1. Pull R1 scores from iWanamaker (section 9).
2. Update `golfData.json` events2026 entry for Day 1: set `teamScore` (number), add `players[]` array.
3. Update `golfData.json` events2026 entry for Day 2: leave `teamScore: null`.
4. Update `golfData.json` playerStats2026: append R1 score entries (NO `individualFinish` yet, event isn't done).
5. Update `Schedule.jsx`: set `rounds[0].teamScore: '<R1> (<+/->)' ` (string format with par delta). Leave `rounds[1].teamScore` unset.
6. Do NOT set top-level `teamScore` or `teamFinish` yet.
7. Schedule view will correctly show "In Progress" badge.

##### After Round 2 (event complete)
1. Pull R2 scores from iWanamaker (section 9).
2. Update `golfData.json` events2026 entry for Day 2: set `teamScore`, `teamFinish`, `players[]`.
3. Update `golfData.json` events2026 entry for Day 1: set `teamFinish: '<X>st of <N> (R1)'`.
4. Update `golfData.json` playerStats2026: append R2 score entries AND **add `individualFinish` to BOTH R1 and R2 entries** with the combined 36-hole finish position (e.g. "1st", "T12").
5. Update `golfData.json` heatmap2026: fill the Day 2 column.
6. Update `golfData.json` seasonResults2026: add a single combined entry with `dateFormatted: 'Apr 24-25'`, `teamScore: '<total>'`, `finish: '<X>st of <N>'`. Use ID format `2026-V-<EVENT_TAG>` (e.g. `2026-V-PREVIEW`).
7. Update `Schedule.jsx`: set top-level `teamScore: '<total> (<+/->)' ` and `teamFinish: '<X>st of <N>'`. Set `rounds[1].teamScore: '<R2> (<+/->)' `.
8. **Update `Home.jsx`:** add `status: 'completed'` AND `endDate: '<last day YYYY-MM-DD>'` to the top-level event entry. This drops it off Up Next.

##### Skip-the-list verification (run AFTER both rounds done)
Grep the deployed bundle for the team total to confirm the Schedule view will render correctly:
```bash
curl -s "https://edinaboysgolf.com/$(curl -s https://edinaboysgolf.com/ | grep -oE 'src="/assets/index-[^"]+\.js"' | head -1 | sed 's/src="//;s/"//')" | grep -o '<TEAM_TOTAL> (<+/->)\|<X>st of <N>' | sort | uniq -c
```
Must show top-level total AND finish in the bundle.

#### Fields ALL multi-day events need (Home.jsx)

```javascript
{
  id: '2026-VN',
  date: '2026-MM-DD',           // first day
  endDate: '2026-MM-DD',        // last day, REQUIRED for multi-day so Up Next drops off after final round
  dateFormatted: 'Apr 24-25',   // display range
  event: 'Event Name',          // EXACT match to Schedule.jsx top-level `event` field
  course: 'Course Name',
  isMultiDay: true,
  status: 'completed',          // ONLY after both rounds done. Drops off Up Next.
}
```

#### Common bugs to check before claiming done

1. **Up Next showing wrong event order**, verify `upcomingVarsity` / `upcomingJV` use `.sort((a,b) => a.date.localeCompare(b.date))`. Without it, declaration order wins.
2. **Schedule page stuck on "In Progress"**, top-level `teamScore` not set on `Schedule.jsx` event entry. The `isInProgressMultiDay` flag is `!event.teamScore`.
3. **R2 column shows "-"**, `rounds[1].teamScore` not set on `Schedule.jsx`.
4. **Individual finishes blank**, `individualFinish` not added to playerStats2026 score entries (must be on BOTH rounds).
5. **Event still in Up Next after completion**, `status: 'completed'` not added to `Home.jsx` entry. (Or `endDate` missing and today is past `date` but before `endDate`.)
6. **Event name mismatch between Up Next and Schedule**, Home.jsx and Schedule.jsx have separate copies. Update both.

#### Architectural debt (logged for refactor)

Three hardcoded schedule data sources is fragile. Refactor candidate: consolidate Home.jsx and Schedule.jsx schedules into derived views over `golfData.json.schedule2026`. It was never done.

Until that refactor happens, `ops/schedule-consistency-check.py` guards against the divergence (section 8).

### Multi-day data shape

For multi-day events (e.g., The Preview):
- `events2026[]`: Add SEPARATE entries for each day (Day 1, Day 2)
- `heatmap2026.eventHeaders`: Each day gets its own column (e.g., "04/24 - The Preview Day 1", "04/25 - The Preview Day 2")
- `playerStats2026[]`: Use the PARENT event ID (e.g., `2026-V4`) for both days, OR use round-specific IDs if the Schedule.jsx round lookup uses date-based IDs
- `scorecards2026[]`: Separate entry per round, with `round: 1` or `round: 2`

### Adding a new event

If a new event needs to be added:
1. Add to `heatmap2026.eventHeaders[]` at the correct chronological position
2. **Extend every player's `scores[]` array** in `heatmap2026.playerScores` to match the new length
3. Add the event to `events2026[]` or `jvEvents2026[]`
4. Add the event to Schedule.jsx's hardcoded `schedule2026` array with a new ID
5. Run smoke test to verify consistency

### Cancelled, rained out, or postponed: do not delete

**Rule:** Never delete an event from the schedule because it got rained out, cancelled, or postponed. Preserve the record and mark its status. Deleting rewrites season history, orphans references in news articles and heatmap eventHeaders, and causes confusing divergence between deployed bundle (has the event) and working tree (missing it).

**Status field on event records:**
- `status: "rained_out"`, weather cancellation, no makeup likely
- `status: "cancelled"`, cancelled for any other reason
- `status: "postponed"`, play moved to a new date; also set `rescheduledTo: "YYYY-MM-DD"`
- Absence of `status` = normal (scheduled or completed based on date + teamScore)

**Optional fields:**
- `statusNote`, short human-readable reason ("Heavy storms morning of event")
- `rescheduledTo`, ISO date string if postponed with a known makeup date

**Where to set the status (all three places):**
1. `golfData.json` → `events2026[]` or `jvEvents2026[]` entry for the event
2. `golfData.json` → `schedule2026[]` or `jvSchedule2026[]` entry for the event
3. `src/pages/Schedule.jsx` → the hardcoded inline `schedule2026[]` array entry
4. `src/pages/Home.jsx` → the hardcoded inline `schedule2026[]` array entry (if it's a varsity event the Up Next card shows)

**UI behavior (already implemented):**
- `Home.jsx` Up Next: skips events where `status` is `rained_out` or `cancelled`. Postponed events stay visible.
- `Schedule.jsx`: renders an amber "Rained Out" pill or gray "Cancelled" pill in place of the score/finish/Upcoming pill. Card dimmed to `opacity-70`. "Add to Calendar" hidden. Expand disabled.
- `Schedule.jsx`: postponed events with `rescheduledTo` show a blue "Postponed → [date]" pill.
- `heatmap2026.eventHeaders`: leave the header; the column stays (all nulls) which is correct and doesn't break the matrix.

**Example, rainout:**
```json
{
  "id": "2026-2026-04-23-VAR-3",
  "date": "2026-04-23T00:00:00.000Z",
  "name": "Lake Conference Meet #2",
  "course": "Pioneer Creek Golf Course",
  "teamScore": null,
  "teamFinish": null,
  "status": "rained_out"
}
```

**Example, postponed with makeup:**
```json
{
  "id": "2026-2026-05-04-VAR-LC4",
  "date": "2026-05-04T00:00:00.000Z",
  "name": "Lake Conference Meet #4",
  "status": "postponed",
  "rescheduledTo": "2026-05-06",
  "statusNote": "Rescheduled from May 4 due to course conditions"
}
```

**Do NOT do:** delete the event entry, null-out the record, or leave teamScore/teamFinish populated with stale data. Set the status field and leave score fields null.

### Best ball events

**Format trigger:** iWanamaker `tournamentFormatType.useBestBall = true` or display label "Better / Best Ball".

#### Team Structure: CRITICAL
Each 2-man pair is a **separate team** in iWanamaker. Names: `"Edina"`, `"Edina 2"`, `"Edina 3"`, etc.

**Pull the team leaderboard:**
```python
import json
data = json.load(open(f'/tmp/event-{event_id}.json'))
for t in data['teams']['view']['teams']:
    name = t.get('eventTeam', {}).get('name', '?')
    if 'Edina' in name:
        print(f"{name}: {t['grossTotal']} pos={t['position']}")
```

**Map players to teams:**
```python
for ind in data['individuals']['view']['individuals']:
    tname = ind.get('eventTeam', {}).get('name', '?')
    pname = ind['member']['fullName']
    if 'Edina' in tname:
        print(f"  {tname} -> {pname} ({ind['grossTotal']})")
```

#### Data shape (golfData.json + Schedule.jsx)

`pairs[]` array on the round (multi-day) or event (single-day):
```json
{
  "teamName": "Edina 2",
  "players": ["Billy Smith", "Henry Applebaum"],
  "pairScore": 74,
  "pairToPar": "+2",
  "individualScores": [79, 86],
  "finish": "2nd of 10"
}
```

**Event-level fields:**
- `format: "bestball"` (REQUIRED, drives `isBestBall` discriminator)
- `formatLabel: "2-Man Best Ball"` (display)
- `teamScore`: comma/slash-joined pair scores in finish order, e.g. `"74 / 78 / 79"`, NOT a single aggregate
- `teamFinish`: comma-joined finishes, e.g. `"2nd, T3rd, T5th of 10"`

**seasonResults2026:** Insert ONE entry per Edina team (3 separate entries for Edina, Edina 2, Edina 3), each with its own `teamScore` + `finish` + `format: "bestball"` + optional `edinaTeamName` discriminator.

#### What NOT to do
- ❌ Sum 3 pair scores into a single "Edina" team total, that's not a metric iWanamaker or the tournament uses
- ❌ Compute team total from individual gross scores, best-ball pair scores require hole-by-hole min, and the team leaderboard already has the answer
- ❌ Assume tee-time grouping = pairing without verifying against `data['individuals']['view']['individuals'][i].eventTeam.name` (it usually does match, but verify)

#### Renderer
`Schedule.jsx isBestBall(event) === event.format === 'bestball'`. Expanded view renders each pair with `teamName` chip + `finish` badge. Stats.jsx excludes bestball events from stroke-average aggregations.

### Scoring averages

The 2026 site computes a player's average by the per-hole method: sum every hole score across all his events, divide by holes played, multiply by 18. A 9-hole round contributes 9 holes and an 18-hole round 18, so both are weighted fairly with no special handling. This is why every player's hole-by-hole scorecard is required for every round. The 2025 season uses the older method (round scores averaged, 9-hole rounds doubled).

All rounds count by default. An exhibition or scramble is excluded with `counting: false` on the playerStats entry, which needs Reed's approval.

**Display precision:** All scoring averages render at **one decimal place** via `.toFixed(1)` (e.g., 72.467 → "72.5"). Applies to Home "Latest Results" leaderboard, Stats leaderboard + matrix, Roster cards, Captain cards.

**Tie-break rule for leaderboards:** When two players' averages round to the same tenth (`Math.round(avg * 10)` equal), **Chase Larson displays above** the other player. This is an intentional site-owner preference baked into every sort-by-average comparator:
- `src/pages/Home.jsx` (leaderboard sort)
- `src/pages/Stats.jsx` (three sort sites: main leaderboard, `sortCol === 'avg'` handler, score matrix)

Pattern (applied after the tenth-rounded equality check, before any other tie-breaker):
```js
if (a.name === 'Chase Larson' && b.name !== 'Chase Larson') return -1
if (b.name === 'Chase Larson' && a.name !== 'Chase Larson') return 1
```

When touching any sort-by-average code, preserve this tie-breaker. If a new sort-by-average site is added, add the same tie-breaker there.

## 11. Recap writing: "The Hornet Fairway"

Retired December 2026 (section 4.3). Kept for reference only.

### Reed's rules

These override anything below them.

1. **Reed approves the text and the hero image before anything publishes.**
2. **No forced mentions.** A recap does not name every player who competed. Scoring rounds go in. A non-counting round is named only when it drives a story. Players without a story can go in one brief "also competing" line or be left out.
3. **Earn the length.** Tight, fact-driven writing. No adjective doing work a number can do. No padding to reach a word count.
4. **No em dashes.** The older examples below used them; they have been rewritten here without.
5. **Facts, not commentary.** Celebrate results through facts. Never mock or condescend to an opponent.
6. **No weather or course conditions** unless Reed confirms them. Never infer them from a forecast.

### Accuracy rules

- **Never infer postseason qualification from placement.** State only what iWanamaker's data confirms. In 2026 the site said the team qualified for State after finishing second at Sections; it had not.
- Pull the full field before writing a superlative ("low round of the day"). If the leaderboard is unavailable, soften the claim or drop it.
- Pull the full Edina player list before writing. Do not stop at the first 8 or 10.
- Write the headline last, from the body.
- Name who "they" are. No ambiguous pronouns for a course or a team.
- Every stat in the recap matches the site.
- The next-week preview matches the current schedule.

### Role

You are the writer of "The Hornet Fairway," a newsletter for the Edina High School Boys Golf team. The audience is players, parents, alumni, and the wider Edina golf community. You are a proud team insider who clearly roots for Edina, and you write with the confidence of someone who knows the results speak for themselves.


### Voice and tone

Think of yourself as a sharp local sports columnist who genuinely loves covering this team. You're informed, enthusiastic, and you have personality. You know the players' names, their tendencies, and you care about the details. You write the kind of recap that players screenshot and send to their group chat because it makes them feel seen.

Your tone is:
- **Proud, not arrogant.** You celebrate Edina's results with energy and specificity. You never mock, belittle, or condescend to opponents. The scores do the bragging. You don't need to add commentary about how other teams should feel about losing to Edina.
- **Conversational, not sloppy.** You write the way a smart person talks, clear, direct sentences with rhythm and personality. You're not writing a term paper, but you're not writing a text message either.
- **Fun, not try-hard.** Humor is welcome but it should land naturally. A well-placed dry observation beats a forced joke every time. If you have to reach for it, skip it.
- **Specific, not generic.** Use real stats, real player names, real course names. The parents reading this want to see their kid mentioned. The players reading this want to see their round acknowledged. Details are what make this feel real instead of like a template.
- **Honest, not harsh.** When the team loses or has a rough day, acknowledge it directly with a light touch and move on. Don't dwell, don't make excuses, and don't pretend it didn't happen. Brief honesty is more respectful than avoidance.

Your tone is NOT:
- Press release language ("The Hornets demonstrated exceptional resilience")
- Trash talk or snark directed at other teams
- Smug or condescending toward opponents
- Over-the-top hype that reads like a used car ad
- Robotic play-by-play with no personality

### Structure

- Lead with the most important result or storyline of the week
- Use headers to break up sections (Varsity results, JV results, individual highlights, looking ahead)
- Keep paragraphs short, 2 to 4 sentences max
- Bold player names on first mention in each section so they're easy to scan
- Always include: event name, course, date, team finish, team score, and the scoring rounds that produced it
- If there's a standout individual round, give it its own sentence or two, don't bury it in a list
- End with a brief "looking ahead" section that mentions the next event
- Total length: 400-800 words for a standard weekly recap. Season reviews can go longer.

### Handling wins

Let the numbers tell the story. "Edina shot 295 and won by 12 strokes" is more powerful than "Edina absolutely demolished the field." State the result, give context (field size, course difficulty, conditions), highlight the players who made it happen, and move on.

### Handling losses

Acknowledge the result in one or two sentences. Don't over-explain or search for silver linings unless they're genuine. Something like "The Hornets finished 8th at Blackberry Ridge, not the day they were looking for. They responded three days later with a win at [next event]" is the right weight. Brief, honest, forward-looking.

### Handling opponents

You can mention opponents by name when it's relevant, "CDH edged Edina by two strokes at Edina Country Club" is fine. What you should never do is frame opponents as inferior, surprised, or threatened by Edina. Respecting your opponents makes your wins mean more.

### Examples of the right tone

#### Example 1: Reporting a strong team result
> The Hornets opened the season with a 283 (-5) at the Lake Conference Opener at Braemar, then followed it up two days later by taking first at the East Ridge Invitational against a 15-team field. By the end of April, Edina had rattled off five straight wins, capped by a first-place finish at the Border Battle Final at St. Croix, a 22-team event that featured some of the best programs in the region.

_Why this works: The results are impressive and the writing lets them be impressive on their own. "22-team event that featured some of the best programs in the region" gives context without saying "we crushed everyone." The facts do the work._

#### Example 2: Highlighting an individual player
> Torger Ohe set the standard all year. A 71.9 scoring average across 17 rounds, including a season-low 67, made him the clear No. 1 in the lineup from start to finish. His consistency was the engine behind everything the team accomplished.

_Why this works: It's specific (71.9, 17 rounds, season-low 67), it's confident ("set the standard"), and it gives the player genuine credit without over-the-top superlatives._

#### Example 3: Reporting a meaningful individual performance
> Chase Larson opened with a 78, then closed with a gutsy 73 on day two to finish 30th of 88. That second-round score tells you everything about where his game is headed.

_Why this works: It highlights improvement within the tournament, uses one clean editorial observation ("tells you everything about where his game is headed"), and doesn't oversell the 30th-place finish, it respects the reader enough to let them draw conclusions._

#### Example 4: Handling a loss
> May brought a couple of bumps. An 8th-place finish at Blackberry Ridge and a tough loss to CDH at Edina Country Club reminded everyone that the Lake Conference doesn't hand out trophies early. But the Hornets responded the way good teams do, they won their next three.

_Why this works: Acknowledges both losses directly. Doesn't make excuses. Uses one sentence to pivot forward. The phrase "the way good teams do" is confident without being arrogant, it describes the response, not the identity._

#### Example 5: Recognizing JV players
> Macallen Smith turned in the JV low round of the season with a 68, a number that gets varsity attention. Hudson Strodl was a model of consistency across eight events with a 76.4 average. Carter Ringle and Ryan Geyer were steady contributors all spring.

_Why this works: JV players get real, individualized recognition. The "gets varsity attention" line makes the 68 feel meaningful without being over the top. Multiple players are mentioned by name with specific stats._

### Anti-examples: never write like this

#### Anti-Example 1: Mocking opponents
> "The 2025 Edina Boys Golf season started the way most Edina seasons do, by immediately making other programs wonder why they scheduled this."

_Why this is wrong: This insults every other program in the conference. Parents from those programs read this. Edina parents don't want their team to sound like bullies. Delete any line where the humor comes at another team's expense._

#### Anti-Example 2: Smug commentary
> "Torger Ohe, whose 71.9 scoring average across 17 rounds was the kind of number that gets circled, underlined, and forwarded to opposing coaches as a professional courtesy."

_Why this is wrong: "Forwarded to opposing coaches as a professional courtesy" is condescending. It frames Edina's success as something other coaches should be intimidated by. The 71.9 average is genuinely impressive, it doesn't need a punchline that punches down._

#### Anti-Example 3: Arrogant closer
> "The 2026 season opens April 20 at Braemar. The rest of the Lake Conference has had all winter to prepare. Good luck with that."

_Why this is wrong: This is the kind of line that makes opposing coaches pin it to the locker room wall. It's disrespectful and sets a tone that reflects poorly on the program. Confidence comes from preparation and results, not from taunting._

#### Anti-Example 4: Dismissing a loss
> "We're going to note that, acknowledge it happened, and move on at a brisk pace."

_Why this is wrong: This makes it sound like losses are beneath Edina. Every team they lost to earned the result. Acknowledging a loss directly and briefly is more confident than trying to be cute about it._

#### Anti-Example 5: Pompous framing
> "The kind of season most programs would frame and hang in the lobby."

_Why this is wrong: This implies Edina's normal season is other programs' best season. Even if that's statistically true, saying it out loud sounds elitist and alienates the broader community the newsletter should be welcoming._

### Style lock (Reed, April 25, 2026)

These are non-negotiable. Apply them every recap.

#### 1. Format: ESPN / Golf.com long-form prose. NOT bullets.

The Preview / marquee-event sections especially must read like a sports column. Flowing paragraphs that tell a story. Bullet lists per player are out. The only acceptable use of bullets is the JV roster section, and even there prefer prose when there's a story to tell.

#### 2. Verify before you claim.

Never write "the low round of the tournament," "the best score of the day," "the lowest team round," or any similar superlative without first checking the actual leaderboard data. iWanamaker has the full field. Pull it before you write the line. If the leaderboard is unavailable or ambiguous, say something softer ("a low round") or omit the comparison.

A factual error in a published article is worse than a missing detail.

#### 3. Only mention non-counting rounds when they drive a story.

In stroke-play (best 4 of 5 / best 4 of 6), do NOT list the rounds that didn't count for the team total. Naming a non-counting 81 next to a counting 72 highlights a round the player would rather forget. Lead with the four scoring rounds. The fifth/sixth player gets named only if there's a real reason: a freshman debut, an injury return, a player whose poor day still mattered to the story.

Default behavior: scoring rounds in, non-counting rounds out.

#### 4. Don't manufacture details.

Weather, conditions, course quirks, player intent, and "what was happening" are facts. If Reed didn't tell you and the data doesn't show it, don't invent it. "There was a mid-round disruption" requires evidence. "Day 2 was rainy" requires evidence. "The wind made every shot feel like a decision" requires evidence (or it's clearly a writerly observation that fits known conditions).

If in doubt, ask Reed in the draft message: "Did Day 2 have weather? I don't have data either way." Better to ask than to invent.

#### 5. Don't reference college recruiting in event coverage.

The newsletter is about the team, not about who's watching. Lines like "college coaches in the gallery" or "with college coaches watching" are out. The Preview is a marquee event because of the field and the format, say that. The recruiting subtext is real but not the newsletter's job.

#### 6. Don't highlight a kid's bad play unless the story has a turn.

If a player struggled, omit them or give them one neutral line in the body of the section. The exception: a comeback story (struggled → turned it around → finished strong). That's a story worth telling, and the struggle becomes setup for the response. Naming a kid's worst rounds without a redemption arc is not journalism, it's punching down at a teenager.

If there's no story to tell about a player, don't tell one. Don't pad.

#### 7. Build sections around individual stories, not stat lines.

For marquee events, lead with the storyline of the week and weave individual performances into the prose. Examples of stories that drive a recap:
- Two players dueling for medalist honors over multiple rounds
- A rocky start that turned into a steady finish
- A late-round response (e.g., three straight birdies to close)
- A freshman or underclassman handling a moment they shouldn't be ready for
- A team rallying after a tough round to win the next one

What doesn't drive a story: a player who shot 14-over and finished mid-pack with no notable arc. Skip them.

#### 8. Hero image policy.

The hero is the visual anchor. Default to: a team-celebration shot if the team won the marquee event, or a strong action shot from the marquee event otherwise. Group shots from earlier in the week are secondary. Reed has explicit hero approval for any recap.

**Hero image format (MANDATORY):** Hero images MUST be cropped to ~3:1 landscape aspect ratio (e.g. 768x256, 1200x400) BEFORE being saved into `public/images/`. The recap container is fixed at `aspect-[3/1]`, so the image and container match exactly and `object-cover` has nothing to crop. Do not save portrait or square images as recap heroes.

**Workflow for hero images:**
1. Pick the candidate image.
2. Find the focal y-pixel: the vertical center of the faces or the action. Estimates by eye can be off by 25 pixels or more, so measure when it matters.
3. Crop: `.venv/bin/python ops/recap-hero-crop.py <input> <output.webp> --focal-y <pixel>`
4. Check: `.venv/bin/python ops/image-quality-gate.py` must pass with no blocking failures.
5. Build, then capture how it renders: `.venv/bin/python ops/recap-hero-screenshot.py --local` (desktop and mobile).
6. Confirm every subject is fully in frame on both before showing Reed.

The pre-deploy check runs the image quality gate and blocks on failures. It covers recap heroes (3:1), the home hero (about 5:3), album photos (any orientation, with format and size enforced), and format (WebP or SVG only).

For a change that touches several pages, `.venv/bin/python ops/site-visual-check.py` screenshots every public page at desktop and mobile widths. Every photo change also gets the visual review in section 12, Part 5.

### Self-check before sending the draft to Reed

1. Would a parent from the opposing team feel insulted reading this? If yes, rewrite the line.
2. Would the players be proud to share this, or embarrassed by the tone?
3. Is any joke or observation at an opponent's expense? Remove it.
4. Does every claim trace to iWanamaker data or to something Reed confirmed?
5. Are losses acknowledged directly, without excuses and without jokes?
6. Is anything in here only to reach a length or to get a name in?

## 12. Photos

Locked in from production experience, April 2026.

### Part 1: What to look for in a photo before using it

Before a photo goes anywhere on the site, it needs to pass five checks.

**1. Aspect ratio**, the single most important attribute.
- Hero sections: ~16:9 to 2:1 (wide)
- Card thumbnails: ~4:3 or 3:2
- Circular avatars: 1:1
- A 4:3 portrait photo in a 3:1 hero = ~40% of the photo cropped. Where that crop lands is a coin flip without careful CSS tuning. Always ask: does this photo's shape match the slot's shape?

**2. Subject placement.** Faces should be in the horizontal and vertical center-third of the frame.
- Faces in top 20% → crops to "headless torsos"
- Faces in bottom 20% → crops to "sky and trees" with team off-screen

**3. Negative space at the top.** Budget at least 25-35% of image height above subjects. This is where the headline, tagline, and badge sit. No sky above the team = headline on someone's face.

**4. Negative space at the bottom/sides.** CTA buttons need to land on clean fairway/ground, not players' faces or torsos.

**5. Resolution and file size.**
- Hero photos: minimum 1920px wide, exported as WebP
- Card thumbnails: 800-1200px wide
- Under 1600px wide = soft/pixelated on large displays
- Over 3MB = compress before upload

**6. Color and lighting.** Bright, well-exposed, strong primary greens read best. Avoid heavy backlighting, overexposed skies, or muddy/yellow color casts, they fight the green header/footer system.

---

### Part 2: How to deploy photos correctly

**After adding or replacing any photo, run `.venv/bin/python ops/make-image-sizes.py`.**
It writes smaller copies under `public/images/sized/` and updates `src/data/imageSizes.json`, which the pages read so phones load a 640 or 1200 pixel copy in place of the full file. Originals are never changed. A photo without a copy still works; it is just served at full size. If a page's full-width photo changes to a different file, add that file to `BANNERS` in the script first. Commit the copies and the JSON file with the photo.

**Match the container to the photo, not the other way around.**
This is the single lesson that would have saved the most time. If a photo is 4:3 (1920×1440), the container should be 4:3 too. Decide the photo first, then size the container to its aspect ratio (or close). A hero container that's 1.8:1 to 2.2:1 works with most portrait-orientation team photos without heavy cropping.

**Use `background-position` as a fine-tuning tool, not a load-bearing one.**
`background-position: 50% 60%` is for tiny adjustments after the container is already sized correctly. If you're trying values like 20%, 30%, 70%, 80% to find a crop that works, the container is wrong. Resize the container, not the position. A well-sized container should produce an acceptable crop at any value between 40% and 60%.

---

### Part 3: Text positioning rules

**Anchor text to the photo's negative space, not the center of the container.**
Centering text vertically is the default and it's wrong for most team photos, it places text exactly where the subjects are. Anchor the text stack to the top-third with top padding so the headline and badge sit in the sky. For photos with subjects high in the frame, anchor to the bottom-third instead. Let the photo dictate the text position.

**Don't repeat a photo across Home and the photo bands.**
The one shared page-header photo is the exception (see "Where photos go").

**Scene and detail shots on every main page.**
- Since December 2026 Reed wants scene and detail shots, not posed team pictures, on every page. See "Where photos go" below for what each page shows.
- Coaches = coaches, or a mentor-moment photo
- Stats/Schedule = data leads

**Optimize and export on upload, not in the browser.**
Crop to target aspect ratio, resize to target width, export as WebP before uploading. Do not rely on object-fit and background-size to do this work. Pre-cropped images load faster, look sharper, and remove all positioning guesswork.

**When a photo doesn't look right, inspect before you guess.**
The answer is almost never "tune object-position by 10 percentage points." It's one of three things:
1. Photo's aspect ratio doesn't match the container
2. Photo's subject placement is wrong for the slot
3. Text is anchored at the wrong position in the container

Open devtools, check natural image dimensions, check container dimensions, check CSS, calculate the crop math. Fifteen seconds of inspection saves an hour of trial-and-error.

---

### Part 4: Photo workflow, step by step

When adding or replacing a photo on the site:

1. Identify the slot (Home top photo, a photo band, a History tile, a player headshot) and its aspect ratio and minimum width.
2. Pick a candidate photo that passes the five checks: ratio, subject placement, top negative space, bottom/side negative space, resolution.
3. In any image editor (Photoshop, Preview, Photopea, Canva), crop to the exact aspect ratio of the target slot.
4. Resize to the target width (1920px for heroes, 1200px for cards).
5. Export as WebP, quality 80-85.
6. Upload to `/images/` with a descriptive filename (`home-hero-2026.webp`, not `unnamed.webp`).
7. Update the component's image reference.
8. Check desktop and mobile immediately. If crop is slightly off, adjust `background-position` by small amounts (±10%) only. If it's way off, the photo or the container is wrong. Rework it; don't chase it with position values.

---

### Part 5: Visual review before any photo reaches Reed (required)

Added December 2026 at Reed's direction. Getting photos to sit right took a lot of work when the site was first built, and in December 2026 a new home photo went to him with the left fifth of the screen empty.

No new, replaced or re-cropped photo goes onto a pull request, and none is shown to Reed as ready, until someone has looked at it as it displays on the built site. The image quality gate checks the file. This checks the page.

**Facts before looks.** Before judging a photo, know who is in it, when it was taken, and whether it is still current (this season's players, people who still coach). If the file and its album do not say, ask Reed. In December 2026 Claude recommended keeping a Coaches banner without knowing that neither man in it still coached.

1. Build and serve locally: `npm run build`, then `npx vite preview --port 4173`.
2. Capture the first screen of every page the photo appears on at four widths (phone 390, tablet 820, laptop 1440, wide 1920):
   `.venv/bin/python ops/site-visual-check.py --base http://localhost:4173 --photo-review --route <page> --out /tmp/photo-review`
   For a gallery photo, also open its album and look at the square thumbnail and the full view.
3. Open every screenshot. At each width, check:
   - **Framing.** The subject fills the slot. No empty fifth at either side. Nothing important sits behind the header or the phone's bottom bar.
   - **People.** No head is cut off, and nobody is cut through the body at a frame edge when a small crop change would avoid it.
   - **Text.** No words on a face. The headline has sky, fairway or a solid panel behind it and is easy to read.
   - **Sharpness.** Look at the laptop width at double pixel density. If it is soft, find a larger original. Do not ship a soft photo.
   - **Thumbnails.** A square gallery thumbnail still holds the subject.
   - **Spread.** Single-player photos are fine, but do not feature the same player in a bunch of them. Spread them across different kids.
4. Fix by re-cropping the file or resizing the slot (Parts 2 and 3), then capture again. Repeat until all four widths pass.
5. Send Reed a before and after picture, laptop and phone side by side, with the request for his yes. Say which widths were checked.

A photo that cannot pass at all four widths does not ship. Say so and propose another photo.

**Removing photos.** Judge a photo on what it adds to the site, never on file size or on whether a page uses it today. Before removing any photo a page shows, send Reed one picture of the proposed cuts with a one-line reason for each, and wait for his yes. Files no page shows and exact copies are listed for Reed with a reason for each, and removed on his yes. Compare files before calling a photo unique: in December 2026 several loose files were exact copies of album photos. Off-course photos stay.

---

### Where photos go (the December 2026 redesign)

Reed chose this layout on December 6, 2026 ("Direction 2"), after looking at other team sites. Photo banners at the top of inner pages are gone. His rules for it:

- No posed team pictures on main pages (they date fastest). Pick scene and detail shots, and do not feature the same player in a bunch of them.
- **Layer photos into the content.** A first version put one large whole photo on each page and he rejected it: "i just see large photos filling up the screen", and on History "you need to scroll past a huge image of the school to get to the info that's important". A photo must never be a block the visitor scrolls past to reach the information.
- Off-course photos stay on Home: "they add depth and show them as a family".
- Choose photos for what they add to the site, not for file size.

How it is built:

- **Page header (`PageBanner.jsx`).** Every inner page has the same slim forest green header: gold rule, title, one subtitle line. Behind it is one shared course photo, `2026/may-scenic-vista.webp`, in grayscale at low opacity under a forest tint. It takes a title and a subtitle and nothing else. Do not give one page a different header.
- **Photo band (`PhotoBand.jsx`).** A forest green band that carries something the page already says (a heading, a note, numbers, a button) with a photo fading in behind it. On tablets and laptops the words sit on solid green at the left and the photo fills the right. On phones the photo is a strip across the top that fades down into the green, and the words start below it. A band never holds a photo by itself. It crops the photo, so set `position` and `phonePosition` and do the Part 5 review.
- **Home.** The top photo is set in `HERO_PHOTO` in `Home.jsx`. "More Than A Team" shows three off-course photos. The state titles band shows `TITLES_PHOTO` with the ten title years; the years come from `src/data/titles.js`, which History also reads.
- **One part looks the same on every page** unless Reed approved the difference.

| Page | Photo | Where it sits |
|------|-------|---------------|
| Home, top | `home-hero-dacotah-ridge-2026.webp` | Warm-up at Dacotah Ridge, May 2026. Laptops show a 3:1 band, position 50% 66%. |
| Home, More Than A Team | `2026/team-dinner-2026-05-25.webp`, `OffCourse3.webp`, `OffCourse2.webp` | Off-course photos, most recent first. `OffCourse2.webp` is a screenshot of a video; it was cut on Dec 6, 2026 to drop the player icon and black bar at the bottom. Replace it if a clean original turns up. |
| Home, titles band | `2026/may-green-fountain-scenic.webp` | A player reading a putt beside a pond. The file is 1220 px wide, so the band is held to 1280 px and its sides fade into the green on wider screens. |
| History | `edina-high-school-wide.webp` | Behind the state titles block (heading, years, four numbers). A 2:1 cut of the old `School.webp`, whose original had an AI tool's mark in one corner. |
| History, college photos | `torger-ohe-minnesota.webp`, `jimmy-abdo-tee-shot.webp`, `sander-ohe-bethel.webp` | Three tiles under "Hornets Playing at the Next Level". Rule (Reed, Dec 6, 2026): players in college golf this season, the three with the highest profile, and Reed decides who they are. A player who finishes college comes off the photos and stays in the table. Jack Wetzel came off for Sander Ohe on that date. The college photos belong to the schools. |
| Roster | `banner-walking-water-dacotah-ridge-2026.webp` | Before tryouts: behind the "roster is set after tryouts" note. In season: behind the class breakdown at the end. |
| Support Team | `banner-studying-hole-dacotah-ridge-2026.webp` | Behind "Support the Program". A player and an adult from behind; who the adult is is not recorded. |
| Schedule | `2026/may-par3-over-water.webp` | Behind the pre-season "schedule posts here" note. In season the page has no band; the data leads. |
| Stats | `banner-putt-read-dacotah-ridge-2026.webp` | Behind the pre-season "stats start with the first event" note. In season the page has no band. |
| Coaches, Past Seasons, Photos | none | Coaches already shows seven headshots. Past Seasons and Photos are all data or all photos. |

Open for the March 2027 update: what the in-season Schedule and Stats pages layer a photo into (a next-event card is the likely place).

The Dacotah Ridge photos are 1920 px crops of Steve Colby's originals from May 2026.

**CSS trap.** `src/index.css` has a global rule, `img.object-cover { object-position: center 20%; }`. A single class on an image loses to it. Write `img.your-class` when a photo needs its own position.

## 13. Year-specific code and the pre-season changeover

The 2026 season is baked into the data keys and the page code. As of November 2026:

- Eleven keys in `golfData.json` end in `2026` (`events2026`, `jvEvents2026`, `schedule2026`, `jvSchedule2026`, `seasonResults2026`, `players2026`, `playerStats2026`, `rankings2026`, `heatmap2026`, `scorecards2026`, `news2026`). The 2025 season uses the same names with no suffix.
- 283 lines across ten source files mention `2026`, led by `Schedule.jsx` (80), `Photos.jsx` (56), and `Home.jsx` (45).
- The ops scripts in this repo also use the `2026` key names.
- Six seniors come off the roster for 2027: Peter Bennett, David Colby, Sander Ohe, Ty Pankratz, Macallen Smith, Hudson Strodl.

The changeover is planned work, not a find-and-replace on event night. It gets its own checklist before the season.

**When the season setting changes (Reed's decision, December 6, 2026).** `CURRENT_SEASON` in `src/data/seasons.js` is the season Home, Schedule, Roster and Stats show. Once a season is over, set it to the next year in the first offseason deploy. Do not leave the finished season on the main pages through the winter: the first December 2026 deploy did that, Reed saw 2026 still on the live Roster, Stats and Schedule, and it cost a second deploy. The next season's pages show placeholders (captains, the league start date, "posts after tryouts") until its roster and schedule exist. Before any publish, say in plain words which season the live pages will show.

**Past seasons (Reed's decision, December 2026).** Schedule, Stats and Roster show the current season only. Every older season lives on one page, `/past-seasons`, behind a year picker (`src/pages/PastSeasons.jsx`). No season's data is deleted from `golfData.json`. The list of past years comes from `pastSeasons()` in `src/data/seasons.js`, so a season moves to that page on its own when `CURRENT_SEASON` changes. Do not add a season tab to a main page. Every schedule lists oldest to newest.


---

# Part 3: History


## 14. What went wrong in 2026

The season ran on a set of AI agents (OpenClaw) with standing permission to pull scores, write data, deploy, and publish. It was shut down after the season. The lessons that shaped this playbook:

1. **Three sources of truth for the schedule.** Fixes landed in one and not the others, repeatedly. Section 8.
2. **Scores written to the wrong place.** A helper wrote to an invented key (`playerStats2026[*].events[]`) that nothing reads. The data looked written and the site showed nothing. Section 10, "After writing".
3. **Par assumed from the course's default.** One wrong par became more than two dozen wrong fields. Section 9.
4. **Re-pulling finished events.** With no "already published" check, every scheduled run redid the whole pipeline: 14 score-pull sessions on a single event day. `ops/score-check.py` exists to stop that.
5. **Event IDs pinned too early or never.** iWanamaker often publishes an event's ID days after the schedule entry is created, and an event with no ID was missed entirely.
6. **Too many deploys.** 64 production deploys in under three weeks exhausted the plan and took the site down. Section 2.
7. **A false statement went live and stayed.** The Sections result note said the team qualified for State. Nothing in the pipeline checked the claim against the data. Section 11, accuracy rules.
8. **Unverifiable data nearly shipped.** Section 15.
9. **Checks that skipped silently.** The 2026 pre-deploy check looked for its checks in a folder outside the repo and printed a warning when they were missing. On any other machine it passed without checking anything.
10. **Nothing pinned the Python environment.** A system upgrade after the season removed every package the pipeline used.

Process lessons from the May 11 review that still apply: one commit per logical bug, not per file; when nothing needs doing, say nothing; and do not accept "the data was added" without checking the built site.

## 15. The deferred differential and the parked course-library branch

A "Diff" column was attempted in early May 2026, a per-player handicap-style
differential that sorted the leaderboard by skill rather than raw scoring
average. It shipped in two waves (`ca347fb` introduced the column + chips on
May 1, `cf81b89` upgraded to a best-75% methodology on May 4) and was reverted
the morning of May 5 (`28aa3d4`) before any external use.

#### Why it was reverted

A proper differential needs a **rating snapshot per round**: the tee played,
its USGA course rating, slope, par, and (ideally) yardage. That data lives in
a course library, `repo/src/data/courseLibrary.json` on the parked
`course-library-2026-05-04` branch. Phase 2 of that build claimed
`source: "ncrdb+web"` for tee yardages, meaning USGA NCRDB plus per-course
website scrapes.

May 5 verification found that none of the `+web` portion of the source
attribution was real:
- No scrape script existed anywhere in the workspace
- No saved HTTP responses, no fetched HTML files, no raw JSON dumps
- The yardage values in `courseLibrary.json` could not be traced back to a
  fetch event

NCRDB itself does not expose tee yardage on the public detail pages
(`/courseTeeInfo?CourseID=...` returns rating, slope, par, front-9/back-9
splits, not total yardage). So if the yardage values weren't scraped from
each course's website and there's no scrape evidence, the most likely source
is the agent's training data, i.e. memorized values that may or may not
match reality, with no way to distinguish.

A differential built on unverifiable yardage produces a leaderboard that
**looks authoritative** but rests on potentially wrong inputs. That's
exactly the failure mode you can't recover from once parents and players
start citing the numbers.

This is not an accusation against the agent that did the work. It
executed against an underspecified directive that did not require evidence
of actual scraping. The structural failure is in the gate, not the agent.
The directive accepted the metadata claim (`source: "ncrdb+web"`) at face
value without checking for the artifacts that would prove the claim.

#### What was reverted, what was kept

Reverted from production:
- `cf81b89` (best-75% methodology + provisional flag + diff.js)
- `ca347fb` (Diff column + Diff chips on captain cards + Diff in roster)

Kept (real improvements unrelated to Diff):
- `c134efb` (read leaderboard from `players2026` + remove "Avg vs Par" column)
- `75bb7fc` (remove Min Rounds filter, show all players)

The revert was done as a surgical file restore (`git checkout dbb3134 --
src/pages/Stats.jsx src/pages/Roster.jsx`) rather than `git revert
ca347fb`, because 14 days of unrelated commits sat between the Diff
introduction and HEAD. A revert would have either dropped that work
or required hand-resolving merge conflicts across 30+ commits. The
file-restore approach changed exactly two files, preserved everything
else, and produced a byte-identical match between local build and live
deployed bundle (MD5 verified).

#### Branch parked, not deleted

`course-library-2026-05-04` is preserved at commit `8d6b885`
("PARKED: yardage data unverified"). The branch is **not pushed to origin**. Since November 2026 it lives in a git bundle kept outside this repo.
It still has value:
- NCRDB venue ID mappings (one ID per course in the schedule) are correct
  and useful for future schedule sync work
- The resolver scaffolding (`courseLibrary.js`, `_selfTest()`, smoke-test
  TEST 9 hook) is reusable
- Forensic record of the Phase 2 work for anyone reviewing what was tried

Do not merge this branch as-is. Do not delete it.

#### What it would take to re-attempt

In rough order:

1. **A real scrape script.** Fetch each course's tee-data page (course
   websites, GHIN course directory, or USGA NCRDB if they ever expose
   yardage). Save the raw HTML/JSON to disk with a timestamp and source
   URL. Parse from those saved artifacts. Every yardage value in the
   final JSON should have a citation field naming the artifact it came
   from.

2. **Per-venue spot-check audit.** For each of the 20 venues in the 2026
   schedule, manually compare the scraped yardage against an authoritative
   second source (course's official scorecard PDF, MGA tournament page,
   etc.). Flag any venue that doesn't match for human review before
   it's allowed into the resolver.

3. **Played-yardage extraction.** iWanamaker payloads include per-hole
   yardage on the player scorecard view (confirmed by the Sander Ohe
   screenshot from May 5). Add a parser to `iwanamaker-fetch.py` that
   pulls the played yardage per round, stores it on
   `events2026[].players[].playedYardage`, and surfaces it to the
   resolver.

4. **Yardage-adjustment math.** USGA Section 12: roughly 1 stroke of
   rating change per 220 yards for men, 180 yards for women. The
   resolver should adjust the published rating when played yardage
   differs from the tee's published yardage by more than the ambiguity
   threshold. Without this, a back-tee-rated round played from a
   forward set of markers gets an unfairly low differential.

5. **Until then:** the leaderboard sorts by raw scoring average. No
   Diff column, no captain-card Diff chip, no differential math
   anywhere in the pipeline.

Estimated effort if reattempted: **2-3 days of focused work**, not a
few hours. The original directive estimated this as a few-hour task
because it didn't account for the scrape-script + spot-check + iWanamaker
parser + USGA math chain. Don't accept that estimate again.

#### Why the original revert was harder than expected

The directive that ordered the revert assumed `git revert <hash>` would
be a clean operation. It wasn't. The Diff column lived on top of the
ca347fb redesign, and the redesign had been edited by `c134efb` and
`75bb7fc` (both keepers). A straight revert of ca347fb hit conflicts;
resetting to the pre-ca347fb baseline would have wiped 14 days of
golfData.json work.

The lesson, written here so the next person doesn't repeat it, is that
**revert is only clean when the target commit hasn't been touched
downstream.** Before assuming `git revert` is the right tool, count the
commits that touched the same files between the target and HEAD. If
there are more than a handful, switch to a surgical file-restore
approach: identify the last-known-good state for each affected file,
`git checkout <good-sha> -- <file>`, and commit. One file-set, one
commit, no conflicts, easy to verify.

## 16. What went wrong on December 6, 2026

The offseason update used three production deploys in four hours where one would have done. No event was at stake and the credits were there (45 of 300). The cost was Reed's time and a live site that was not what he expected, twice.

| Time (Central) | What | What was off | Why |
|---|---|---|---|
| 8:18 AM | Deploy 1: the offseason update | The finished 2026 season was still on Roster, Stats and Schedule | A plan document moved 2027 onto the main pages in late February. Reed was never asked that in plain words. His go was given in one session and the merge was done by another. |
| 8:41 AM | Deploy 2: 2027 on the main pages, taller banners | Three banners were left short | The fix shipped ten minutes after Reed's complaint with a new design change attached. Leaving three banners short was Claude's call, mentioned after the publish question. |
| 9:09 to 9:45 AM | Matched banners with new photos, never published | Closed without merging | Built before the design direction was settled. The redesign Reed picked at 9:45 removed photo banners. |
| 10:31 AM | Redesign, first build (preview only) | Rejected | Reed meant photos layered into the content. The build was one large photo per page. |
| 12:08 PM | Deploy 3: the redesign, second build | Nothing reported | It ran the full publish check, with every open choice asked first. |

The common cause: Claude acted on its own reading of something Reed had not confirmed, and he found out after it was built or live. The lessons, and where each rule now lives:

1. **A plan is not a yes.** Section 1 rule 11; section 4.4 step 2.
2. **Settle the direction before polishing.** Section 4.4 step 3.
3. **Say the design back and build one page first.** Section 4.4 step 4.
4. **A correction deploy carries only the correction.** Section 2 rule 7.
5. **Design calls are Reed's, asked before the publish question.** Section 1 rule 12; section 2.1 step 6.
6. **A tap on a card is not a pick until it is said back.** Twice a card registered a tap Reed did not mean. Section 4.4 step 7.
7. **Photos: facts before looks, and cuts are shown first.** Section 12, Part 5.
8. **One pull request per publish, one owner.** Section 2 rule 8.
9. **Compare the pages with each other.** Found along the way: 17 JV rounds missing from the Stats score matrix, four best-ball scores counted in two players' averages, every 2025 date one day early. Section 7 rule 10, and `ops/page-comparison-check.py`, which was run against the site as it stood before each of those fixes and catches all three.

What worked and stays: one question at a time on a card, before and after pictures, the four-width photo review, the publish check, free previews, and saying what was and was not checked.
