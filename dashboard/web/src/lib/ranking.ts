import type { Run } from './api'

export const TOP_N = 3
export const MEDALS = ['🥇', '🥈', '🥉']

const ranked = (r: Run): r is Run & { metrics: { pnl: number } } =>
  r.status === 'completed' && typeof r.metrics?.pnl === 'number' && Number.isFinite(r.metrics.pnl)

/**
 * Best completed runs by PnL (which already includes the breach penalty).
 * With `distinct`, only the best run of each experiment counts, so three
 * parameter variants of one hypothesis cannot fill the whole podium.
 */
export function topRuns(runs: Run[], distinct: boolean, n = TOP_N): Run[] {
  const sorted = runs.filter(ranked).sort((a, b) => b.metrics.pnl - a.metrics.pnl)
  if (!distinct) return sorted.slice(0, n)
  const seen = new Set<string>()
  const out: Run[] = []
  for (const r of sorted) {
    const key = r.experiment ?? r.id
    if (seen.has(key)) continue
    seen.add(key); out.push(r)
    if (out.length === n) break
  }
  return out
}
