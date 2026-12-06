import golfData from './golfData.json'

// The season the live site treats as "this year". Rolling the site to a new
// season is a change to this one line: Schedule, Roster, Stats and Home show this
// season, and the season before it moves to the Past Seasons page on its own.
// Set to 2027 on December 6, 2026 at Reed's direction: once a season is over, the
// main pages show the next one, even before its roster and schedule exist.
export const CURRENT_SEASON = 2027

// Oldest season with data. 2025 uses the un-suffixed keys in golfData.json
// (players, events, ...). Every later season uses a year suffix (players2026, ...).
export const FIRST_SEASON = 2025

// Facts about a season that are known before its roster and schedule exist.
// `motto` is optional: add one (for example motto: 'Our motto.') when the coach and
// captains choose it, and the home page headline shows it. With none set, the
// headline reads "Edina Boys Golf".
export const SEASON_INFO = {
  2027: {
    captains: ['Chase Larson', 'Charlie Nielsen'],
    // MSHSL 2026-27 activity calendar: first day the league allows golf practice.
    // This is the league date, not Edina's tryout date, which comes from the coach.
    leagueStart: 'March 22, 2027',
  },
}

export function seasonInfo(year) {
  return SEASON_INFO[Number(year)] || {}
}

const LIST_KEYS = ['players', 'events', 'jvEvents', 'schedule', 'jvSchedule', 'seasonResults', 'playerStats', 'rankings', 'scorecards']

// Everything golfData.json holds for one season, under plain names.
// A season with no data yet returns empty lists and a null heatmap.
export function seasonData(year) {
  const y = Number(year)
  const suffix = y === 2025 ? '' : String(y)
  const out = { year: y, heatmap: golfData[`heatmap${suffix}`] || null }
  LIST_KEYS.forEach(key => {
    out[key] = golfData[`${key}${suffix}`] || []
  })
  return out
}

// Seasons the Roster page can show, newest first. 2026 is the first season
// built for this roster layout.
export const FIRST_ROSTER_SEASON = 2026

export function rosterSeasons(current = defaultSeason()) {
  const seasons = []
  for (let y = current; y >= FIRST_ROSTER_SEASON; y--) seasons.push(y)
  return seasons
}

// Seasons older than the one on the main pages, newest first. These are the
// years the Past Seasons page offers. Nothing is deleted when a season ends:
// its data stays in golfData.json and the season moves here on its own.
export function pastSeasons(current = defaultSeason()) {
  const seasons = []
  for (let y = current - 1; y >= FIRST_SEASON; y--) seasons.push(y)
  return seasons
}

// Captains named before the roster is set, filled in from last season's
// player records (photo, class year) and moved up one grade.
export function namedCaptains(year) {
  const names = SEASON_INFO[year]?.captains || []
  const lastYear = seasonData(Number(year) - 1).players
  return names.map(name => {
    const prev = lastYear.find(p => p.name === name)
    return prev
      ? { ...prev, grade: prev.grade ? prev.grade + 1 : prev.grade, isCaptain: true }
      : { name, isCaptain: true }
  })
}

// Preview switch for building next season ahead of time. Add ?season=2027 to
// any address on a preview or local build to see that season; ?season=off
// returns to normal. It is ignored on the live site.
const PREVIEW_KEY = 'season_preview'

// The preview choice also lives here, so it survives moving between pages
// in a browser that blocks sessionStorage.
let previewChoice = null

// True everywhere except the live domain: deploy previews and local builds.
export function isPreviewHost() {
  if (typeof window === 'undefined') return false
  const host = window.location.hostname
  return host !== 'edinaboysgolf.com' && host !== 'www.edinaboysgolf.com'
}

function inRange(y) {
  return Number.isInteger(y) && y >= FIRST_SEASON && y <= CURRENT_SEASON + 1
}

export function defaultSeason() {
  if (!isPreviewHost()) return CURRENT_SEASON
  let asked = null
  try {
    asked = new URLSearchParams(window.location.search).get('season')
  } catch (e) {
    asked = null
  }
  if (asked === 'off') {
    previewChoice = null
    try { window.sessionStorage.removeItem(PREVIEW_KEY) } catch (e) { /* storage blocked */ }
  } else if (asked && inRange(Number(asked))) {
    previewChoice = Number(asked)
    try { window.sessionStorage.setItem(PREVIEW_KEY, asked) } catch (e) { /* storage blocked */ }
  } else if (previewChoice === null) {
    try {
      const stored = Number(window.sessionStorage.getItem(PREVIEW_KEY))
      if (inRange(stored)) previewChoice = stored
    } catch (e) { /* storage blocked */ }
  }
  return previewChoice === null ? CURRENT_SEASON : previewChoice
}
