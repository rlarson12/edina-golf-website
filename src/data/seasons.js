import golfData from './golfData.json'

// The season the live site treats as "this year". Rolling the site to a new
// season is a change to this one line, once every page reads through this file.
export const CURRENT_SEASON = 2026

// Oldest season with data. 2025 uses the un-suffixed keys in golfData.json
// (players, events, ...). Every later season uses a year suffix (players2026, ...).
export const FIRST_SEASON = 2025

// Facts about a season that are known before its roster and schedule exist.
export const SEASON_INFO = {
  2027: {
    captains: ['Chase Larson', 'Charlie Nielsen'],
    // MSHSL 2026-27 activity calendar: first day of the boys golf season.
    opens: 'March 22',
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
export function rosterSeasons(current = defaultSeason()) {
  const seasons = []
  for (let y = current; y >= 2026; y--) seasons.push(y)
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

export function defaultSeason() {
  if (typeof window === 'undefined') return CURRENT_SEASON
  const host = window.location.hostname
  if (host === 'edinaboysgolf.com' || host === 'www.edinaboysgolf.com') return CURRENT_SEASON
  try {
    const asked = new URLSearchParams(window.location.search).get('season')
    if (asked === 'off') window.sessionStorage.removeItem(PREVIEW_KEY)
    else if (asked) window.sessionStorage.setItem(PREVIEW_KEY, asked)
    const y = Number(window.sessionStorage.getItem(PREVIEW_KEY))
    if (y >= FIRST_SEASON && y <= CURRENT_SEASON + 1) return y
  } catch (e) {
    // sessionStorage can be blocked; fall through to the live season
  }
  return CURRENT_SEASON
}
