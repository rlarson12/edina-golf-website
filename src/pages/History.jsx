import SEO from '../components/SEO'
import PageBanner from '../components/PageBanner'
import PhotoBand from '../components/PhotoBand'
import { championshipYears } from '../data/titles'
function History() {

  // Individual state champions. Same facts as the notes in the college table below.
  const individualChampions = [
    { player: 'Chris Perry', years: [1978, 1979, 1980] },
    { player: 'Jack Wetzel', years: [2022] },
    { player: 'Torger Ohe', years: [2024] },
  ]
  const firstTitle = Math.min(...championshipYears)
  const latestTitle = Math.max(...championshipYears)

  const collegeGolfers = [
    { gradYear: 2027, player: 'Chase Larson', college: 'Florida Gulf Coast University', notes: 'Committed for Fall 2027' },
    { gradYear: 2026, player: 'Sander Ohe', college: 'Bethel University', notes: '2x MIAC Athlete of the Week as a freshman (Sept. 2026)' },
    { gradYear: '2025', player: 'Torger Ohe', college: 'University of Minnesota', notes: 'Individual State Champion - 2024' },
    { gradYear: '2025', player: 'Sam LaFrenz', college: 'Gustavus Adolphus College', notes: '' },
    { gradYear: '2024', player: 'Gavin Sendar', college: 'Wesleyan University', notes: '' },
    { gradYear: '2024', player: 'Jimmy Abdo', college: 'Huntingdon College', notes: '2025 U.S. Amateur Championship - Round of 8; previously at Gustavus Adolphus College' },
    { gradYear: '2024', player: 'Ben Sanderson', college: 'Amherst College', notes: '' },
    { gradYear: '2024', player: 'Gus Breuer', college: 'Hamilton College', notes: '' },
    { gradYear: '2023', player: 'Parker Hughes', college: 'Eastern Illinois University', notes: '' },
    { gradYear: '2023', player: 'Owen Nielsen', college: 'Williams College', notes: '' },
    { gradYear: '2022', player: 'Jack Wetzel', college: 'University of Minnesota', notes: 'Individual State Champion - 2022' },
    { gradYear: '2022', player: 'Charlie Nasby', college: 'University of St. Thomas', notes: '' },
    { gradYear: '2017', player: 'Jack Ebner', college: 'Miami University (OH)', notes: '' },
    { gradYear: '2015', player: 'Kobi Boe', college: 'University of Nebraska Omaha', notes: '' },
    { gradYear: '2015', player: 'Ben Olson', college: 'University of Loyola Chicago', notes: '' },
    { gradYear: '2015', player: 'Sam Foust', college: 'University of Oregon', notes: '2016 NCAA National Champion (Oregon), Current Associate Head Coach, University of San Diego' },
    { gradYear: '1980', player: 'Chris Perry', college: 'Ohio State University', notes: '3x Individual State Champion (1978, 1979, 1980), PGA Tour Pro, 2025 MN Golf Hall of Fame' },
  ]

  return (
    <div>
      <SEO title="History" description="Edina Boys Golf history — 10 Minnesota state championships, decades of excellence, and a legacy built at Braemar." path="/history" />
      <PageBanner title="Program History" subtitle="A legacy of excellence" />

      <div className="page-container">
        {/* State titles, on a photo band: the school fades in behind the years.
            Until December 2026 this was a centered block of gold tiles and stat cards. */}
        <PhotoBand firstScreen src="/images/edina-high-school-wide.webp" alt="Edina High School" split="60%" position="22% center" phonePosition="30% center" className="mb-16">
          <h2 className="text-3xl md:text-5xl font-bold uppercase leading-none" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>10x State Champions</h2>
          <p className="text-green-100 mt-3">
            Edina has won {championshipYears.length} state team titles, the first in {firstTitle} and the most recent in {latestTitle}.
          </p>
          <ul className="mt-4 flex flex-wrap gap-2 md:gap-2.5" aria-label="Title years">
            {championshipYears.map((year) => (
              <li key={year} className="titles-band-year px-2 md:px-3 py-0.5 rounded text-lg md:text-2xl font-semibold" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>{year}</li>
            ))}
          </ul>
          <dl className="mt-6 grid grid-cols-2 sm:grid-cols-4 gap-x-6 gap-y-4 max-w-xl">
            {[
              [championshipYears.length, 'State Titles'],
              [new Date().getFullYear() - 1954, 'Years of History'],
              [4, 'Titles Since 2014'],
              [2, 'Back-to-Back Titles'],
            ].map(([value, label]) => (
              <div key={label}>
                <dd className="text-3xl md:text-4xl font-bold leading-none" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>{value}</dd>
                <dt className="text-sm text-green-100 mt-1">{label}</dt>
              </div>
            ))}
          </dl>
        </PhotoBand>

        {/* Individual State Champions */}
        <div className="mb-16">
          <div className="mb-8">
            <h2
              className="text-2xl md:text-3xl font-bold text-gray-900"
              style={{ fontFamily: "'Barlow Condensed', sans-serif" }}
            >
              Individual State Champions
            </h2>
            <div className="w-24 h-1 bg-edina-gold mt-2 rounded-full"></div>
            <p className="text-gray-600 mt-3">Hornets who won the state individual title</p>
          </div>
          <div className="grid gap-4 sm:grid-cols-3">
            {individualChampions.map((c) => (
              <div key={c.player} className="card p-5">
                <div className="text-xl font-bold text-gray-900" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>{c.player}</div>
                <div className="flex flex-wrap gap-2 mt-3">
                  {c.years.map((y) => (
                    <span key={y} className="inline-flex items-center px-3 py-1 rounded-md bg-edina-gold/20 text-gray-900 font-bold" style={{ fontFamily: "'Barlow Condensed', sans-serif" }}>{y}</span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* College Golfers Section */}
        <div>
          <div className="mb-8">
            <h2
              className="text-2xl md:text-3xl font-bold text-gray-900"
              style={{ fontFamily: "'Barlow Condensed', sans-serif" }}
            >
              Hornets Playing at the Next Level
            </h2>
            <div className="w-24 h-1 bg-edina-green mt-2 rounded-full"></div>
            <p className="text-gray-600 mt-3">Edina golfers who continued their careers at the collegiate level</p>
          </div>

          {/* Featured Photos. Rule (Reed, Dec 2026): players in college golf this season, top three by profile. See playbook section 12. */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-10">
            <div className="relative rounded-lg overflow-hidden shadow-lg group">
              <img
                src="/images/torger-ohe-minnesota.webp"
                alt="Torger Ohe chipping for the University of Minnesota"
                loading="lazy"
                decoding="async"
                className="w-full h-64 object-cover group-hover:scale-105 transition-transform duration-300"
              />
              <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 via-black/65 to-transparent px-4 pb-4 pt-8">
                <p className="text-white font-semibold">Torger Ohe</p>
                <p className="text-green-200 text-sm">University of Minnesota</p>
              </div>
            </div>
            <div className="relative rounded-lg overflow-hidden shadow-lg group">
              <img
                src="/images/jimmy-abdo-tee-shot.webp"
                alt="Jimmy Abdo watching a tee shot"
                loading="lazy"
                decoding="async"
                className="w-full h-64 object-cover group-hover:scale-105 transition-transform duration-300"
              />
              <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 via-black/65 to-transparent px-4 pb-4 pt-8">
                <p className="text-white font-semibold">Jimmy Abdo</p>
                <p className="text-green-200 text-sm">Huntingdon College</p>
              </div>
            </div>
            <div className="relative rounded-lg overflow-hidden shadow-lg group">
              <img
                src="/images/sander-ohe-bethel.webp"
                alt="Sander Ohe putting for Bethel University"
                loading="lazy"
                decoding="async"
                className="w-full h-64 object-cover group-hover:scale-105 transition-transform duration-300"
              />
              <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/80 via-black/65 to-transparent px-4 pb-4 pt-8">
                <p className="text-white font-semibold">Sander Ohe</p>
                <p className="text-green-200 text-sm">Bethel University</p>
              </div>
            </div>
          </div>

          {/* Desktop Table */}
          <div className="hidden md:block card overflow-hidden">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700 uppercase tracking-wider">
                    Grad Year
                  </th>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700 uppercase tracking-wider">
                    Player
                  </th>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700 uppercase tracking-wider">
                    College
                  </th>
                  <th className="px-6 py-4 text-left text-sm font-semibold text-gray-700 uppercase tracking-wider">
                    Notes
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {collegeGolfers.map((golfer, index) => (
                  <tr key={index} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600">
                      {golfer.gradYear}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="font-medium text-gray-900">{golfer.player}</span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-edina-green font-medium">
                      {golfer.college}
                    </td>
                    <td className="px-6 py-4 text-sm text-gray-600 italic">
                      {golfer.notes && `*${golfer.notes}`}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Mobile Cards */}
          <div className="md:hidden space-y-3">
            {collegeGolfers.map((golfer, index) => (
              <div key={index} className="card p-4">
                <div className="flex justify-between items-start mb-2">
                  <span className="font-semibold text-gray-900">{golfer.player}</span>
                  <span className="text-sm text-gray-600 bg-gray-100 px-2 py-1 rounded">
                    {golfer.gradYear}
                  </span>
                </div>
                <div className="text-sm text-edina-green font-medium mb-1">
                  {golfer.college}
                </div>
                {golfer.notes && (
                  <div className="text-sm text-gray-600 italic">
                    *{golfer.notes}
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Call to Action */}
          <div className="mt-10 bg-gray-50 rounded-lg p-6 md:p-8 text-center">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Know a Hornet playing college golf?</h3>
            <p className="text-gray-600 mb-4">
              Help us keep this list updated. Contact us with information about Edina alumni playing collegiate golf.
            </p>
            <a
              href="mailto:info@edinaboysgolf.com?subject=Edina%20Golf%20Alumni%20Update"
              className="inline-flex items-center gap-2 bg-edina-green-dark hover:bg-edina-forest text-white font-medium py-2 px-5 rounded-lg transition-colors"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
              </svg>
              Submit Update
            </a>
          </div>
        </div>
      </div>
    </div>
  )
}

export default History
