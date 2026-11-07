import { useEffect, useMemo, useState } from 'react'
import { Activity, Lock, Moon, RefreshCw, Search, Sun, Info } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Checkbox } from '@/components/ui/checkbox'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { Skeleton } from '@/components/ui/skeleton'
import { TooltipProvider } from '@/components/ui/tooltip'
import { get, type Run, type Series, type State } from '@/lib/api'
import { fmt, memberNames, shortName, tone } from '@/lib/format'
import { seriesColor } from '@/lib/palette'
import { readUrl, writeUrl, type UrlState, type View } from '@/lib/url'
import { MarketView } from '@/views/MarketView'
import { BlocksView } from '@/views/BlocksView'
import { CompareView } from '@/views/CompareView'
import { ResearchView } from '@/views/ResearchView'
import { RunSheet } from '@/views/RunSheet'
import { TopRuns } from '@/views/TopRuns'
import { MEDALS, topRuns } from '@/lib/ranking'

const MAX = 8

export default function App() {
  const [url, setUrl] = useState<UrlState>(readUrl)
  const [state, setState] = useState<State | null>(null)
  const [runs, setRuns] = useState<Run[]>([])
  const [series, setSeries] = useState<Series | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const [detail, setDetail] = useState<string | null>(null)
  const [reload, setReload] = useState(0)
  const [dark, setDark] = useState(() => localStorage.getItem('theme') !== 'light')
  const update = (patch: Partial<UrlState>) => setUrl((u) => ({ ...u, ...patch }))

  useEffect(() => { document.documentElement.classList.toggle('dark', dark); localStorage.setItem('theme', dark ? 'dark' : 'light') }, [dark])
  useEffect(() => writeUrl(url), [url])
  useEffect(() => { get<State>('state').then(setState).catch((e) => setError(e.message)) }, [reload])

  const dataset = state?.datasets.find((d) => d.id === url.dataset) ?? state?.datasets[0]
  const openSegments = dataset?.segments.filter((s) => !s.locked) ?? []
  const split = openSegments.find((s) => s.name === url.split)?.name ?? openSegments[0]?.name

  useEffect(() => {
    if (!dataset) return
    get<{ runs: Run[] }>('runs', { dataset: dataset.id }).then((r) => setRuns(r.runs)).catch((e) => setError(e.message))
  }, [dataset?.id, reload])

  // Keep only runs that belong to the current dataset and split.
  const inSplit = useMemo(() => runs.filter((r) => r.split === split), [runs, split])
  const selected = useMemo(() => url.runs.map((id) => inSplit.find((r) => r.id === id)).filter((r): r is Run => !!r), [url.runs, inSplit])
  // Colour is assigned by selection order and kept while the run stays selected.
  const colors = useMemo(() => Object.fromEntries(selected.map((r, i) => [r.id, seriesColor(i, dark)])), [selected, dark])
  const [distinct, setDistinct] = useState(() => localStorage.getItem('topDistinct') !== 'false')
  useEffect(() => localStorage.setItem('topDistinct', String(distinct)), [distinct])
  const top = useMemo(() => topRuns(inSplit, distinct), [inSplit, distinct])
  const rank = useMemo(() => Object.fromEntries(top.map((r, i) => [r.id, i])), [top])

  useEffect(() => {
    if (!dataset || !split) return
    setLoading(true); setError('')
    get<Series>('series', { dataset: dataset.id, split, runs: selected.map((r) => r.id).join(','), block: url.block })
      .then(setSeries).catch((e) => setError(e.message)).finally(() => setLoading(false))
  }, [dataset?.id, split, selected.map((r) => r.id).join(','), url.block, reload])

  const toggle = (id: string) => {
    const ids = selected.map((r) => r.id)
    update({ runs: ids.includes(id) ? ids.filter((x) => x !== id) : ids.length >= MAX ? ids : [...ids, id] })
  }
  const zoom: [number, number] | null = url.t0 !== undefined && url.t1 !== undefined ? [url.t0, url.t1] : null

  const groups = useMemo(() => {
    const q = query.toLowerCase()
    const visible = inSplit.filter((r) => !q || `${r.candidate} ${r.claim}`.toLowerCase().includes(q))
    const map = new Map<string, Run[]>()
    for (const r of visible.sort((a, b) => (b.metrics?.pnl ?? -Infinity) - (a.metrics?.pnl ?? -Infinity))) {
      const key = r.experiment ?? 'bez hypotézy'
      map.set(key, [...(map.get(key) ?? []), r])
    }
    return [...map.entries()].sort((a, b) => Math.max(...b[1].map((r) => r.metrics?.pnl ?? -Infinity)) - Math.max(...a[1].map((r) => r.metrics?.pnl ?? -Infinity)))
  }, [inSplit, query])

  return (
    <TooltipProvider>
      <div className="flex h-screen flex-col">
        <header className="flex flex-wrap items-center gap-x-6 gap-y-2 border-b px-5 py-3">
          <div className="flex items-center gap-2 font-semibold tracking-tight">
            <Activity className="size-5" /> Qminers <span className="text-muted-foreground font-normal">výzkum</span>
          </div>
          {state && dataset && (
            <Select value={dataset.id} onValueChange={(v) => update({ dataset: v as string, split: undefined, runs: [], t0: undefined, t1: undefined })}>
              <SelectTrigger size="sm" className="min-w-52"><SelectValue>{dataset.label}</SelectValue></SelectTrigger>
              <SelectContent>{state.datasets.map((d) => <SelectItem key={d.id} value={d.id}>{d.label}</SelectItem>)}</SelectContent>
            </Select>
          )}
          {dataset && (
            <ToggleGroup value={split ? [split] : []} onValueChange={(v) => v[0] && update({ split: v[0] as string, runs: [], t0: undefined, t1: undefined })} variant="outline" size="sm">
              {dataset.segments.map((s) => (
                <ToggleGroupItem key={s.name} value={s.name} disabled={s.locked} title={s.locked ? 'Test zamčen — rezervovaná data se nezpřístupňují' : `${s.exposure ?? ''}`}>
                  {s.locked && <Lock className="size-3" />}{s.name}
                </ToggleGroupItem>
              ))}
            </ToggleGroup>
          )}
          <div className="flex items-center gap-2 text-sm">
            <span className="text-muted-foreground">Blok</span>
            <ToggleGroup value={[String(url.block)]} onValueChange={(v) => v[0] && update({ block: Number(v[0]) })} variant="outline" size="sm">
              <ToggleGroupItem value="60">1 min</ToggleGroupItem>
              <ToggleGroupItem value="300">5 min</ToggleGroupItem>
              <ToggleGroupItem value="900">15 min</ToggleGroupItem>
            </ToggleGroup>
          </div>
          <div className="ml-auto flex items-center gap-1">
            <Button variant="ghost" size="icon-sm" title="Načíst znovu" onClick={() => setReload((x) => x + 1)}><RefreshCw /></Button>
            <Button variant="ghost" size="icon-sm" title="Motiv" onClick={() => setDark((d) => !d)}>{dark ? <Sun /> : <Moon />}</Button>
          </div>
        </header>

        <div className="flex min-h-0 flex-1">
          <aside className="flex w-80 shrink-0 flex-col border-r">
            <div className="relative border-b p-3">
              <Search className="text-muted-foreground absolute top-1/2 left-5 size-4 -translate-y-1/2" />
              <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Hledat běh nebo hypotézu…"
                className="bg-background focus-visible:ring-ring/50 h-8 w-full rounded-md border pr-2 pl-8 text-sm outline-none focus-visible:ring-3" />
            </div>
            <div className="text-muted-foreground flex items-center justify-between px-4 py-2 text-xs">
              <span>{inSplit.length} běhů · PnL {split}</span>
              <span>{selected.length}/{MAX} vybráno{selected.length > 0 && <button className="ml-2 underline" onClick={() => update({ runs: [] })}>zrušit</button>}</span>
            </div>
            <div className="min-h-0 flex-1 overflow-y-auto px-2 pb-4">
              {groups.map(([experiment, items]) => (
                <div key={experiment} className="mb-3">
                  <div className="text-muted-foreground flex items-baseline justify-between gap-2 px-2 py-1 text-[11px]" title={items[0].claim}>
                    <span className="truncate font-medium tracking-wide uppercase">{experiment.replace(/^r\d-\d{8}-\d{6}z-/, '')}</span>
                    <span className="shrink-0 truncate">{memberNames(items)}</span>
                  </div>
                  {items.map((r) => {
                    const on = selected.some((s) => s.id === r.id)
                    const disabled = r.status !== 'completed'
                    return (
                      <div key={r.id} className={`group flex items-center gap-2 rounded-md px-2 py-1.5 text-sm ${on ? 'bg-muted' : 'hover:bg-muted/60'}`}>
                        <Checkbox checked={on} disabled={disabled} onCheckedChange={() => toggle(r.id)} aria-label={`Vybrat ${r.candidate}`}
                          style={on ? { background: colors[r.id], borderColor: colors[r.id] } : undefined} />
                        <button className="min-w-0 flex-1 truncate text-left" onClick={() => !disabled && toggle(r.id)} title={r.candidate}>
                          {rank[r.id] !== undefined && <span className="mr-1" title={`Top ${rank[r.id] + 1}`}>{MEDALS[rank[r.id]]}</span>}
                          {shortName(r.candidate).replace(experiment.replace(/^r\d-\d{8}-\d{6}z-/, '') + '-', '')}
                          {r.curve && r.curve !== 'ověřeno' && <span className="text-muted-foreground ml-1 text-[10px]">bez křivky</span>}
                          {disabled && <Badge variant="destructive" className="ml-1 h-4 px-1 text-[10px]">{r.status}</Badge>}
                        </button>
                        <div className="shrink-0 text-right text-xs tabular-nums">
                          <div className={tone(r.metrics?.pnl)} title={`PnL splitu ${r.split}`}>{fmt(r.metrics?.pnl ?? null, { compact: true })}</div>
                          {r.whole_dataset && <div className={tone(r.whole_dataset.pnl)} title={r.whole_dataset.source}>{fmt(r.whole_dataset.pnl, { compact: true })} <span className="text-muted-foreground text-[10px]">celek</span></div>}
                        </div>
                        <button className="text-muted-foreground opacity-0 group-hover:opacity-100" title="Detail" onClick={() => setDetail(r.id)}><Info className="size-3.5" /></button>
                      </div>
                    )
                  })}
                </div>
              ))}
              {!inSplit.length && <p className="text-muted-foreground px-2 py-6 text-sm">Pro tento split zatím nejsou běhy.</p>}
            </div>
            {dataset && (
              <div className="text-muted-foreground border-t p-3 text-[11px] leading-snug">
                Tržní grid: {dataset.market.status === 'ověřeno' ? `${dataset.market.points} s · do ${fmt((dataset.market.end_us ?? 0) / 1e6)} s` : dataset.market.status}
                <br />Pouze čtení · žádné spouštění, zápisy ani submission.
              </div>
            )}
          </aside>

          <main className="min-w-0 flex-1 overflow-y-auto">
            <div className="mx-auto flex max-w-[1600px] flex-col gap-4 p-5">
              {dataset && runs.length > 0 && (
                <TopRuns top={top} distinct={distinct} onDistinct={setDistinct} selected={selected.map((r) => r.id)} colors={colors}
                  onToggle={toggle} onOpen={setDetail} onCompare={(ids) => update({ runs: ids, view: 'compare' })} />
              )}
              <div className="flex flex-wrap items-center justify-between gap-3">
                <Tabs value={url.view} onValueChange={(v) => update({ view: v as View })}>
                  <TabsList>
                    <TabsTrigger value="market">Trh × PnL</TabsTrigger>
                    <TabsTrigger value="blocks">Bloky</TabsTrigger>
                    <TabsTrigger value="compare">Srovnání{selected.length > 1 ? ` (${selected.length})` : ''}</TabsTrigger>
                    <TabsTrigger value="research">Hypotézy</TabsTrigger>
                  </TabsList>
                </Tabs>
                <div className="flex items-center gap-2">
                  {zoom && <Button size="sm" variant="outline" onClick={() => update({ t0: undefined, t1: undefined })}>Celý rozsah</Button>}
                  {loading && <span className="text-muted-foreground text-xs">načítám…</span>}
                </div>
              </div>
              {error && <div className="border-destructive/40 bg-destructive/10 rounded-md border px-3 py-2 text-sm">{error}</div>}
              {state?.errors.length ? <details className="text-muted-foreground text-xs"><summary>Chyby načítání ({state.errors.length})</summary>{state.errors.map((e) => <div key={e}>{e}</div>)}</details> : null}

              {!series || !dataset ? <Skeleton className="h-[720px] w-full" /> : (
                <>
                  {url.view === 'market' && <MarketView dataset={dataset.id} series={series} runs={selected} colors={colors} dark={dark} zoom={zoom}
                    micro={url.micro} onMicro={(micro) => update({ micro })} onZoom={(r) => update({ t0: r?.[0], t1: r?.[1] })} />}
                  {url.view === 'blocks' && <BlocksView series={series} runs={selected} colors={colors} dark={dark}
                    onJump={(r) => update({ view: 'market', t0: r[0], t1: r[1] })} />}
                  {url.view === 'compare' && state && <CompareView dataset={dataset.id} ids={selected.map((r) => r.id)} colors={colors}
                    metrics={state.metrics} definitions={state.definitions} onOpen={setDetail} />}
                  {url.view === 'research' && <ResearchView dataset={dataset.id} runs={inSplit} selected={selected.map((r) => r.id)} onSelect={(runs) => update({ runs })} />}
                </>
              )}
              {dataset && (
                <details className="text-muted-foreground text-xs">
                  <summary className="cursor-pointer">Původ datasetu a metodika</summary>
                  <p className="mt-2">{dataset.provenance}</p>
                  <p className="mt-2">{state?.eof} Bloky jsou zarovnané na celé násobky délky bloku na čase pásky; PnL bloku = poslední vzorek ≤ konec − poslední vzorek ≤ začátek, bez interpolace.</p>
                  <p className="mt-2 break-all">Grid SHA-256 {dataset.market.digest}</p>
                </details>
              )}
            </div>
          </main>
        </div>
        {state && dataset && <RunSheet dataset={dataset.id} id={detail} metrics={state.metrics} definitions={state.definitions} eof={state.eof} onClose={() => setDetail(null)} />}
      </div>
    </TooltipProvider>
  )
}
