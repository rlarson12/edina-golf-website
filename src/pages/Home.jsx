import { Link } from 'react-router-dom'
import { useMemo } from 'react'
import golfData from '../data/golfData.json'
import { defaultSeason, seasonData, seasonInfo } from '../data/seasons'
import SEO from '../components/SEO'
import { responsive } from '../lib/responsiveImage'
import { championshipYears } from '../data/titles'

// 2026 Varsity Schedule (for Up Next feature - varsity events only)
const schedule2026 = [
  { id: '2026-0',  date: '2026-04-16', dateFormatted: 'Apr 16',    event: 'Match Play @ Heritage Links',          course: 'Heritage Links Golf Club', isJV: true },
  { id: '2026-1',  date: '2026-04-20', dateFormatted: 'Apr 20',    event: 'Lake Conference Tournament #1',       course: 'Chaska Town Course' },
  { id: '2026-2',  date: '2026-04-22', dateFormatted: 'Apr 22',    event: 'East Ridge Invitational',             course: 'Stoneridge' },
  { id: '2026-3',  date: '2026-05-06', dateFormatted: 'May 6',     event: 'Lake Conference Meet #2',             course: 'Pioneer Creek Golf Course', status: 'completed', rescheduledFrom: '2026-04-23', statusNote: 'Rescheduled from April 23 (weather)' },
  { id: '2026-4',  date: '2026-04-24', endDate: '2026-04-25', dateFormatted: 'Apr 24-25', event: 'The Preview',                        course: 'Edinburgh Golf Course', isMultiDay: true, status: 'completed' },
  { id: '2026-5',  date: '2026-04-27', dateFormatted: 'Apr 27',    event: 'Lake Conference Meet #3',             course: 'Oak Ridge CC', status: 'rained_out', statusNote: 'Rained out — no makeup scheduled' },
  { id: '2026-6',  date: '2026-05-01', endDate: '2026-05-02', dateFormatted: 'May 1-2',   event: 'Lakeville South Invitational',       course: 'Dacotah Ridge', isMultiDay: true, status: 'completed' },
  { id: '2026-7a', date: '2026-05-04', dateFormatted: 'May 4',     event: 'Boys Varsity Invitational',          course: 'Oak Ridge CC' },
  { id: '2026-7b', date: '2026-05-04', dateFormatted: 'May 4',     event: 'Spring Lake Park Invitational',      course: 'TPC Twin Cities' },
  { id: '2026-7c', date: '2026-05-04', dateFormatted: 'May 4',     event: 'Lake Conference Meet #4',            course: 'Medina CC' },
  { id: '2026-8',  date: '2026-05-08', endDate: '2026-05-09', dateFormatted: 'May 8-9',   event: 'Northwest Classic',                  course: 'Detroit Lakes', isMultiDay: true, status: 'completed' },
  { id: '2026-9',  date: '2026-05-11', dateFormatted: 'May 11-12', event: 'Edina Invitational',                 course: 'Oak Ridge', isMultiDay: true },
  { id: '2026-10', date: '2026-05-19', dateFormatted: 'May 19',    event: 'Lake Conference Championship',       course: 'Fox Hollow', status: 'completed' },
  { id: '2026-11', date: '2026-05-27', endDate: '2026-05-28', dateFormatted: 'May 27-28', event: 'MSHSL Boys 6AAA Section Tournament', course: 'Meadows at Mystic Lake', isMultiDay: true, status: 'completed' },
  { id: '2026-12', date: '2026-06-09', dateFormatted: 'Jun 9-10',  event: 'MSHSL Boys AAA State Tournament',    course: 'Bunker Hills', isMultiDay: true, note: 'Peter Bennett qualified as an individual (T4 at Sections, -2)' },
]

// The photo across the top of Home. Since December 2026 it is a wide scene from the latest
// season with the name on the sky, not a posed team photo, so it does not date the page.
// To swap it: crop the new photo to about 5:3, at least 1920px wide, with clear sky in the top
// 40 percent and the people filling the width in the lower half, save it under public/images as
// home-hero-<name>.webp, and change src here.
// On a laptop the slot is 3:1, so only the middle band of the photo shows; the second number in
// position picks the band. A phone shows nearly the whole photo.
// Photo: warm-up at Dacotah Ridge, Lakeville South Invitational, May 2026.
const HERO_PHOTO = {
  src: '/images/home-hero-dacotah-ridge-2026.webp',
  alt: 'Edina players warming up on the practice green at Dacotah Ridge, May 2026',
  position: 'center 66%',
}

