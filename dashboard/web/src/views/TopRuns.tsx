import { Info, Trophy } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Switch } from '@/components/ui/switch'
import type { Run } from '@/lib/api'
import { fmt, memberNames, shortName, tone } from '@/lib/format'
import { MEDALS, TOP_N } from '@/lib/ranking'

const ACCENT = [
  'ring-amber-400/70 bg-amber-400/5',
  'ring-slate-400/70 bg-slate-400/5',
  'ring-orange-700/50 bg-orange-700/5',
]

const stripExperiment = (e: string | null | undefined) => (e ?? 'bez hypotézy').replace(/^r\d-\d{8}-\d{6}z-/, '')

type Props = {
  top: Run[]
  distinct: boolean
  onDistinct: (v: boolean) => void
  selected: string[]
  colors: Record<string, string>
  onToggle: (id: string) => void
  onCompare: (ids: string[]) => void
  onOpen: (id: string) => void
}

export function TopRuns({ top, distinct, onDistinct, selected, colors, onToggle, onCompare, onOpen }: Props) {
  const leader = top[0]?.metrics?.pnl ?? null
  return (
    <section className="flex flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="flex items-center gap-2 text-sm font-semibold"><Trophy className="size-4 text-amber-500" />Top {TOP_N} podle PnL{top[0] && ` · ${top[0].split}`}</h2>
        <div className="flex items-center gap-3">
          <label className="text-muted-foreground flex items-center gap-2 text-xs" title="Každá hypotéza se na stupních objeví nejvýše jednou (svým nejlepším během).">
            <Switch size="sm" checked={distinct} onCheckedChange={onDistinct} />jedna za hypotézu
          </label>
          <Button size="xs" variant="outline" disabled={top.length < 2} onClick={() => onCompare(top.map((r) => r.id))}>Porovnat top {top.length || TOP_N}</Button>
        </div>
      </div>
      {!top.length ? (
        <p className="text-muted-foreground rounded-xl px-3 py-4 text-sm ring-1 ring-foreground/10">Zatím žádné dokončené běhy s PnL.</p>
      ) : (
        <div className="grid gap-3 md:grid-cols-3">
          {top.map((r, i) => {
            const on = selected.includes(r.id)
            const pnl = r.metrics?.pnl ?? null
            const gap = i > 0 && pnl !== null && leader !== null ? pnl - leader : null
            const who = memberNames([r])
            return (
              <div key={r.id} role="button" tabIndex={0} onClick={() => onToggle(r.id)} onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), onToggle(r.id))}
                title={`${r.candidate}\n${r.claim ?? ''}\nKlik = vybrat / zrušit výběr`}
                className={`group relative flex cursor-pointer flex-col gap-1.5 rounded-xl p-3 text-sm ring-1 transition-shadow hover:shadow-md ${ACCENT[i]} ${on ? 'ring-2' : ''}`}
                style={on ? { boxShadow: `inset 3px 0 0 ${colors[r.id]}` } : undefined}>
                <div className="flex items-start justify-between gap-2">
                  <div className="flex min-w-0 items-center gap-2">
                    <span className="text-xl leading-none" aria-label={`${i + 1}. místo`}>{MEDALS[i]}</span>
                    <div className="min-w-0">
                      <div className="truncate font-medium">{shortName(r.candidate)}</div>
                      <div className="text-muted-foreground truncate text-[11px] uppercase tracking-wide">{stripExperiment(r.experiment)}{who && ` · ${who}`}</div>
                    </div>
                  </div>
                  <button className="text-muted-foreground hover:text-foreground shrink-0" title="Detail" onClick={(e) => { e.stopPropagation(); onOpen(r.id) }}><Info className="size-4" /></button>
                </div>
                <div className="flex items-baseline gap-2">
                  <span className={`text-2xl font-semibold tabular-nums ${tone(pnl)}`}>{fmt(pnl, { compact: true })}</span>
                  {gap !== null && <span className="text-muted-foreground text-xs tabular-nums">{fmt(gap, { signed: true, compact: true })} za #1</span>}
                </div>
                <dl className="text-muted-foreground grid grid-cols-3 gap-1 text-[11px] tabular-nums">
                  <Stat label="penalizace" value={r.metrics?.breach_penalty} />
                  <Stat label="drawdown" value={r.metrics?.drawdown_sampled} />
                  <Stat label="fills" value={r.metrics?.fills} />
                </dl>
              </div>
            )
          })}
        </div>
      )}
    </section>
  )
}

function Stat({ label, value }: { label: string; value: number | null | undefined }) {
  return (
    <div className="min-w-0">
      <dt className="truncate">{label}</dt>
      <dd className="text-foreground truncate">{fmt(value ?? null, { compact: true })}</dd>
    </div>
  )
}
