# Edina Boys Golf Website

The website for the Edina High School Boys Golf team: https://edinaboysgolf.com

React, Vite, and Tailwind. Hosted on Netlify, which builds and deploys every push to `main`.

## Operating the site

`docs/PLAYBOOK.md` is the operating document: rules, the weekly and event-night jobs, the data model, and the procedures for scores, recaps, and photos.

## Requirements

- Node.js 18 or later
- Python 3.12 or later for the scripts in `ops/` (`bash ops/setup.sh` builds the environment)

## Develop

```bash
npm ci
npm run dev      # local dev server
npm run build    # production build into dist/
npm run check    # build, then run the full pre-deploy check
```

## Deploy

Deploys happen only by merging to `main`. Netlify runs `npm run build` and publishes `dist/`. A push that changes only docs, `ops/`, or markdown normally skips the build (`ops/netlify-ignore.sh`). It can still build and deploy when the last production build is more than about two weeks old (`docs/PLAYBOOK.md`, section 2, rule 4).

## Adding a route

1. `src/App.jsx`: add the `<Route>`
2. `public/sitemap.xml`: add the `<url>` entry
3. `netlify/edge-functions/prerender.js`: add the page's title and description

The edge function injects page-specific meta tags for crawlers, since the app is a single-page app.
