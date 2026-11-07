import { PanelRightOpen } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Switch } from '@/components/ui/switch'
import { Pnl, WholePnl } from '@/components/Pnl'
import { SCOPE } from '@/lib/scope'
import type { Run } from '@/lib/api'
import { fmt, memberNames, shortName } from '@/lib/format'
import { MEDALS, TOP_N } from '@/lib/ranking'
import { cn } from '@/lib/utils'

const stripExperiment = (e: string | null | undefined) => (e ?? 'bez hypotézy').replace(/^r\d-\d{8}-\d{6}z-/, '')

type Props = {
  top: Run[]; split: string; distinct: boolean; onDistinct: (v: boolean) => void
  selected: string[]; colors: Record<string, string>
  onToggle: (id: string) => void; onCompare: (ids: string[]) => void; onOpen: (id: string) => void
}

/** Podium strip: the best runs of the active split. Ranking is split PnL; whole-tape PnL is shown beside it, not mixed in. */
export function TopRuns({ top, split, distinct, onDistinct, selected, colors, onToggle, onCompare, onOpen }: Props) {
  const leader = top[0]?.metrics?.pnl ?? null
  return (
    <section aria-labelledby="top-title" className="bg-card rounded-lg border">
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 px-3 py-2">
        <h2 id="top-title" className="text-sm font-medium">Top {TOP_N} <span className="text-muted-foreground font-normal">podle {SCOPE.split(split)}</span></h2>
        <label className="text-muted-foreground ml-auto flex items-center gap-2 text-xs" title="Každá hypotéza se objeví nejvýše jednou, svým nejlepším během.">
          <Switch size="sm" checked={distinct} onCheckedChange={onDistinct} />jedna za hypotézu
        </label>
        <Button size="xs" variant="outline" disabled={top.length < 2} onClick={() => onCompare(top.map((r) => r.id))}>Porovnat</Button>
      </div>
      {!top.length ? (
        <p className="text-muted-foreground border-t px-3 py-3 text-sm">Zatím žádné dokončené běhy s PnL.</p>
      ) : (
        <ol className="grid border-t md:grid-cols-3 md:divide-x max-md:divide-y">
          {top.map((r, i) => {
            const on = selected.includes(r.id)
            const pnl = r.metrics?.pnl ?? null
            const gap = i > 0 && pnl !== null && leader !== null ? pnl - leader : null
            const who = memberNames([r])
            return (
              <li key={r.id} className={cn('relative flex min-w-0 items-center gap-3 px-3 py-2.5', on && 'bg-muted/60')}>
                {on && <span aria-hidden className="absolute inset-x-3 top-0 h-0.5 rounded-full" style={{ background: colors[r.id] }} />}
                <span className="text-lg leading-none" aria-label={`${i + 1}. místo`}>{MEDALS[i]}</span>
                <button className="min-w-0 flex-1 text-left" onClick={() => onToggle(r.id)} aria-pressed={on} title={r.claim ?? r.candidate}>
                  <div className="truncate text-sm font-medium">{shortName(r.candidate)}</div>
                  <div className="text-muted-foreground truncate text-xs">{stripExperiment(r.experiment)}{who && `, ${who}`}</div>
                </button>
                <div className="shrink-0 text-right">
                  <div className="flex items-baseline justify-end gap-1.5">
                    {gap !== null && <span className="text-muted-foreground text-[11px] tabular-nums">{fmt(gap, { signed: true, compact: true })}</span>}
                    <Pnl value={pnl} compact className="text-base font-semibold" />
                  </div>
                  <div className="text-muted-foreground flex items-baseline justify-end gap-1 text-[11px]">
                    páska <WholePnl run={r} compact className="text-[11px]" />
                  </div>
                </div>
                <Button variant="ghost" size="icon-xs" className="text-muted-foreground" aria-label={`Detail ${r.candidate}`} onClick={() => onOpen(r.id)}><PanelRightOpen /></Button>
              </li>
            )
          })}
        </ol>
      )}
    </section>
  )
}
