export type View = 'market' | 'book' | 'autopsy' | 'blocks' | 'compare' | 'research'
export type UrlState = { dataset?: string; split?: string; runs: string[]; block: number; view: View; t0?: number; t1?: number; micro: Micro; at?: number }
export type Micro = 'flow' | 'ofi' | 'imbalance' | 'spread' | 'volume'

const VIEWS: View[] = ['market', 'book', 'autopsy', 'blocks', 'compare', 'research']
const MICRO: Micro[] = ['flow', 'ofi', 'imbalance', 'spread', 'volume']

export function resolveSplit(_requested: string | undefined, segments: readonly { name: string }[]) {
  return segments.find((segment) => segment.name === 'train')?.name
}

export function readUrl(): UrlState {
  const q = new URLSearchParams(location.search)
  const num = (k: string) => (q.get(k) && Number.isFinite(Number(q.get(k))) ? Number(q.get(k)) : undefined)
  const block = num('block')
  return {
    dataset: q.get('dataset') ?? undefined, split: q.get('split') ?? undefined,
    runs: (q.get('runs') ?? '').split(',').filter(Boolean).slice(0, 8),
    block: block && [60, 300, 900].includes(block) ? block : 300,
    view: VIEWS.includes(q.get('view') as View) ? (q.get('view') as View) : 'market',
    micro: MICRO.includes(q.get('micro') as Micro) ? (q.get('micro') as Micro) : 'flow',
    t0: num('t0'), t1: num('t1'), at: num('at'),
  }
}

export function writeUrl(s: UrlState) {
  const q = new URLSearchParams()
  if (s.dataset) q.set('dataset', s.dataset)
  if (s.split) q.set('split', s.split)
  if (s.runs.length) q.set('runs', s.runs.join(','))
  q.set('block', String(s.block))
  q.set('view', s.view)
  if (s.micro !== 'flow') q.set('micro', s.micro)
  if (s.t0 !== undefined && s.t1 !== undefined) { q.set('t0', String(s.t0)); q.set('t1', String(s.t1)) }
  if (s.view === 'book' && s.at !== undefined) q.set('at', String(s.at))
  history.replaceState(null, '', `?${q.toString().replace(/%2C/g, ',')}`)
}
