import { useParams, useSearchParams, useNavigate } from 'react-router-dom'
import SEO from '../components/SEO'
import PageBanner from '../components/PageBanner'
import PagePhoto from '../components/PagePhoto'
import Schedule from './Schedule'
import Stats from './Stats'
import Roster from './Roster'
import { pastSeasons, FIRST_ROSTER_SEASON } from '../data/seasons'

// Every season older than the current one, behind one year picker.
// Reed chose this in December 2026: the main pages show the current season only,
// and nothing is deleted. A season moves here on its own when CURRENT_SEASON
// changes in src/data/seasons.js; this page needs no edit for a new year.
function PastSeasons() {
  const years = pastSeasons()
  const { year: yearParam } = useParams()
  const [searchParams, setSearchParams] = useSearchParams()
  const navigate = useNavigate()

  const year = years.includes(Number(yearParam)) ? Number(yearParam) : years[0]

  // 2026 is the first season built for the roster layout, so older years have no roster view.
  const views = [
    { id: 'schedule', label: 'Schedule & Results' },
    { id: 'stats', label: 'Stats' },
    ...(year >= FIRST_ROSTER_SEASON ? [{ id: 'roster', label: 'Roster' }] : []),
  ]
  const asked = searchParams.get('view')
  const view = views.some(v => v.id === asked) ? asked : 'schedule'
  const viewLabel = views.find(v => v.id === view).label

  const pickYear = (y) => {
    const query = searchParams.toString()
    navigate(`/past-seasons/${y}${query ? `?${query}` : ''}`)
  }
  const pickView = (id) => {
    const next = new URLSearchParams(searchParams)
    if (id === 'schedule') next.delete('view')
    else next.set('view', id)
    setSearchParams(next, { replace: true })
  }

  return (
    <div>
      <SEO
        title="Past Seasons"
        description="Edina Boys Golf past seasons: schedules, results and stats from earlier years."
        path="/past-seasons"
      />
      <PageBanner title="Past Seasons" subtitle="Schedules, results and stats from earlier years" />

      <div className="page-container">
        {years.length === 0 ? (
          <div className="card-static p-8 text-center text-gray-600">No past seasons are posted yet.</div>
        ) : (
          <>
            <div className="flex flex-wrap items-end gap-x-6 gap-y-4 mb-6 border-b border-gray-200">
              <label className="block pb-3">
                <span className="block text-xs font-semibold uppercase tracking-wider text-gray-600 mb-1">Season</span>
                <select
                  value={year}
                  onChange={(e) => pickYear(e.target.value)}
                  className="block bg-white border border-gray-300 rounded-lg pl-3 pr-8 py-2 text-base font-semibold text-gray-900 focus:outline-none focus:ring-2 focus:ring-edina-green"
                >
                  {years.map(y => (
                    <option key={y} value={y}>{y}</option>
                  ))}
                </select>
              </label>

              <div className="flex gap-1" role="tablist" aria-label={`${year} season sections`}>
                {views.map(v => (
                  <button
                    key={v.id}
                    role="tab"
                    aria-selected={view === v.id}
                    onClick={() => pickView(v.id)}
                    className={`px-3 md:px-4 py-3 text-sm font-semibold whitespace-nowrap border-b-2 -mb-px transition-colors ${
                      view === v.id
                        ? 'border-edina-green text-edina-green'
                        : 'border-transparent text-gray-600 hover:text-gray-900'
                    }`}
                  >
                    {v.label}
                  </button>
                ))}
              </div>
            </div>

            <div className="mb-6">
              <h2 className="text-2xl md:text-3xl font-bold text-gray-900" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>
                {year} {viewLabel}
              </h2>
              <div className="w-16 h-1 bg-edina-green mt-2 rounded-full"></div>
            </div>

            {view === 'schedule' && <Schedule key={year} season={year} embedded />}
            {view === 'stats' && <Stats key={year} season={year} embedded />}
            {view === 'roster' && <Roster key={year} season={year} embedded />}
          </>
        )}
      </div>
      <PagePhoto src="/images/banner-fairway-walk-dacotah-ridge-2026.webp" alt="An Edina player with his bag on a fairway at Dacotah Ridge, May 2026" width={1920} height={1163} />
    </div>
  )
}

export default PastSeasons
