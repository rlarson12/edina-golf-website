import { responsive } from '../lib/responsiveImage'

// One photo inside a page, shown whole at its own shape: no fixed-height slot, no crop.
// Part of the December 2026 redesign Reed chose ("Direction 2"): the page header is a
// slim green band, and the photos live in the page where any wide or square picture fits.
//
// Two placements, same width (the page's content width) so they look alike everywhere:
//   <PagePhoto inline />  between two sections, inside the page container. `gap` is the
//                         space below it; match the gap the page uses between sections.
//   <PagePhoto />         closing a page, after the page container
//
// Set `firstScreen` when the photo shows on a laptop's first screen (Roster, Support
// Team, History): it is then the biggest thing the visitor is waiting for, so it loads
// right away instead of lazily.
//
// Pass the file's real width and height so the page does not jump while it loads.
// A photo is never taller than MAX_HEIGHT, so it fits on a laptop screen in one look:
// a 2:1 photo fills the content width, a 3:2 photo sits centered at about 960 px wide.
// Tall (portrait) photos do not belong here: they would shrink to a narrow column.

const SIZES = '(min-width: 1280px) 1216px, 100vw'
const MAX_HEIGHT = 640

export default function PagePhoto({ src, alt, width, height, inline = false, gap = 'mb-12', firstScreen = false }) {
  const img = (
    <img
      {...responsive(src, SIZES)}
      alt={alt}
      width={width}
      height={height}
      loading={firstScreen ? undefined : 'lazy'}
      fetchpriority={firstScreen ? 'high' : undefined}
      decoding="async"
      className="block w-full h-auto mx-auto rounded-lg"
      style={{ maxWidth: `${Math.round((MAX_HEIGHT * width) / height)}px` }}
    />
  )
  if (inline) return <figure className={gap}>{img}</figure>
  return <figure className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-10 md:pb-14">{img}</figure>
}
