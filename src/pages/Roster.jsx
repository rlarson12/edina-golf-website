import { useState, useMemo } from 'react'
import { Link } from 'react-router-dom'
import { defaultSeason, seasonData, pastSeasons, FIRST_ROSTER_SEASON, namedCaptains } from '../data/seasons'
import SEO from '../components/SEO'
import PageBanner from '../components/PageBanner'
import PhotoBand from '../components/PhotoBand'


// The Roster page shows one season: the current one (src/data/seasons.js).
// The Past Seasons page renders this same component for an older season, with
// `season` set and `embedded` true so it supplies its own heading and picker.
function Roster({ season: seasonProp, embedded = false }) {
  const [filter, setFilter] = useState('all')
  const [selectedPlayer, setSelectedPlayer] = useState(null)

  const season = Number(seasonProp || defaultSeason())
  // Newest past season that has a roster page (2026 is the first built for this layout).
  const lastRosterSeason = pastSeasons().find(y => y >= FIRST_ROSTER_SEASON)
  const sd = useMemo(() => seasonData(season), [season])
  const players = sd.players

  // No roster posted for this season yet: show named captains and placeholders.
  const isPreSeason = players.length === 0
  const preSeasonCaptains = useMemo(() => (isPreSeason ? namedCaptains(season) : []), [isPreSeason, season])

  const activeHeatmap = sd.heatmap
  const allEventHeaders = activeHeatmap?.eventHeaders || []

  // Build event info map for holes lookup
  const eventInfoMap = useMemo(() => {
    const map = {}
    const allEvents = [...sd.events, ...sd.jvEvents]
    allEvents.forEach(event => {
      if (event.name) {
        map[event.name.toLowerCase()] = {
          par: event.par || 72,
          holes: event.holes || 18
        }
      }
    })
    return map
  }, [sd])

  // Get holes for an event header
  const getEventHoles = (eventHeader) => {
    const eventName = eventHeader?.replace(/^\d{2}\/\d{2} - /, '') || ''
    const eventNameLower = eventName.toLowerCase()
    if (eventInfoMap[eventNameLower]) return eventInfoMap[eventNameLower].holes
    const matchingKey = Object.keys(eventInfoMap).find(key =>
      key.startsWith(eventNameLower) || eventNameLower.startsWith(key)
    )
    return matchingKey ? eventInfoMap[matchingKey].holes : 18
  }

  // Calculate weighted averages for all players
  const playerAveragesMap = useMemo(() => {
    const map = {}
    activeHeatmap?.playerScores?.forEach(player => {
      let totalStrokes = 0
      let totalHoles = 0

      player.scores.forEach((score, idx) => {
        if (score !== null && score > 0) {
          const eventHeader = allEventHeaders[idx] || ''
          const holes = getEventHoles(eventHeader)
          totalStrokes += score
          totalHoles += holes
        }
      })

      if (totalHoles > 0) {
        map[player.name] = (totalStrokes / totalHoles) * 18
      }
    })
    return map
  }, [eventInfoMap, allEventHeaders])

  // Placeholder cards for pre-season. No varsity or JV labels: team sizes are not known yet.
  const placeholderPlayers = useMemo(() => {
    const cards = []
    for (let i = 0; i < 12; i++) {
      cards.push({ id: `open-${i}` })
    }
    return cards
  }, [])

  const filteredPlaceholders = placeholderPlayers

  const filteredPlayers = useMemo(() => {
    if (filter === 'all') return players
    return players.filter(player => player.team === filter)
  }, [players, filter])

  const getGradeLabel = (grade) => {
    switch (grade) {
      case 8: return '8th Grade'
      case 9: return 'Freshman'
      case 10: return 'Sophomore'
      case 11: return 'Junior'
      case 12: return 'Senior'
      default: return ''
    }
  }

  const getTeamBadge = (team) => {
    switch (team) {
      case 'varsity':
        return 'bg-edina-green-dark text-white'
      case 'jv':
        return 'bg-blue-100 text-blue-800'
      case 'development':
        return 'bg-gray-100 text-gray-700'
      default:
        return 'bg-gray-100 text-gray-700'
    }
  }

  // Filter button counts
  const filterCounts = useMemo(() => {
    if (isPreSeason) {
      return { all: 20, varsity: 10, jv: 10 }
    }
    return {
      all: players.length,
      varsity: players.filter(p => p.team === 'varsity').length,
      jv: players.filter(p => p.team === 'jv').length,
    }
  }, [isPreSeason, players])

  // Format MM/DD date string to readable format
  const formatHeatmapDate = (header) => {
    const dateMatch = header.match(/^(\d{2})\/(\d{2})/)
    if (!dateMatch) return ''
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    return `${months[parseInt(dateMatch[1], 10) - 1]} ${parseInt(dateMatch[2], 10)}`
  }

  // Build a set of in-progress multi-day events keyed by base event name.
  // An event is "in-progress" when its Day-1/R1 entry has scores but the Day-2/R2/Final
  // entry exists and is empty (no teamScore). Used to:
  //   1. Append "(R1)" suffix to the event label on the player card
  //   2. Force individualFinish=null on partial results (defense-in-depth vs stale data)
  // Canonical presentation rule per Alfred 2026-05-12: never imply final result before final.
  const inProgressMultiDayEvents = useMemo(() => {
    const allEvents = [...sd.events, ...sd.jvEvents]

    // Group events by canonical base name (stripped of Day 1/Day 2/Final/R1/R2 suffix)
    const byBase = {}
    const stripSuffix = (name) => name.replace(/ (Day [12]|Final|R[12]|Round [12])$/i, '').trim()
    allEvents.forEach(e => {
      if (!e.name) return
      const base = stripSuffix(e.name)
      if (!byBase[base]) byBase[base] = []
      byBase[base].push(e)
    })

    const inProgress = new Set()
    Object.entries(byBase).forEach(([base, entries]) => {
      // Multi-day signal: multiple entries OR a single entry with isMultiDay/totalRounds>1
      const isMulti = entries.length > 1
        || entries.some(e => e.isMultiDay === true || (e.totalRounds && e.totalRounds > 1))
      if (!isMulti) return
      // In-progress = at least one entry has scores AND at least one entry has no teamScore
      const someScored = entries.some(e => e.teamScore && String(e.teamScore).trim() && String(e.teamScore).toLowerCase() !== 'null')
      const someEmpty = entries.some(e => !e.teamScore || !String(e.teamScore).trim() || String(e.teamScore).toLowerCase() === 'null')
      if (someScored && someEmpty) inProgress.add(base)
    })
    return inProgress
  }, [sd])

  // Build supplemental lookup from playerStats2026 for individualFinish + matchResult
  // Also resolves Four-Ball pair results: each player in a pair inherits the pair's result
  const playerStats2026Extra = useMemo(() => {
    // Map eventId → MM/DD using both schedule lists
    const eventDateMap = {}
    ;[...sd.schedule, ...sd.jvSchedule].forEach(e => {
      if (e.id && e.dateISO) {
        const parts = e.dateISO.split('-')
        eventDateMap[e.id] = `${parts[1]}/${parts[2]}`
      }
    })

    // Build a player → mmdd → matchResult map from match play pair data in schedule
    // Covers Four-Ball: { pair: ["A", "B"], result: "Won 3&2" }
    const pairResultMap = {} // key: `playerName::mmdd` → result string
    ;[...sd.schedule, ...sd.jvSchedule].forEach(e => {
      if (e.format !== 'matchplay' || !e.matches?.length || !e.dateISO) return
      const parts = e.dateISO.split('-')
      const mmdd = `${parts[1]}/${parts[2]}`
      e.matches.forEach(match => {
        const result = match.result || null
        if (!result) return
        // Pair format: { pair: ["A", "B"], result }
        if (Array.isArray(match.pair)) {
          match.pair.forEach(playerName => {
            pairResultMap[`${playerName}::${mmdd}`] = result
          })
        }
        // Legacy individual format: { player: "A", result }
        if (match.player) {
          pairResultMap[`${match.player}::${mmdd}`] = result
        }
      })
    })

    const map = {}
    ;sd.playerStats.forEach(player => {
      player.scores.forEach(s => {
        const mmdd = eventDateMap[s.eventId]
        if (!mmdd) return
        const key = `${player.name}::${mmdd}`
        map[key] = {
          individualFinish: s.individualFinish || null,
          // Prefer explicit matchResult on score entry; fall back to pair lookup
          matchResult: s.matchResult || pairResultMap[key] || null,
        }
      })
    })

    // Also inject pair results for players whose score entries may not have matchResult
    // (e.g. match play events with no stroke score recorded)
    Object.entries(pairResultMap).forEach(([key, result]) => {
      if (!map[key]) map[key] = { individualFinish: null, matchResult: result }
      else if (!map[key].matchResult) map[key].matchResult = result
    })

    return map
  }, [sd])

  // Look up event info (par, holes) by event name
  const lookupEventInfo = (eventName) => {
    const eventNameLower = eventName.toLowerCase()
    let eventInfo = eventInfoMap[eventNameLower]
    if (!eventInfo) {
      const matchingKey = Object.keys(eventInfoMap).find(key =>
        key.startsWith(eventNameLower) || eventNameLower.startsWith(key)
      )
      eventInfo = matchingKey ? eventInfoMap[matchingKey] : { par: 72, holes: 18 }
    }
    return eventInfo
  }

  // Get player scores from heatmap data, combining multi-round events
  const getPlayerScores = (playerName) => {
    const playerData = activeHeatmap?.playerScores?.find(p => p.name === playerName)
    const eventHeaders = activeHeatmap?.eventHeaders || []

    if (!playerData) return []

    const rawScores = playerData.scores.map((score, idx) => {
      const header = eventHeaders[idx] || ''
      const eventName = header.replace(/^\d{2}\/\d{2} - /, '') || `Event ${idx + 1}`
      const eventInfo = lookupEventInfo(eventName)
      const mmdd = header.match(/^(\d{2}\/\d{2})/)?.[1] || null
      const extra = mmdd ? (playerStats2026Extra[`${playerName}::${mmdd}`] || {}) : {}
      return {
        idx,
        date: formatHeatmapDate(header),
        event: eventName,
        score,
        par: eventInfo.par,
        holes: eventInfo.holes,
        toPar: (score && eventInfo.par) ? score - eventInfo.par : null,
        individualFinish: extra.individualFinish || null,
        matchResult: extra.matchResult || null,
        mmdd,
      }
    })

    const combined = []
    const consumed = new Set()

    for (let i = 0; i < rawScores.length; i++) {
      if (consumed.has(i)) continue
      const s = rawScores[i]

      // Multi-round pair detection: "X Day 1" + ("X Day 2" OR "X Final")
      if (s.event.endsWith('Day 1')) {
        const baseName = s.event.replace(/ Day 1$/, '')
        const finalIdx = rawScores.findIndex((f, j) =>
          j > i && !consumed.has(j)
            && (f.event === `${baseName} Final` || f.event === `${baseName} Day 2`)
        )

        if (finalIdx !== -1) {
          const f = rawScores[finalIdx]
          consumed.add(finalIdx)

          const r1 = s.score
          const r2 = f.score
          const hasR1 = r1 !== null
          const hasR2 = r2 !== null

          if (!hasR1 && !hasR2) continue

          // In-progress: R1 in, R2 not yet. Render as standalone (R1) with no finish.
          if (hasR1 && !hasR2) {
            combined.push({
              ...s,
              event: `${baseName} (R1)`,
              individualFinish: null,
              matchResult: null,
              isPartialRound: true,
            })
            continue
          }

          // R1 not yet, R2 in (rare/unusual): render R2 with same partial treatment
          if (!hasR1 && hasR2) {
            combined.push({
              ...f,
              event: `${baseName} (R2)`,
              individualFinish: null,
              matchResult: null,
              isPartialRound: true,
            })
            continue
          }

          // Both rounds in: collapse to one row with full 36-hole total and final finish
          const totalScore = r1 + r2
          const totalPar = (s.par || 0) + (f.par || 0)
          const totalHoles = (s.holes || 0) + (f.holes || 0)

          combined.push({
            date: `${s.date}`,
            event: baseName,
            score: totalScore,
            rounds: [r1, r2],
            roundPars: [s.par, f.par],
            par: totalPar,
            holes: totalHoles,
            toPar: totalPar ? totalScore - totalPar : null,
            isMultiRound: true,
            individualFinish: s.individualFinish || f.individualFinish || null,
            matchResult: s.matchResult || f.matchResult || null,
          })
          continue
        }
      }

      // No Day-1 suffix but the SAME event name appears in a later header column
      // (e.g. JV Prep Invite at heatmap idx N for R1 and idx N+1 for R2 — both labeled
      // identically without Day 1/Day 2 suffix). Collapse the pair.
      const dupIdx = rawScores.findIndex((f, j) =>
        j > i && !consumed.has(j) && f.event === s.event
      )
      if (dupIdx !== -1) {
        const f = rawScores[dupIdx]
        const r1 = s.score
        const r2 = f.score
        const hasR1 = r1 !== null
        const hasR2 = r2 !== null

        if (!hasR1 && !hasR2) {
          consumed.add(dupIdx)
          continue
        }

        // Both rounds in — collapse to 36-hole row.
        if (hasR1 && hasR2) {
          consumed.add(dupIdx)
          const totalScore = r1 + r2
          const totalPar = (s.par || 0) + (f.par || 0)
          const totalHoles = (s.holes || 0) + (f.holes || 0)
          combined.push({
            date: `${s.date}`,
            event: s.event,
            score: totalScore,
            rounds: [r1, r2],
            roundPars: [s.par, f.par],
            par: totalPar,
            holes: totalHoles,
            toPar: totalPar ? totalScore - totalPar : null,
            isMultiRound: true,
            // FINAL finish lives on the Day-2 entry (later date). Prefer f over s.
            individualFinish: f.individualFinish || s.individualFinish || null,
            matchResult: f.matchResult || s.matchResult || null,
          })
          continue
        }

        // Only one round has a score — event is still in progress.
        const present = hasR1 ? s : f
        const roundLabel = hasR1 ? 'R1' : 'R2'
        consumed.add(dupIdx)
        combined.push({
          ...present,
          event: `${s.event} (${roundLabel})`,
          individualFinish: null,
          matchResult: null,
          isPartialRound: true,
        })
        continue
      }

      // No Day-1 suffix and no duplicate later — but event is flagged as in-progress
      // multi-day via events2026/jvEvents2026 metadata (R2 entry exists but no
      // heatmap header yet). Append (R1) and force-null finish.
      if (s.score !== null && inProgressMultiDayEvents.has(s.event)) {
        combined.push({
          ...s,
          event: `${s.event} (R1)`,
          individualFinish: null,
          matchResult: null,
          isPartialRound: true,
        })
        continue
      }

      if (s.score !== null) {
        combined.push({ ...s })
      }
    }

    return combined.reverse()
  }

  // Calculate weighted 18-hole average from scores
  const getWeightedAverage = (scores) => {
    if (!scores || scores.length === 0) return null

    let totalStrokes = 0
    let totalHoles = 0

    scores.forEach(s => {
      if (s.score && s.holes) {
        totalStrokes += s.score
        totalHoles += s.holes
      }
    })

    if (totalHoles === 0) return null

    const strokesPerHole = totalStrokes / totalHoles
    return strokesPerHole * 18
  }

  // Class breakdown (only meaningful in live mode)
  // One entry per class on the roster, oldest first. Counts every grade, including 8th graders.
  const classBreakdown = useMemo(() => {
    const plural = { 12: 'Seniors', 11: 'Juniors', 10: 'Sophomores', 9: 'Freshmen', 8: '8th Graders' }
    const byGrade = {}
    players.forEach(p => {
      if (!p.grade) return
      if (!byGrade[p.grade]) byGrade[p.grade] = { grade: p.grade, gradYear: p.gradYear, count: 0, label: plural[p.grade] || `Grade ${p.grade}` }
      byGrade[p.grade].count++
    })
    return Object.values(byGrade).sort((a, b) => b.grade - a.grade)
  }, [players])

  // One captain card. Clickable when the season has stats to open; plain otherwise.
  const renderCaptainCard = (player, i, clickable) => {
    const weightedAvg = playerAveragesMap[player.name]
    const body = (
      <div className="flex items-start gap-4">
            <div className="flex-shrink-0 w-16 h-16 rounded-full overflow-hidden ring-2 ring-edina-gold ring-offset-2 ring-offset-edina-forest">
              {player.photo ? (
                <img src={player.photo} alt={player.name} loading="lazy" decoding="async" className="w-full h-full object-cover" style={{ objectPosition: player.photoPosition || 'center top' }} />
              ) : (
                <div className="w-full h-full bg-edina-green/30 flex items-center justify-center">
                  <span className="text-2xl font-bold text-white">{player.name.split(' ').map(n => n[0]).join('')}</span>
                </div>
              )}
            </div>
            <div>
              <div className="flex items-center gap-2 mb-1">
                <svg className="w-3.5 h-3.5 text-edina-gold" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                </svg>
                <span className="text-xs font-bold text-edina-gold uppercase tracking-wider">Team Captain</span>
              </div>
              <h3 className="text-lg font-bold text-white" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>{player.name}</h3>
              <p className="text-green-200 text-sm">{getGradeLabel(player.grade)} • Class of {player.gradYear}</p>
              {weightedAvg && <p className="text-green-300 text-sm mt-1">Avg {weightedAvg.toFixed(1)}</p>}
            </div>
          </div>
    )
    return clickable ? (
      <button
        key={i}
        onClick={() => setSelectedPlayer(player)}
        className="bg-edina-forest text-white rounded-lg p-5 hover:bg-edina-forest/90 transition-colors text-left w-full"
      >
        {body}
      </button>
    ) : (
      <div key={i} className="bg-edina-forest text-white rounded-lg p-5 text-left w-full">
        {body}
      </div>
    )
  }

  // The page photo is layered into a band that carries the page's own words (see
  // PhotoBand). Past Seasons embeds this page and shows the plain cards instead.
  const ROSTER_PHOTO = {
    src: '/images/banner-walking-water-dacotah-ridge-2026.webp',
    alt: 'An Edina player carrying his bag past the water at Dacotah Ridge, May 2026',
  }

  return (
    <div>
      {!embedded && (
      <>
      <SEO
        title="Roster"
        description={isPreSeason
          ? `The ${season} Edina Boys Golf roster is posted after tryouts.`
          : `Meet the ${season} Edina Boys Golf roster — ${filterCounts.varsity} varsity and ${filterCounts.jv} JV Hornets competing for a state title.`}
        path="/roster"
        players={players}
      />
      <PageBanner
        title={`${season} Roster`}
        subtitle={isPreSeason ? 'Roster posts after tryouts' : `${filterCounts.varsity} Varsity · ${filterCounts.jv} JV`}
      />
      </>
      )}

      <div className={embedded ? '' : 'page-container'}>
        {/* Filter Buttons — hidden until the season has a roster */}
        <div className={isPreSeason ? 'hidden' : 'flex flex-wrap gap-2 mb-6'}>
          {[
            { value: 'all', label: 'All' },
            { value: 'varsity', label: 'Varsity' },
            { value: 'jv', label: 'JV' },
          ].map((option) => (
            <button
              key={option.value}
              onClick={() => setFilter(option.value)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                filter === option.value
                  ? 'bg-edina-green-dark text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {option.label} ({filterCounts[option.value]})
            </button>
          ))}
        </div>

        {/* ── PRE-SEASON: named captains, a note, and placeholder cards ── */}
        {isPreSeason ? (
          <>
          {preSeasonCaptains.length > 0 && (
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-3">
                <svg className="w-4 h-4 text-edina-gold" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                </svg>
                <span className="text-sm font-bold text-gray-700 uppercase tracking-widest" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>{season} Team Captains</span>
              </div>
              <div className="grid gap-4 sm:grid-cols-2">
                {preSeasonCaptains.map((player, i) => renderCaptainCard(player, i, false))}
              </div>
            </div>
          )}
          <PhotoBand firstScreen {...ROSTER_PHOTO} split="52%" position="58% 30%" phonePosition="62% 30%" className="mb-6">
            <h2 className="text-2xl md:text-3xl font-bold leading-tight" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>The {season} roster is set after tryouts</h2>
            <p className="text-green-100 mt-2">Varsity and JV players, photos and scoring averages are posted here once the coaches name the team.</p>
            {lastRosterSeason && (
              <Link to={`/past-seasons/${lastRosterSeason}?view=roster`} className="inline-flex items-center gap-1 font-semibold text-white underline underline-offset-4 hover:text-green-100 mt-3">
                See the {lastRosterSeason} roster →
              </Link>
            )}
          </PhotoBand>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {filteredPlaceholders.map((placeholder) => (
              <div
                key={placeholder.id}
                className="card-static p-5 text-left w-full"
              >
                <div className="flex items-start gap-4">
                  {/* Placeholder Avatar */}
                  <div className="flex-shrink-0 w-14 h-14 bg-gradient-to-br from-gray-200 to-gray-100 rounded-full flex items-center justify-center border-2 border-gray-200">
                    <svg className="w-7 h-7 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                    </svg>
                  </div>

                  {/* Info */}
                  <div className="flex-grow min-w-0">
                    <div className="flex items-center gap-2 flex-wrap">
                      <h3 className="font-semibold text-gray-600">TBD</h3>
                    </div>
                    <div className="text-sm text-gray-500 mt-1">
                      Named after tryouts
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
          </>
        ) : (
          /* ── LIVE ROSTER GRID ── */
          <>
          {/* Captain featured cards */}
          {filteredPlayers.some(p => p.isCaptain) && (
            <div className="mb-6">
              <div className="flex items-center gap-2 mb-3">
                <svg className="w-4 h-4 text-edina-gold" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                </svg>
                <span className="text-sm font-bold text-gray-700 uppercase tracking-widest" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>{season} Team Captains</span>
              </div>
              <div className="grid gap-4 sm:grid-cols-2">
                {filteredPlayers.filter(p => p.isCaptain).map((player, i) => renderCaptainCard(player, i, true))}
              </div>
            </div>
          )}
          {/* Captains have the featured cards above, so the grid lists everyone else. */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {filteredPlayers.filter(p => !p.isCaptain).map((player, index) => {
              const weightedAvg = playerAveragesMap[player.name]

              return (
                <button
                  key={index}
                  onClick={() => setSelectedPlayer(player)}
                  className="card p-5 hover:shadow-lg transition-shadow text-left w-full"
                >
                  <div className="flex items-start gap-4">
                    {/* Avatar */}
                    <div className={`flex-shrink-0 w-14 h-14 rounded-full overflow-hidden ${
                      player.isCaptain
                        ? 'ring-2 ring-edina-gold ring-offset-2'
                        : 'border-2 border-edina-green/30'
                    }`}>
                      {player.photo ? (
                        <img
                          src={player.photo}
                          alt={player.name}
                          loading="lazy"
                          decoding="async"
                          className="w-full h-full object-cover"
                          style={{ objectPosition: player.photoPosition || 'center top' }}
                        />
                      ) : (
                        <div className="w-full h-full bg-gradient-to-br from-edina-green/20 to-edina-green/10 flex items-center justify-center">
                          <span className="text-xl font-bold text-edina-green">
                            {player.name.split(' ').map(n => n[0]).join('')}
                          </span>
                        </div>
                      )}
                    </div>

                    {/* Info */}
                    <div className="flex-grow min-w-0">
                      <div className="flex items-center gap-2 flex-wrap">
                        <h3 className="font-semibold text-gray-900 truncate">{player.name}</h3>
                      </div>
                      {player.isCaptain && (
                        <div className="flex items-center gap-1 mt-0.5">
                          <svg className="w-3 h-3 text-edina-gold-dark" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                          </svg>
                          <span className="text-xs font-bold text-edina-gold-dark">Team Captain</span>
                        </div>
                      )}
                      <div className="text-sm text-gray-600 mt-1">
                        {getGradeLabel(player.grade)} • Class of {player.gradYear}
                      </div>
                      <div className="flex items-center gap-3 mt-2">
                        <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${getTeamBadge(player.team)}`}>
                          {player.team === 'jv' ? 'JV' : player.team.charAt(0).toUpperCase() + player.team.slice(1)}
                        </span>
                        {weightedAvg && (
                          <span className="text-sm text-gray-600">
                            Avg: <span className="font-medium text-gray-700">{weightedAvg.toFixed(1)}</span>
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                </button>
              )
            })}
          </div>
          </>
        )}

        {/* Class Breakdown — built from the roster itself, hidden in pre-season */}
        {!isPreSeason && embedded && (
          <div className="mt-8 card p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Class Breakdown</h3>
            <div className="grid grid-cols-3 sm:grid-cols-5 gap-x-4 gap-y-5">
              {classBreakdown.map(c => (
                <div key={c.gradYear} className="text-center">
                  <div className="text-2xl font-bold text-edina-green">{c.count}</div>
                  <div className="text-sm text-gray-900">{c.label}</div>
                  <div className="text-xs text-gray-500">Class of {c.gradYear}</div>
                </div>
              ))}
            </div>
          </div>
        )}
        {!isPreSeason && !embedded && (
          <PhotoBand {...ROSTER_PHOTO} split="52%" position="58% 30%" phonePosition="62% 30%" className="mt-8">
            <h3 className="text-2xl md:text-3xl font-bold leading-tight" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>Class Breakdown</h3>
            <dl className="mt-4 grid grid-cols-3 sm:grid-cols-5 gap-x-4 gap-y-5">
              {classBreakdown.map(c => (
                <div key={c.gradYear}>
                  <dd className="text-3xl font-bold leading-none" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>{c.count}</dd>
                  <dt className="text-sm text-white mt-1">{c.label}</dt>
                  <div className="text-xs text-green-100">Class of {c.gradYear}</div>
                </div>
              ))}
            </dl>
          </PhotoBand>
        )}
      </div>

      {/* Player Stats Modal — only in live mode */}
      {!isPreSeason && selectedPlayer && (
        <div
          className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4"
          onClick={() => setSelectedPlayer(null)}
        >
          <div
            className="bg-white rounded-lg max-w-md w-full max-h-[85vh] overflow-hidden shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Modal Header */}
            <div className="bg-edina-green-dark p-4 text-white">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 rounded-full overflow-hidden">
                    {selectedPlayer.photo ? (
                      <img
                        src={selectedPlayer.photo}
                        alt={selectedPlayer.name}
                        className="w-full h-full object-cover"
                        style={{ objectPosition: selectedPlayer.photoPosition || 'center top' }}
                      />
                    ) : (
                      <div className="w-full h-full bg-white/20 flex items-center justify-center">
                        <span className="text-lg font-bold">
                          {selectedPlayer.name.split(' ').map(n => n[0]).join('')}
                        </span>
                      </div>
                    )}
                  </div>
                  <div>
                    <h2 className="text-xl font-bold">{selectedPlayer.name}</h2>
                    <p className="text-green-100 text-sm">
                      {getGradeLabel(selectedPlayer.grade)} • {selectedPlayer.team === 'jv' ? 'JV' : 'Varsity'}
                    </p>
                    {selectedPlayer.isCaptain && (
                      <span className="inline-flex items-center gap-1 text-xs font-bold text-edina-gold mt-0.5">
                        <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 24 24">
                          <path d="M11.049 2.927c.3-.921 1.603-.921 1.902 0l1.519 4.674a1 1 0 00.95.69h4.915c.969 0 1.371 1.24.588 1.81l-3.976 2.888a1 1 0 00-.363 1.118l1.518 4.674c.3.922-.755 1.688-1.538 1.118l-3.976-2.888a1 1 0 00-1.176 0l-3.976 2.888c-.783.57-1.838-.197-1.538-1.118l1.518-4.674a1 1 0 00-.363-1.118l-3.976-2.888c-.784-.57-.38-1.81.588-1.81h4.914a1 1 0 00.951-.69l1.519-4.674z" />
                        </svg>
                        Team Captain
                      </span>
                    )}
                  {/* Social / profile links */}
                  {(selectedPlayer.instagram || selectedPlayer.ajgaUrl || selectedPlayer.jgsUrl) && (
                    <div className="flex items-center gap-2 mt-1.5 flex-wrap">
                      {selectedPlayer.instagram && (
                        <a
                          href={`https://www.instagram.com/${selectedPlayer.instagram}/`}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-white/20 hover:bg-white/30 text-white text-xs font-medium transition-colors"
                        >
                          <svg className="w-3 h-3" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z"/>
                          </svg>
                          @{selectedPlayer.instagram}
                        </a>
                      )}
                      {selectedPlayer.ajgaUrl && (
                        <a
                          href={selectedPlayer.ajgaUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-white/20 hover:bg-white/30 text-white text-xs font-medium transition-colors"
                        >
                          AJGA
                        </a>
                      )}
                      {selectedPlayer.jgsUrl && (
                        <a
                          href={selectedPlayer.jgsUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded bg-white/20 hover:bg-white/30 text-white text-xs font-medium transition-colors"
                        >
                          JGS
                        </a>
                      )}
                    </div>
                  )}
                  </div>
                </div>
                <button
                  onClick={() => setSelectedPlayer(null)}
                  className="p-1 hover:bg-white/20 rounded-full transition-colors"
                >
                  <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                  </svg>
                </button>
              </div>
            </div>

            {/* Stats Summary */}
            {(() => {
              const scores = getPlayerScores(selectedPlayer.name)
              const weightedAvg = getWeightedAverage(scores)
              // Count single rounds, the same way the Stats leaderboard does. The score
              // history below pairs two-day events into one line, so it cannot be used here.
              const validScores = (activeHeatmap?.playerScores?.find(p => p.name === selectedPlayer.name)?.scores || [])
                .filter(s => typeof s === 'number' && s > 50)
              const lowRound = validScores.length > 0 ? Math.min(...validScores) : '-'

              return (
                <>
                  <div className="grid grid-cols-3 gap-4 p-4 bg-gray-50 border-b">
                    <div className="text-center">
                      <div className="text-2xl font-bold text-edina-green">
                        {weightedAvg?.toFixed(1) || '-'}
                      </div>
                      <div className="text-sm text-gray-600">Average</div>
                    </div>
                    <div className="text-center">
                      <div className="text-2xl font-bold text-gray-900">{lowRound}</div>
                      <div className="text-sm text-gray-600">Low Round</div>
                    </div>
                    <div className="text-center">
                      <div className="text-2xl font-bold text-gray-900">{validScores.length}</div>
                      <div className="text-sm text-gray-600">Rounds</div>
                    </div>
                  </div>

                  {/* Score History */}
                  <div className="p-4 overflow-y-auto max-h-[40vh]">
                    <h3 className="font-semibold text-gray-900 mb-3">Score History</h3>
                    {scores.length > 0 ? (
                      <div className="space-y-2">
                        {scores.map((s, idx) => {
                          const toParStr = s.toPar === 0 ? 'E' :
                            s.toPar > 0 ? `+${s.toPar}` : `${s.toPar}`
                          const isUnderPar = s.toPar < 0

                          // Match result badge color
                          const matchResultLower = s.matchResult?.toLowerCase() || ''
                          const isMatchWin = matchResultLower.startsWith('won')
                          const isMatchLoss = matchResultLower.startsWith('lost')

                          return (
                            <div key={idx} className="rounded-lg overflow-hidden">
                              <div className="flex items-center justify-between p-3 bg-gray-50">
                                <div className="flex-grow min-w-0 mr-3">
                                  <div className="flex items-center gap-2">
                                    <span className="text-sm font-medium text-edina-green whitespace-nowrap">{s.date}</span>
                                    <span className="text-sm text-gray-700 truncate">{s.event}</span>
                                  </div>
                                </div>
                                <div className="flex items-center gap-2 flex-shrink-0">
                                  {s.isMultiRound ? (
                                    <>
                                      <span className="text-sm">
                                        {s.rounds.map((r, i) => {
                                          const rPar = s.roundPars?.[i]
                                          const rUnder = r !== null && rPar && r < rPar
                                          return (
                                            <span key={i}>
                                              {i > 0 && <span className="text-gray-400">-</span>}
                                              <span className={rUnder ? 'text-red-600 font-medium' : 'text-gray-600'}>{r ?? '-'}</span>
                                            </span>
                                          )
                                        })}
                                      </span>
                                      <span className={`font-bold text-lg ${isUnderPar ? 'text-red-600' : 'text-gray-900'}`}>
                                        {s.score}
                                      </span>
                                    </>
                                  ) : (
                                    <span className={`font-bold text-lg ${isUnderPar ? 'text-red-600' : 'text-gray-900'}`}>
                                      {s.score}
                                    </span>
                                  )}
                                  <span className={`text-sm font-medium ${isUnderPar ? 'text-red-600' : 'text-gray-600'}`}>
                                    ({toParStr})
                                  </span>
                                  {s.individualFinish && (
                                    <span className="text-sm text-gray-600 whitespace-nowrap">{s.individualFinish}</span>
                                  )}
                                </div>
                              </div>
                              {s.matchResult && (
                                <div className="px-3 py-1.5 bg-gray-50 border-t border-gray-100 flex items-center gap-2">
                                  <span className={`inline-flex items-center px-2 py-0.5 rounded text-xs font-medium ${
                                    isMatchWin ? 'bg-green-100 text-green-800'
                                    : isMatchLoss ? 'bg-red-100 text-red-700'
                                    : 'bg-gray-200 text-gray-600'
                                  }`}>
                                    {s.matchResult}
                                  </span>
                                </div>
                              )}
                            </div>
                          )
                        })}
                      </div>
                    ) : (
                      <p className="text-gray-500 text-center py-4">No scores recorded yet.</p>
                    )}
                  </div>
                </>
              )
            })()}
          </div>
        </div>
      )}
    </div>
  )
}

export default Roster
