import type { Author } from './api'
const number = new Intl.NumberFormat('cs-CZ', { maximumFractionDigits: 2 })
// Four significant digits so close runs (1,293 mil. vs 1,271 mil.) stay distinguishable.
const compact = new Intl.NumberFormat('cs-CZ', { maximumSignificantDigits: 4, notation: 'compact' })

export function fmt(value: number | null | undefined, opts: { signed?: boolean; digits?: number; compact?: boolean } = {}) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—'
  const f = opts.compact && Math.abs(value) >= 10000 ? compact
    : opts.digits !== undefined ? new Intl.NumberFormat('cs-CZ', { maximumFractionDigits: opts.digits, minimumFractionDigits: opts.digits }) : number
  const text = f.format(value)
  return opts.signed && value > 0 ? `+${text}` : text
}

/** Tape clock: seconds since the tape start, as h:mm:ss or m:ss. */
export function clock(seconds: number) {
  const s = Math.round(seconds)
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), r = s % 60
  return h ? `${h}:${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}` : `${m}:${String(r).padStart(2, '0')}`
}

export const tone = (v: number | null | undefined) =>
  v === null || v === undefined || v === 0 ? 'text-muted-foreground' : v > 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-red-600 dark:text-red-400'

/** Distinct member names of an experiment's runs, in first-seen order; estimated attributions get a trailing "?". Credited original authors follow their runner. */
export const memberNames = (runs: { author: Author | null }[]) =>
  [...new Set(runs.flatMap(({ author }) => (author
    ? [author, ...(author.credited ? [author.credited] : [])].map((who) => (who.estimated ? `${who.member}?` : who.member))
    : [])))].join(', ')

export const shortName = (candidate: string) => candidate.replace(/^r\d-\d{8}-\d{6}z-/, '').replace(/^r1-\d{8}-\d{6}z-/, '')
