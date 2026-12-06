// Smaller copies of photos live under /images/sized/<width>/ with the same path
// as the original. ops/make-image-sizes.py creates them and writes the manifest.
// A photo with no entry in the manifest is served at full size, so nothing breaks
// if a new photo is added before the script is run.
import manifest from '../data/imageSizes.json'

// Returns props to spread onto an <img>: { src, srcSet, sizes }.
// `sizes` tells the browser how wide the photo is shown, e.g. '100vw' for a banner.
export function responsive(src, sizes) {
  if (!src || !sizes) return { src }
  let key = src
  try {
    key = decodeURI(src)
  } catch {
    return { src }
  }
  const entry = manifest[key]
  if (!entry) return { src }
  const rest = key.slice('/images'.length)
  const candidates = entry.sizes.map(w => `${encodeURI(`/images/sized/${w}${rest}`)} ${w}w`)
  candidates.push(`${encodeURI(key)} ${entry.w}w`)
  return { src, srcSet: candidates.join(', '), sizes }
}
