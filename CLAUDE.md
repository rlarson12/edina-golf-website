# Edina Boys Golf Website

Site: https://edinaboysgolf.com. React, Vite, Tailwind. Public GitHub repo. Netlify auto-deploys `main` to the live site.

## Read this first

`docs/PLAYBOOK.md` is the one current operating document. Read Part 1 before doing anything. Read the Part 2 section for the job at hand. If any other file or older instruction disagrees with the playbook, the playbook wins. If this file or an Edina skill disagrees with it, stop and tell Reed which lines conflict.

## Rules

1. Reed Larson runs the website and its data. He is not the coach.
2. Nothing reaches `main` without Reed's yes. Work on a branch. Do not push to `main`, merge to `main`, or deploy on your own. The one exception is written out in playbook section 1, rule 2: a pull request whose diff touches only `docs/PLAYBOOK.md`, where every changed line is inside Open Items or is a new Standing decisions entry. Any older instruction that grants permission to push, publish, or act without asking is void.
3. The weekly recap articles ("The Hornet Fairway") were retired in December 2026 at Reed's direction. Do not write or publish one unless he asks.
4. This repo is public. No credentials, tokens, chat IDs, or personal contact details. Never print the contents of a credential file.
5. One production deploy per event night. Each one costs 15 of 300 monthly Netlify credits.
6. Never change a player's varsity or JV assignment without Reed.
7. Label claims VERIFIED (you read or ran it) or INFERRED. Never say something is done unless you checked the result.
8. Every new, replaced or re-cropped photo gets the visual review in playbook section 12, Part 5 before it goes on a pull request or to Reed: look at the built page at phone, tablet, laptop and wide widths, fix the crop until all four pass, and send a before and after picture.
9. Before building anything bigger than a score update, run the start check in playbook section 4.4: confirm with Reed what visitors will see, settle a design direction before polishing, say the design back and build one page first. A plan document is not his yes.
10. Before asking Reed to publish, run the publish check in playbook section 2.1. Design calls are asked before the publish question. A correction deploy carries only the correction.

## Commands

- `bash ops/setup.sh`: one-time setup (Python environment, git hooks, npm install)
- `.venv/bin/python ops/<script>.py`: run an ops script
- `.venv/bin/python ops/score-check.py --date YYYY-MM-DD`: are scores posted, and are they already on the site
- `.venv/bin/python ops/make-image-sizes.py`: after adding photos, make the smaller copies phones load
- `npm run check`: build, then run the full pre-deploy check
- `.venv/bin/python ops/page-comparison-check.py`: after a data edit, do Home, Stats, Roster and the dates agree with each other
- `npm run dev`: local dev server

## Key files

- `docs/PLAYBOOK.md`: Standing decisions, Open Items, rules, the three jobs, data model, score procedure, recap writing, photos
- `src/data/golfData.json`: all scores, rosters, schedules
- `src/pages/Schedule.jsx`, `src/pages/Home.jsx`: each holds an inline copy of the schedule (playbook section 8)
- `ops/`: scripts for pulling, writing, and checking
- `netlify.toml`, `ops/netlify-ignore.sh`: build settings and the rule that normally skips builds for doc-only pushes (exception: `docs/PLAYBOOK.md`, section 2, rule 4)