// How wide the four photo squares are shown: four across on a computer, two on a phone.
// The photo behind the state titles band near the bottom of the page: a wide scene
// with one player small in the frame, so the words have open grass to sit on.
// Off-course photos for the "More Than A Team" section. All three are close to 4:3.
const OFF_COURSE_PHOTOS = [
  { src: '/images/2026/team-dinner-2026-05-25.webp', alt: 'The team at dinner on a patio, May 2026', width: 1221, height: 919 },
  { src: '/images/OffCourse3.webp', alt: 'Six players on a dock at sunset', width: 1024, height: 768 },
  { src: '/images/OffCourse2.webp', alt: 'Players in sombreros around a restaurant table', width: 1125, height: 855 },
]

const TITLES_PHOTO = {
  src: '/images/2026/may-green-fountain-scenic.webp',
  alt: 'An Edina player crouched on a green, reading a putt beside a pond',
  width: 1220,
  height: 635,
}

const isActiveEvent = (e) => e.status !== 'rained_out' && e.status !== 'cancelled'

function Home() {
  // Find all events on the next upcoming date from 2026 schedule
  const nextEvents = useMemo(() => {
    const today = new Date()
    today.setHours(0, 0, 0, 0)

    // Find the earliest upcoming date (skip rained-out / cancelled)
    let nextDate = null
    let daysUntil = null
    for (const event of schedule2026) {
      if (!isActiveEvent(event)) continue
      const [year, month, day] = event.date.split('-').map(Number)
      const eventDate = new Date(year, month - 1, day)
      if (eventDate >= today) {
        nextDate = event.date
        daysUntil = Math.ceil((eventDate - today) / (1000 * 60 * 60 * 24))
        break
      }
    }
    if (!nextDate) return []

    // Return all events on that same date
    return schedule2026
      .filter(e => e.date === nextDate && isActiveEvent(e))
      .map(e => ({ ...e, daysUntil }))
  }, [])

  // Calculate quick stats from 2026 season data
  const quickStats = useMemo(() => {
    const results2026 = golfData.seasonResults2026 || []
    const varsityStrokePlayed = (golfData.events2026 || [])
      .filter(r => r.teamScore && r.level !== 'JV' && r.format !== 'matchplay').length

    const wins = results2026.filter(r =>
      r.finish?.startsWith('1st') ||
      r.teamResult?.toLowerCase() === 'win'
    ).length
    const totalEvents = results2026.length

    // Calculate low avg dynamically from 2026 playerStats (normalize 9-hole scores)
    const allAverages = (golfData.playerStats2026 || [])
      .filter(p => p.scores?.length > 0)
      .map(p => {
        const total = p.scores.reduce((sum, s) => sum + (s.score < 50 ? s.score * 2 : s.score), 0)
        return total / p.scores.length
      })
    const lowAvg = allAverages.length > 0 ? Math.min(...allAverages) : null

    // Before first varsity stroke play event: show program history stats
    if (varsityStrokePlayed < 1) {
      return [
        { label: 'State Champions', value: '10×', sublabel: 'All-Time' },
        { label: 'Years of History', value: '70+', sublabel: 'Est. 1956' },
        { label: 'State Titles', value: '4', sublabel: 'Since 2014' },
      ]
    }

    return [
      { label: 'Events Won', value: wins.toString(), sublabel: '2026 Season' },
      { label: 'Events Played', value: totalEvents.toString(), sublabel: '2026 Season' },
      { label: 'Low Avg', value: lowAvg ? lowAvg.toFixed(1) : '-', sublabel: 'Season' },
    ]
  }, [])

  // Get recent varsity results (most recent first by date) — 2026 season
  const recentVarsityResults = useMemo(() => {
    return (golfData.events2026 || [])
      .filter(r => r.teamScore)
      .slice()
      .sort((a, b) => new Date(b.date) - new Date(a.date))
      .slice(0, 3)
  }, [])

  // Get recent JV results (most recent first by date) — 2026 season
  const recentJVResults = useMemo(() => {
    return (golfData.jvEvents2026 || [])
      .filter(r => r.teamScore || r.teamResult)
      .slice()
      .sort((a, b) => new Date(b.date) - new Date(a.date))
      .slice(0, 3)
  }, [])

  // Dynamically calculate leaderboard from playerStats scores
  const rankingsOrder = (golfData.rankings || []).map(r => r.name)
  const calculateLeaderboard = (stats, team) => {
    return stats
      .filter(p => p.team === team && p.scores?.length > 0)
      .map(p => {
        // Normalize 9-hole scores (< 50) by doubling to 18-hole equivalent
        const totalStrokes = p.scores.reduce((sum, s) => sum + (s.score < 50 ? s.score * 2 : s.score), 0)
        const rounds = p.scores.length
        return { name: p.name, average: totalStrokes / rounds }
      })
      .sort((a, b) => {
        const roundA = Math.round(a.average * 10)
        const roundB = Math.round(b.average * 10)
        if (roundA !== roundB) return roundA - roundB
        // Tiebreaker 0: a fixed order for averages that display the same to the tenth. Set by Reed; ask him before changing it.
        if (a.name === 'Chase Larson' && b.name !== 'Chase Larson') return -1
        if (b.name === 'Chase Larson' && a.name !== 'Chase Larson') return 1
        // Tiebreaker 1: rankings order
        const idxA = rankingsOrder.indexOf(a.name)
        const idxB = rankingsOrder.indexOf(b.name)
        if (idxA !== -1 && idxB !== -1) return idxA - idxB
        if (idxA !== -1) return -1
        if (idxB !== -1) return 1
        // Tiebreaker 2: alphabetical by last name
        const lastA = a.name.split(' ').slice(-1)[0]
        const lastB = b.name.split(' ').slice(-1)[0]
        return lastA.localeCompare(lastB)
      })
      .slice(0, 5)
  }

  // Get varsity players for leaderboard
  const varsityPlayers = useMemo(() => {
    return calculateLeaderboard(golfData.playerStats2026 || [], 'varsity')
  }, [])

  // Get JV players for leaderboard
  const jvPlayers = useMemo(() => {
    return calculateLeaderboard(golfData.playerStats2026 || [], 'jv')
  }, [])

  // Transition logic: show the pre-season layout until the season has results.
  // The season is 2026 on the live site; a preview can ask for the next one.
  const season = defaultSeason()
  const info = seasonInfo(season)
  const hasSeason2026Results = seasonData(season).seasonResults.length > 0

  // Next 4 upcoming varsity events (exclude JV/dev events, rained-out, cancelled)
  const upcomingVarsity = useMemo(() => {
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    return schedule2026
      .filter(e => {
        if (e.isJV) return false
        if (!isActiveEvent(e)) return false
        if (e.status === 'completed') return false
        // For multi-day events, use endDate (or last round date) for the cutoff so finished
        // multi-day events fall off Up Next after the final round.
        const cutoffStr = e.endDate || e.date
        const [year, month, day] = cutoffStr.split('-').map(Number)
        return new Date(year, month - 1, day) >= today
      })
      .sort((a, b) => a.date.localeCompare(b.date))
      .slice(0, 4)
  }, [])

  // Next 4 upcoming JV events
  const upcomingJV = useMemo(() => {
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    return (golfData.jvSchedule2026 || [])
      .filter(e => {
        if (!isActiveEvent(e)) return false
        if (e.status === 'completed') return false
        const dateStr = e.dateISO || (e.date ? e.date.substring(0, 10) : null)
        if (!dateStr) return false
        const [year, month, day] = dateStr.split('-').map(Number)
        return new Date(year, month - 1, day) >= today
      })
      .map(e => ({ ...e, event: e.event || e.name }))
      .sort((a, b) => {
        const aStr = a.dateISO || (a.date ? a.date.substring(0, 10) : '')
        const bStr = b.dateISO || (b.date ? b.date.substring(0, 10) : '')
        return aStr.localeCompare(bStr)
      })
      .slice(0, 4)
  }, [])

  // One line under the hero that says what comes next, all year.
  // In season: the next event. Between seasons: when golf starts again.
  // Dates come from the schedule and from seasons.js (the MSHSL league start),
  // never typed here.
  const whatsNext = useMemo(() => {
    const dateOf = (e) => e.dateISO || (e.date ? e.date.substring(0, 10) : '')
    const next = [...upcomingVarsity, ...upcomingJV].sort((a, b) => dateOf(a).localeCompare(dateOf(b)))[0]
    if (next) {
      return { label: 'Next', text: `${next.dateFormatted} · ${next.event} · ${next.course}`, to: '/schedule', link: 'Full schedule' }
    }
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    const startOf = (year) => {
      const leagueStart = seasonInfo(year).leagueStart
      return leagueStart && new Date(leagueStart) >= today ? leagueStart : null
    }
    if (!hasSeason2026Results && startOf(season)) {
      return { label: `${season} season`, text: `MSHSL golf starts ${startOf(season)}.`, to: '/roster', link: `${season} roster` }
    }
    if (hasSeason2026Results && startOf(season + 1)) {
      return { label: `${season} season complete`, text: `MSHSL golf starts again ${startOf(season + 1)}.`, to: '/stats', link: `${season} results` }
    }
    return null
  }, [upcomingVarsity, upcomingJV, season, hasSeason2026Results])

  return (
    <div>
      <SEO path="/" />
      {/* Hero: one wide photo with the program name on the sky. The photo is set in HERO_PHOTO above. */}
      <section className="relative bg-edina-forest lg:aspect-[3/1]">
        <img
          {...responsive(HERO_PHOTO.src, '100vw')}
          alt={HERO_PHOTO.alt}
          fetchpriority="high"
          className="absolute inset-0 w-full h-full object-cover"
          style={{ objectPosition: HERO_PHOTO.position }}
        />
        {/* Darker at the top, where the words sit, and clear over the players */}
        <div className="absolute inset-0 bg-gradient-to-b from-black/65 via-black/20 to-black/10" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-8 pb-32 md:pt-12 md:pb-52 lg:pb-0 text-center">
          {/* Credential line above the headline. The headline is the season's motto when the
              coach and captains have set one (src/data/seasons.js), and the program name until then.
              "Chasing 11." was retired by Reed in December 2026. */}
          <p className="text-base md:text-xl text-white font-medium tracking-wide" style={{ textShadow: '0 2px 6px rgba(0,0,0,0.8)' }}>
            10× Minnesota State Champions • Est. 1954
          </p>
          <h1 className="mt-2 text-5xl md:text-7xl font-extrabold uppercase text-white leading-none" style={{ fontFamily: "'Barlow Condensed', sans-serif", textShadow: '0 2px 8px rgba(0,0,0,0.7)' }}>
            {info.motto || 'Edina Boys Golf'}
          </h1>
        </div>
      </section>

      {/* The what's-next line sits under the photo at every size so it never covers the players */}
      {whatsNext && (
        <div className="bg-edina-forest text-center px-4 py-3">
          <Link
            to={whatsNext.to}
            data-whats-next
            className="inline-flex flex-wrap items-center justify-center gap-x-2 gap-y-0.5 rounded-lg hover:bg-white/10 px-4 py-2.5 text-sm md:text-base text-white transition-colors"
          >
            <span className="font-bold uppercase tracking-wide text-edina-gold">{whatsNext.label}</span>
            <span>{whatsNext.text}</span>
            <span className="font-semibold underline underline-offset-2">{whatsNext.link} →</span>
          </Link>
        </div>
      )}

      {/* Up Next - 2026 Season */}
      {(upcomingVarsity.length > 0 || upcomingJV.length > 0) && (
        <section className="bg-gray-50 py-8 md:py-10">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex items-center gap-3 mb-5">
              <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-bold bg-edina-green-dark text-white">
                UP NEXT
              </span>
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-6">
              {/* Varsity Column */}
              <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden">
                <div className="px-4 py-2.5 bg-edina-green/10 border-b border-edina-green/15">
                  <span className="text-sm font-bold text-edina-green uppercase tracking-wider">Varsity</span>
                </div>
                <div className="divide-y divide-gray-50">
                  {upcomingVarsity.slice(0, 2).map((ev) => (
                    <div key={ev.id} className="flex items-center gap-3 px-4 py-3">
                      <div className="flex-shrink-0 w-14 text-center">
                        <div className="text-sm font-bold text-edina-green bg-edina-green/10 rounded-md px-3 py-1.5">{ev.dateFormatted}</div>
                      </div>
                      <div className="flex-grow min-w-0">
                        <div className="font-bold text-gray-900 text-base truncate">{ev.event}</div>
                        <div className="text-sm text-gray-600 truncate">{ev.course}</div>
                        {ev.note && (
                          <div className="text-xs text-edina-green font-medium mt-0.5">{ev.note}</div>
                        )}
                      </div>
                    </div>
                  ))}
                  {upcomingVarsity.length === 0 && (
                    <div className="px-4 py-6 text-sm text-gray-400 text-center">No upcoming events.</div>
                  )}
                </div>
              </div>

              {/* JV Column */}
              <div className="bg-white rounded-lg shadow-sm border border-gray-100 overflow-hidden">
                <div className="px-4 py-2.5 bg-edina-green/10 border-b border-edina-green/15">
                  <span className="text-sm font-bold text-edina-green uppercase tracking-wider">JV</span>
                </div>
                <div className="divide-y divide-gray-50">
                  {upcomingJV.slice(0, 2).map((ev) => (
                    <div key={ev.id} className="flex items-center gap-3 px-4 py-3">
                      <div className="flex-shrink-0 w-14 text-center">
                        <div className="text-sm font-bold text-edina-green bg-edina-green/10 rounded-md px-3 py-1.5">{ev.dateFormatted}</div>
                      </div>
                      <div className="flex-grow min-w-0">
                        <div className="font-bold text-gray-900 text-base truncate">{ev.event}</div>
                        <div className="text-sm text-gray-600 truncate">{ev.course}</div>
                      </div>
                    </div>
                  ))}
                  {upcomingJV.length === 0 && (
                    <div className="px-4 py-6 text-sm text-gray-400 text-center">No upcoming events.</div>
                  )}
                </div>
              </div>
            </div>
            <div className="text-center mt-5">
              <Link
                to="/schedule"
                className="inline-flex items-center gap-1.5 text-edina-green font-medium text-sm hover:underline"
              >
                Full Schedule
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </Link>
            </div>
          </div>
        </section>
      )}

      {/* Results & Leaderboards - 2x2 Grid (toggles based on season data) */}
      <section className="page-container">
        {hasSeason2026Results ? (
          /* Live-season layout: results + leaderboards */
          <div className="grid md:grid-cols-2 gap-6 md:gap-8">
            {/* Top Left - Recent Varsity Results */}
            <div className="card p-4 md:p-6">
              <div className="flex items-center justify-between mb-4 md:mb-6">
                <h2 className="text-lg md:text-xl font-bold text-gray-900" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>2026 Varsity Results</h2>
                <Link to="/schedule" className="text-edina-green font-medium text-sm hover:underline">
                  View All
                </Link>
              </div>
              <div className="space-y-3">
                {recentVarsityResults.length > 0 ? (
                  recentVarsityResults.map((result, index) => (
                    <div
                      key={index}
                      className="flex items-center p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                    >
                      <div className="flex-shrink-0 w-14 text-center">
                        <div className="text-sm font-semibold text-edina-green">{result.dateFormatted}</div>
                      </div>
                      <div className="ml-3 flex-grow min-w-0">
                        <div className="font-semibold text-gray-900 text-base leading-snug line-clamp-3 md:line-clamp-2">{result.event || result.name}</div>
                      </div>
                      <div className="text-right flex-shrink-0 ml-2">
                        <div className={`font-bold text-base ${
                          String(result.teamScore || '').includes('(-') ? 'text-red-600' : 'text-gray-700'
                        }`}>
                          {result.teamScore}
                        </div>
                        {result.teamFinish && (
                          <div className={`text-sm font-semibold ${
                            result.teamFinish?.startsWith('1st') ? 'text-edina-gold-dark' : 'text-gray-500'
                          }`}>
                            {String(result.teamFinish).split(' (')[0]}
                          </div>
                        )}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center text-gray-500 py-6">Season results post after April 20 at Chaska Town Course.</div>
                )}
              </div>
            </div>

            {/* Top Right - Recent JV Results */}
            <div className="card p-4 md:p-6">
              <div className="flex items-center justify-between mb-4 md:mb-6">
                <h2 className="text-lg md:text-xl font-bold text-gray-900" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>2026 JV Results</h2>
                <Link to="/schedule" className="text-edina-green font-medium text-sm hover:underline">
                  View All
                </Link>
              </div>
              <div className="space-y-3">
                {recentJVResults.length > 0 ? (
                  recentJVResults.map((result, index) => (
                    <div
                      key={index}
                      className="flex items-center p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                    >
                      <div className="flex-shrink-0 w-14 text-center">
                        <div className="text-sm font-semibold text-edina-green">{result.dateFormatted}</div>
                      </div>
                      <div className="ml-3 flex-grow min-w-0">
                        <div className="font-semibold text-gray-900 text-base leading-snug line-clamp-3 md:line-clamp-2">{result.event || result.name}</div>
                      </div>
                      <div className="text-right flex-shrink-0 ml-2">
                        {result.format === 'matchplay' ? (
                          <>
                            <div className={`font-bold text-base ${
                              result.teamResult?.toLowerCase() === 'win' ? 'text-green-700' :
                              result.teamResult?.toLowerCase() === 'loss' ? 'text-red-600' : 'text-gray-700'
                            }`}>
                              {result.teamResult}
                            </div>
                            {result.teamRecord && (
                              <div className="text-sm text-gray-600">{result.teamRecord}</div>
                            )}
                          </>
                        ) : (
                          <>
                            <div className={`font-bold text-base ${
                              String(result.teamScore || '').includes('(-') ? 'text-red-600' : 'text-gray-700'
                            }`}>
                              {result.teamScore}
                            </div>
                            {result.teamFinish && (
                              <div className={`text-sm font-semibold ${
                                result.teamFinish?.startsWith('1st') ? 'text-edina-gold-dark' : 'text-gray-500'
                              }`}>
                                {result.teamFinish}
                              </div>
                            )}
                          </>
                        )}
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center text-gray-500 py-6">Season results post after April 20 at Chaska Town Course.</div>
                )}
              </div>
            </div>

            {/* Bottom Left - Varsity Leaderboard */}
            <div className="card p-4 md:p-6">
              <div className="flex items-center justify-between mb-4 md:mb-6">
                <h2 className="text-lg md:text-xl font-bold text-gray-900" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>2026 Varsity Leaderboard</h2>
                <Link to="/stats" className="text-edina-green font-medium text-sm hover:underline">
                  Full Stats
                </Link>
              </div>
              <div className="space-y-2">
                {varsityPlayers.length > 0 ? (
                  varsityPlayers.map((player, index) => (
                    <div key={index} className="flex items-center p-2 md:p-3 bg-gray-50 rounded-lg">
                      <div className="flex-grow">
                        <div className="font-semibold text-gray-900 text-sm md:text-base">{player.name}</div>
                      </div>
                      <div className="text-right">
                        <span className="font-bold text-edina-green text-base md:text-lg">{player.average?.toFixed(1)}</span>
                        <span className="text-xs text-gray-500 ml-1">avg</span>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center text-gray-500 py-6">First tee 4/20 at Chaska Town Course — leaderboard lights up after Round 1.</div>
                )}
              </div>
            </div>

            {/* Bottom Right - JV Leaderboard */}
            <div className="card p-4 md:p-6">
              <div className="flex items-center justify-between mb-4 md:mb-6">
                <h2 className="text-lg md:text-xl font-bold text-gray-900" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>2026 JV Leaderboard</h2>
                <Link to="/stats" className="text-edina-green font-medium text-sm hover:underline">
                  Full Stats
                </Link>
              </div>
              <div className="space-y-2">
                {jvPlayers.length > 0 ? (
                  jvPlayers.map((player, index) => (
                    <div key={index} className="flex items-center p-2 md:p-3 bg-gray-50 rounded-lg">
                      <div className="flex-grow">
                        <div className="font-semibold text-gray-900 text-sm md:text-base">{player.name}</div>
                      </div>
                      <div className="text-right">
                        <span className="font-bold text-edina-green text-base md:text-lg">{player.average?.toFixed(1)}</span>
                        <span className="text-xs text-gray-500 ml-1">avg</span>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center text-gray-500 py-6">First tee 4/20 at Chaska Town Course — leaderboard lights up after Round 1.</div>
                )}
              </div>
            </div>
          </div>
        ) : (
          /* Pre-season / no-results layout: season kickoff module */
          <div className="card p-10 text-center">
            <div className="w-16 h-16 bg-edina-green/10 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-edina-green" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
            </div>
            <h3 className="text-xl font-bold text-gray-900 mb-2" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>
              {`${season} Season`}
            </h3>
            {info.captains?.length > 0 && (
              <p className="text-gray-900 font-medium mb-2">Captains: {info.captains.join(' and ')}</p>
            )}
            {info.leagueStart && (
              <p className="text-gray-600 max-w-xl mx-auto mb-2">The MSHSL golf season starts {info.leagueStart}. Edina's tryout dates will be posted here.</p>
            )}
            <p className="text-gray-600 max-w-xl mx-auto">The roster posts after tryouts and the schedule posts when it is released. Results and leaderboards return with the first event.</p>
            <div className="flex flex-wrap items-center justify-center gap-x-6 gap-y-2 mt-4">
              <Link to="/roster" className="inline-flex items-center gap-1 text-edina-green font-semibold hover:underline">
                {season} Roster →
              </Link>
              <Link to="/stats" className="inline-flex items-center gap-1 text-edina-green font-semibold hover:underline">
                {season - 1} Results →
              </Link>
            </div>
          </div>
        )}
      </section>

      {/* More Than A Team: off-course photos, shown whole. Reed, December 2026: these add
          depth and show the team as a family, so they stay on Home. The first one is the
          most recent. */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-10 md:pb-14">
        <h2 className="text-2xl md:text-3xl font-bold text-gray-900" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>More Than A Team</h2>
        <div className="w-16 h-1 bg-edina-green mt-2 mb-6 rounded-full"></div>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3 md:gap-4">
          {OFF_COURSE_PHOTOS.map((photo, i) => (
            <img
              key={photo.src}
              {...responsive(photo.src, i === 0 ? '(min-width: 768px) 33vw, 100vw' : '(min-width: 768px) 33vw, 50vw')}
              alt={photo.alt}
              width={photo.width}
              height={photo.height}
              loading="lazy"
              decoding="async"
              className={`w-full h-auto rounded-lg aspect-[4/3] object-cover ${i === 0 ? 'col-span-2 md:col-span-1' : ''}`}
            />
          ))}
        </div>
      </section>

      {/* State titles band: one wide photo, shown inside the page width so it stays sharp,
          with the title years set in the open grass at the bottom. Added with the
          December 2026 redesign. The years come from src/data/titles.js, the same list
          the History page uses. */}
      <section className="bg-edina-forest">
        <div className="titles-band relative isolate overflow-hidden max-w-7xl mx-auto min-h-[420px] md:min-h-[500px] flex flex-col justify-end">
          <img
            {...responsive(TITLES_PHOTO.src, '(min-width: 1280px) 1280px, 100vw')}
            alt={TITLES_PHOTO.alt}
            width={TITLES_PHOTO.width}
            height={TITLES_PHOTO.height}
            loading="lazy"
            decoding="async"
            className="titles-band-photo absolute inset-0 -z-10 w-full h-full object-cover"
          />
          <div className="titles-band-tone absolute inset-0 -z-10"></div>
          <div className="px-4 sm:px-6 lg:px-8 pb-6 md:pb-9">
            <h2 className="text-4xl md:text-6xl font-bold uppercase text-white leading-none" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>
              {championshipYears.length} state team titles
            </h2>
            <ul className="mt-3 md:mt-4 flex flex-wrap gap-2 md:gap-2.5" aria-label="Title years">
              {[...championshipYears].sort((a, b) => a - b).map(year => (
                <li
                  key={year}
                  className="titles-band-year px-2 md:px-3 py-0.5 rounded text-lg md:text-2xl font-semibold"
                  style={{ fontFamily: "'Barlow Condensed', sans-serif" }}
                >
                  {year}
                </li>
              ))}
            </ul>
            <Link to="/history" className="inline-block mt-4 text-sm md:text-base text-white font-medium underline underline-offset-4 hover:text-green-100">
              See the program history
            </Link>
          </div>
        </div>
      </section>
    </div>
  )
}

export default Home
