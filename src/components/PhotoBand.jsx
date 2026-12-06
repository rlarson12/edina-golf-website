import { responsive } from '../lib/responsiveImage'

// A forest green band with a photo layered into it and the page's own content on top.
// Reed, December 2026: photos should be layered into the pages, not sit above the
// content as big blocks to scroll past. So a band never holds a photo by itself: it
// carries something the page already says (a heading, a note, numbers, a button), and
// the photo fades in behind it.
//
//   Tablets and up: the content sits on solid green at the left. The photo fills the
//   right side in full color and fades into the green toward the words.
//   Phones: the photo is a strip across the top that fades down into the green, and
//   the words start below it.
//
// `split` is where the photo starts on wide screens (a percentage from the left).
// `position` is the photo's object-position on wide screens; `phonePosition` on phones.
// Set `firstScreen` when the band shows on the first screen of the page, so its photo
// loads right away instead of lazily.
// The band crops the photo, so every new photo needs the four-width review in
// playbook section 12, Part 5.

export default function PhotoBand({ src, alt = '', split = '46%', position = 'center', phonePosition, firstScreen = false, className = '', children }) {
  return (
    <section
      className={`photo-band relative isolate overflow-hidden rounded-xl bg-edina-forest text-white ${className}`}
      style={{ '--split': split, '--pos': position, '--pos-sm': phonePosition || position }}
    >
      <img
        {...responsive(src, '(min-width: 1280px) 700px, (min-width: 768px) 56vw, 100vw')}
        alt={alt}
        loading={firstScreen ? undefined : 'lazy'}
        fetchpriority={firstScreen ? 'high' : undefined}
        decoding="async"
        className="photo-band-photo absolute inset-0 -z-10 w-full h-full object-cover"
      />
      <div className="photo-band-tone absolute inset-0 -z-10"></div>
      <div className="photo-band-content relative p-5 md:p-8">{children}</div>
    </section>
  )
}
