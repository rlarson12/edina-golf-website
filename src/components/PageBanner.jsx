// The header on every inner page: a slim forest band with one course photo washed
// into it, the page title and one line under it. It is the same on every page by
// construction: a page passes only its title and subtitle, never a photo or a height.
//
// Reed chose this ("Direction 2") on December 6, 2026 after a look at college and
// high school team sites. Before that every page had its own photo banner, cut to a
// short wide slot. That cut is where titles landed on faces and heads were lost.
// Photos now sit inside the page, layered into bands with content (see PhotoBand.jsx).
//
// The wash is a grayscale copy of the photo at low opacity over the forest color,
// with a forest fade under the words. No blend modes, so it looks the same in every
// browser. The photo is decoration: empty alt text, hidden from screen readers.
import { responsive } from '../lib/responsiveImage'

// One wide course scene with people small in the frame. To change it, pick another
// wide scene, add the file to BANNERS in ops/make-image-sizes.py, and run that script.
const HEADER_PHOTO = '/images/2026/may-scenic-vista.webp'

export default function PageBanner({ title, subtitle }) {
  return (
    <div className="page-header relative isolate overflow-hidden bg-edina-forest">
      <img
        {...responsive(HEADER_PHOTO, '(min-width: 768px) 70vw, 100vw')}
        alt=""
        aria-hidden="true"
        fetchpriority="high"
        className="page-header-photo absolute inset-0 -z-10 w-full h-full object-cover"
      />
      <div className="page-header-tone absolute inset-0 -z-10"></div>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-28 md:h-36 lg:h-44 flex flex-col justify-end pb-4 md:pb-6">
        <div className="w-10 md:w-16 h-[3px] md:h-1 bg-edina-gold mb-2 md:mb-3"></div>
        <h1
          className="font-bold text-white uppercase text-3xl md:text-5xl leading-none"
          style={{ fontFamily: "'Barlow Condensed', sans-serif" }}
        >
          {title}
        </h1>
        {subtitle && <p className="text-green-100 text-sm md:text-lg mt-1 md:mt-2">{subtitle}</p>}
      </div>
    </div>
  )
}
