// One banner for every inner page: same title style, one photo per page.
// One height on every page: 192px on phones, 288px on tablets and 320px on laptops.
// It was 160 and 240 until December 2026; Reed found the photos tight at that height.
// Schedule, Stats and Past Seasons had a shorter "compact" banner until Reed chose
// "Match all banners" on December 6, 2026. Do not bring a second height back.
// Reed approved building this in December 2026 after the site evaluation found
// four banner heights and two title styles across the pages.
//
// A page with no photo passes no `image` and gets the plain forest band.
//
// On wide screens the title sits on a solid forest panel at the left and the photo
// starts to its right (see .page-banner-photo in index.css). Full-width, the title
// landed on a player's face on four pages. Phones and tablets keep the photo
// full-width: there the title falls below the faces.
import { responsive } from '../lib/responsiveImage'

export default function PageBanner({ title, subtitle, image, alt, position = 'center 40%' }) {
  return (
    <div className="relative overflow-hidden bg-edina-forest h-48 md:h-72 xl:h-80">
      {image && (
      <div className="page-banner-photo absolute inset-0">
        <img
          {...responsive(image, '(min-width: 1024px) 74vw, 100vw')}
          alt={alt}
          fetchpriority="high"
          className="absolute inset-0 w-full h-full object-cover"
          style={{ objectPosition: position }}
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/25 to-transparent"></div>
        <div className="page-banner-fade absolute inset-0 bg-gradient-to-r from-black/45 via-transparent to-transparent"></div>
      </div>
      )}
      <div className="absolute bottom-0 left-0 right-0 p-4 md:p-8">
        <div className="max-w-7xl mx-auto">
          <h1
            className="font-bold text-white uppercase text-3xl md:text-5xl"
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
