// One banner for every inner page: same height, same title style, one photo per page.
// Reed approved building this in December 2026 after the site evaluation found
// four banner heights and two title styles across the pages.
import { responsive } from '../lib/responsiveImage'

export default function PageBanner({ title, subtitle, image, alt, position = 'center 40%' }) {
  return (
    <div className="relative h-40 md:h-60 overflow-hidden bg-edina-forest">
      <img
        {...responsive(image, '100vw')}
        alt={alt}
        fetchpriority="high"
        className="absolute inset-0 w-full h-full object-cover"
        style={{ objectPosition: position }}
      />
      <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/25 to-transparent"></div>
      <div className="absolute inset-0 bg-gradient-to-r from-black/45 via-transparent to-transparent"></div>
      <div className="absolute bottom-0 left-0 right-0 p-4 md:p-8">
        <div className="max-w-7xl mx-auto">
          <h1
            className="text-3xl md:text-5xl font-bold text-white uppercase"
            style={{ fontFamily: "'Barlow Condensed', sans-serif" }}
          >
            {title}
          </h1>
          {subtitle && <p className="text-green-100 text-sm md:text-lg mt-1">{subtitle}</p>}
        </div>
      </div>
    </div>
  )
}
