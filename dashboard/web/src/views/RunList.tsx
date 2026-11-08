import { useMemo } from 'react'
import { ArrowDown, CircleSlash, PanelRightOpen, Search, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Checkbox } from '@/components/ui/checkbox'
import { Pnl, WholePnl } from '@/components/Pnl'
import { SCOPE } from '@/lib/scope'
import type { Run } from '@/lib/api'
import { memberNames, shortName } from '@/lib/format'
import { MEDALS } from '@/lib/ranking'
import { cn } from '@/lib/utils'

export type SortKey = 'split' | 'whole'

type Props = {
  runs: Run[]; split: string; selected: string[]; max: number; colors: Record<string, string>; rank: Record<string, number>
  query: string; onQuery: (q: string) => void; sort: SortKey; onSort: (k: SortKey) => void
  walkForwardCount: number; onShowWalkForward: () => void
  onToggle: (id: string) => void; onClear: () => void; onOpen: (id: string) => void
}

const stripExperiment = (e: string) => e.replace(/^r\d-\d{8}-\d{6}z-/, '')
const value = (r: Run, key: SortKey) => (key === 'whole' ? r.whole_dataset?.pnl : r.metrics?.pnl) ?? -Infinity
// Two fixed numeric columns keep both scopes aligned down the whole list.
const ROW = 'grid grid-cols-[1rem_minmax(0,1fr)_4.25rem_4.25rem_1.5rem] items-center gap-x-2'

