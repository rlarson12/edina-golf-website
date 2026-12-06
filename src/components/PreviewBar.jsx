import { CURRENT_SEASON, SEASON_INFO, defaultSeason, isPreviewHost } from '../data/seasons'

// Shown on deploy previews and local builds only, never on the live domain.
// Lets a reviewer flip the whole site between the live season and the next one.
function PreviewBar() {
  if (!isPreviewHost()) return null
  const season = defaultSeason()
  const next = CURRENT_SEASON + 1
  // Nothing to switch to until next season's facts are added to SEASON_INFO.
  if (!SEASON_INFO[next]) return null
  const path = typeof window === 'undefined' ? '/' : window.location.pathname
  const options = [
    { year: CURRENT_SEASON, label: `${CURRENT_SEASON} (live now)`, href: `${path}?season=off` },
    { year: next, label: `${next} (pre-season)`, href: `${path}?season=${next}` },
  ]
  return (
    <div className="bg-edina-gold text-gray-900 text-sm">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-2 flex flex-wrap items-center gap-x-3 gap-y-1">
        <span className="font-bold">Preview only.</span>
        <span>Show the site as:</span>
        {options.map(o => (
          <a
            key={o.year}
            href={o.href}
            className={`px-3 py-1 rounded-full font-semibold border border-gray-900 ${
              season === o.year ? 'bg-gray-900 text-white' : 'bg-transparent hover:bg-white/50'
            }`}
          >
            {o.label}
          </a>
        ))}
      </div>
    </div>
  )
}

export default PreviewBar