/** Searchable run list grouped by experiment; whole-tape and split PnL in two labelled, sortable columns. */
export function RunList({ runs, split, selected, max, colors, rank, query, onQuery, sort, onSort, walkForwardCount, onShowWalkForward, onToggle, onClear, onOpen }: Props) {
  const groups = useMemo(() => {
    const q = query.trim().toLowerCase()
    const visible = runs.filter((r) => !q || `${r.candidate} ${r.experiment} ${r.claim}`.toLowerCase().includes(q))
    const map = new Map<string, Run[]>()
    for (const r of [...visible].sort((a, b) => value(b, sort) - value(a, sort))) {
      const key = r.experiment ?? 'bez hypotézy'
      map.set(key, [...(map.get(key) ?? []), r])
    }
    return [...map.entries()].sort((a, b) => value(b[1][0], sort) - value(a[1][0], sort))
  }, [runs, query, sort])
  const shown = groups.reduce((n, [, items]) => n + items.length, 0)

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="flex flex-col gap-2 p-3 pb-2">
        <label className="relative block">
          <span className="sr-only">Hledat běh</span>
          <Search className="text-muted-foreground pointer-events-none absolute top-1/2 left-2.5 size-4 -translate-y-1/2" />
          <input value={query} onChange={(e) => onQuery(e.target.value)} placeholder="Hledat běh nebo hypotézu"
            className="bg-background focus-visible:ring-ring/50 h-8 w-full rounded-md border pr-8 pl-8 text-sm outline-none focus-visible:ring-3" />
          {query && (
            <button className="text-muted-foreground hover:text-foreground absolute top-1/2 right-2 -translate-y-1/2" aria-label="Vymazat hledání" onClick={() => onQuery('')}>
              <X className="size-3.5" />
            </button>
          )}
        </label>
        <div className="text-muted-foreground flex h-6 items-center justify-between text-xs tabular-nums">
          <span>{query ? `${shown} z ${runs.length}` : runs.length} běhů</span>
          {selected.length > 0 ? (
            <Button size="xs" variant="ghost" className="-mr-2" onClick={onClear}>Zrušit výběr {selected.length}/{max}</Button>
          ) : <span>vyber až {max}</span>}
        </div>
      </div>

      <div className={cn(ROW, 'text-muted-foreground border-y px-5 py-1.5 text-[11px]')}>
        <span />
        <span>Běh</span>
        <SortHeader active={sort === 'whole'} onClick={() => onSort('whole')} title="PnL uloženého auditu celé pásky">{SCOPE.whole}</SortHeader>
        <SortHeader active={sort === 'split'} onClick={() => onSort('split')} title={`PnL účtu splitu ${split}`}>{split}</SortHeader>
        <span />
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto px-3 pt-1 pb-4">
        {groups.map(([experiment, items]) => {
          const name = stripExperiment(experiment)
          const who = memberNames(items)
          return (
            <section key={experiment} className="mt-2">
              <h3 className="flex items-baseline gap-2 px-2 py-1 text-xs" title={items[0].claim}>
                <span className="text-foreground/80 truncate font-medium">{name}</span>
                <span className="text-muted-foreground/70 tabular-nums">{items.length}</span>
                {who && <span className="text-muted-foreground ml-auto shrink-0 truncate">{who}</span>}
              </h3>
              <ul>
                {items.map((r) => {
                  const on = selected.includes(r.id)
                  const disabled = r.status !== 'completed'
                  const full = selected.length >= max && !on
                  const label = shortName(r.candidate).replace(`${name}-`, '')
                  return (
                    <li key={r.id} className={cn(ROW, 'relative h-9 rounded-md px-2 text-sm', on ? 'bg-muted' : 'hover:bg-muted/50')}>
                      {on && <span aria-hidden className="absolute inset-y-1.5 left-0 w-0.5 rounded-full" style={{ background: colors[r.id] }} />}
                      <Checkbox checked={on} disabled={disabled || full} onCheckedChange={() => onToggle(r.id)} aria-label={`Vybrat ${r.candidate}`}
                        style={on ? { background: colors[r.id], borderColor: colors[r.id] } : undefined} />
                      <button className="flex min-w-0 items-center gap-1.5 text-left disabled:cursor-not-allowed" disabled={disabled || full}
                        onClick={() => onToggle(r.id)} title={r.candidate}>
                        {rank[r.id] !== undefined && <span className="text-xs" aria-label={`${rank[r.id] + 1}. místo`}>{MEDALS[rank[r.id]]}</span>}
                        <span className={cn('truncate', disabled && 'text-muted-foreground')}>{label}</span>
                        {disabled && <span className="text-destructive shrink-0 text-[11px]">{r.status}</span>}
                        {!disabled && r.curve && r.curve !== 'ověřeno' && (
                          <CircleSlash className="text-muted-foreground/60 size-3 shrink-0" aria-label="bez křivky"><title>Bez křivky PnL: {r.curve}</title></CircleSlash>
                        )}
                      </button>
                      <span className="text-right text-xs"><WholePnl run={r} compact /></span>
                      <Pnl value={r.metrics?.pnl} compact className="text-right text-xs font-medium" />
                      <Button variant="ghost" size="icon-xs" className="text-muted-foreground hover:text-foreground" aria-label={`Detail ${r.candidate}`} onClick={() => onOpen(r.id)}>
                        <PanelRightOpen />
                      </Button>
                    </li>
                  )
                })}
              </ul>
            </section>
          )
        })}
        {!runs.length && (
          <div className="flex flex-col items-start gap-2 px-2 py-6">
            <p className="text-muted-foreground text-sm">Pro split {split} zatím nejsou běhy.</p>
            {walkForwardCount > 0 && (
              <Button size="sm" variant="outline" onClick={onShowWalkForward}>
                Zobrazit walk-forward ({walkForwardCount})
              </Button>
            )}
          </div>
        )}
        {runs.length > 0 && !shown && <p className="text-muted-foreground px-2 py-6 text-sm">Nic neodpovídá „{query}“.</p>}
      </div>
    </div>
  )
}

function SortHeader({ active, onClick, title, children }: { active: boolean; onClick: () => void; title: string; children: string }) {
  return (
    <button onClick={onClick} title={`Řadit: ${title}`} aria-pressed={active}
      className={cn('flex items-center justify-end gap-0.5 truncate text-right hover:text-foreground', active && 'text-foreground font-medium')}>
      {active && <ArrowDown className="size-3 shrink-0" />}<span className="truncate">{children}</span>
    </button>
  )
}
