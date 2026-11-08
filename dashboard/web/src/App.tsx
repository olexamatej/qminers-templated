import { useEffect, useMemo, useState } from 'react'
import { Moon, PanelLeft, RefreshCw, Sun, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Sheet, SheetContent, SheetTitle } from '@/components/ui/sheet'
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { Skeleton } from '@/components/ui/skeleton'
import { TooltipProvider } from '@/components/ui/tooltip'
import { get, type Run, type Series, type State } from '@/lib/api'
import { clock, fmt } from '@/lib/format'
import { seriesColor } from '@/lib/palette'
import { readUrl, resolveSplit, writeUrl, type UrlState, type View } from '@/lib/url'
import { MarketView } from '@/views/MarketView'
import { BookView } from '@/views/BookView'
import { BlocksView } from '@/views/BlocksView'
import { CompareView } from '@/views/CompareView'
import { ResearchView } from '@/views/ResearchView'
import { RunList, type SortKey } from '@/views/RunList'
import { RunSheet } from '@/views/RunSheet'
import { TopRuns } from '@/views/TopRuns'
import { topRuns } from '@/lib/ranking'

const MAX = 8

// Browser storage is a per-viewer convenience; it may be unavailable.
const stored = (key: string) => { try { return localStorage.getItem(key) } catch { return null } }
const store = (key: string, value: string) => { try { localStorage.setItem(key, value) } catch { /* ignore */ } }

function Empty() {
  return (
    <div className="flex min-h-[60dvh] items-center justify-center">
      <h1 className="text-6xl font-semibold tracking-tight sm:text-8xl">Round 4</h1>
    </div>
  )
}

export default function App() {
  const [url, setUrl] = useState<UrlState>(readUrl)
  const [state, setState] = useState<State | null>(null)
  const [runs, setRuns] = useState<Run[]>([])
  const [series, setSeries] = useState<Series | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [query, setQuery] = useState('')
  const [detail, setDetail] = useState<string | null>(null)
  const [listOpen, setListOpen] = useState(false)
  const [reload, setReload] = useState(0)
  const [dark, setDark] = useState(() => stored('theme') !== 'light')
  const [sort, setSort] = useState<SortKey>(() => (stored('runSort') === 'whole' ? 'whole' : 'split'))
  const [distinct, setDistinct] = useState(() => stored('topDistinct') !== 'false')
  const update = (patch: Partial<UrlState>) => setUrl((u) => ({ ...u, ...patch }))

  useEffect(() => { document.documentElement.classList.toggle('dark', dark); store('theme', dark ? 'dark' : 'light') }, [dark])
  useEffect(() => store('runSort', sort), [sort])
  useEffect(() => store('topDistinct', String(distinct)), [distinct])
  useEffect(() => writeUrl(url), [url])
  useEffect(() => { get<State>('state').then(setState).catch((e) => setError(e.message)) }, [reload])

  const dataset = state?.datasets.find((d) => d.id === url.dataset) ?? state?.datasets[0]
  const openSegments = dataset?.segments.filter((s) => !s.locked) ?? []
  const split = resolveSplit(url.split, openSegments)

  useEffect(() => {
    if (!dataset) return
    get<{ runs: Run[] }>('runs', { dataset: dataset.id }).then((r) => {
      setRuns(r.runs)
      const baseline = r.runs.find((run) => run.id === 'baseline-round4' && run.status === 'completed')
      if (baseline) setUrl((current) => current.runs.length ? current : { ...current, runs: [baseline.id] })
    }).catch((e) => setError(e.message))
  }, [dataset?.id, reload])

  // Keep only runs that belong to the current dataset and split.
  const inSplit = useMemo(() => runs.filter((r) => r.split === split), [runs, split])
  const selected = useMemo(() => url.runs.map((id) => inSplit.find((r) => r.id === id)).filter((r): r is Run => !!r), [url.runs, inSplit])
  const selectedIds = useMemo(() => selected.map((r) => r.id), [selected])
  // Colour is assigned by selection order and kept while the run stays selected.
  const colors = useMemo(() => Object.fromEntries(selected.map((r, i) => [r.id, seriesColor(i, dark)])), [selected, dark])
  const top = useMemo(() => topRuns(inSplit, distinct), [inSplit, distinct])
  const rank = useMemo(() => Object.fromEntries(top.map((r, i) => [r.id, i])), [top])

  useEffect(() => {
    if (!dataset || !split) return
    setLoading(true); setError('')
    get<Series>('series', { dataset: dataset.id, split, runs: selectedIds.join(','), block: url.block })
      .then(setSeries).catch((e) => setError(e.message)).finally(() => setLoading(false))
  }, [dataset?.id, split, selectedIds.join(','), url.block, reload])

  const toggle = (id: string) =>
    update({ runs: selectedIds.includes(id) ? selectedIds.filter((x) => x !== id) : selectedIds.length >= MAX ? selectedIds : [...selectedIds, id] })
  const zoom: [number, number] | null = url.t0 !== undefined && url.t1 !== undefined ? [url.t0, url.t1] : null

  const list = split && (
    <RunList runs={inSplit} split={split} selected={selectedIds} max={MAX} colors={colors} rank={rank}
      query={query} onQuery={setQuery} sort={sort} onSort={setSort}
      onToggle={toggle} onClear={() => update({ runs: [] })} onOpen={setDetail} />
  )

  return (
    <TooltipProvider>
      <div className="flex h-dvh flex-col">
        <header className="bg-background flex flex-wrap items-center gap-x-3 gap-y-2 border-b px-3 py-2 sm:px-4">
          {<Button variant="ghost" size="icon-sm" className="lg:hidden" aria-label="Běhy" onClick={() => setListOpen(true)}><PanelLeft /></Button>}
          <div className="mr-2 flex items-center gap-2 font-semibold tracking-tight">
            Qminers<img src={`${import.meta.env.BASE_URL}favicon.svg`} alt="Výzkum" className="size-7" />
          </div>
          {state && dataset && (
            <Select value={dataset.id} onValueChange={(v) => update({ dataset: v as string, split: undefined, runs: [], t0: undefined, t1: undefined })}>
              <SelectTrigger size="sm" className="min-w-44" aria-label="Dataset"><SelectValue>{dataset.label}</SelectValue></SelectTrigger>
              <SelectContent>{state.datasets.map((d) => <SelectItem key={d.id} value={d.id}>{d.label}</SelectItem>)}</SelectContent>
            </Select>
          )}
          {dataset && <span className="text-muted-foreground rounded-md border px-3 py-1.5 text-sm">TRAIN · celý dataset</span>}
          {split && <ToggleGroup aria-label="Délka bloku" value={[String(url.block)]} onValueChange={(v) => v[0] && update({ block: Number(v[0]) })} variant="outline" size="sm">
            <ToggleGroupItem value="60">1 min</ToggleGroupItem>
            <ToggleGroupItem value="300">5 min</ToggleGroupItem>
            <ToggleGroupItem value="900">15 min</ToggleGroupItem>
          </ToggleGroup>}
          <div className="ml-auto flex items-center gap-1">
            {loading && <span className="text-muted-foreground mr-1 text-xs">načítám</span>}
            <Button variant="ghost" size="icon-sm" aria-label="Načíst znovu" title="Načíst znovu" onClick={() => setReload((x) => x + 1)}><RefreshCw /></Button>
            <Button variant="ghost" size="icon-sm" aria-label={dark ? 'Světlý motiv' : 'Tmavý motiv'} title={dark ? 'Světlý motiv' : 'Tmavý motiv'} onClick={() => setDark((d) => !d)}>{dark ? <Sun /> : <Moon />}</Button>
          </div>
        </header>

        <div className="flex min-h-0 flex-1">
          {<aside className="bg-sidebar hidden w-[22rem] shrink-0 flex-col border-r lg:flex">
            {list}
            {dataset && split && (
              <p className="text-muted-foreground border-t px-4 py-2 text-[11px]">
                Tržní grid {dataset.market.status === 'ověřeno' ? `${fmt(dataset.market.points)} s, do ${clock((dataset.market.end_us ?? 0) / 1e6)}` : dataset.market.status}. Jen čtení.
              </p>
            )}
          </aside>}
          <Sheet open={listOpen} onOpenChange={setListOpen}>
            <SheetContent side="left" className="w-full gap-0 p-0 sm:max-w-sm">
              <SheetTitle className="px-4 pt-4">Běhy</SheetTitle>
              {list}
            </SheetContent>
          </Sheet>

          <main className="min-w-0 flex-1 overflow-y-auto">
            <div className="mx-auto flex max-w-[1680px] flex-col gap-3 p-3 sm:p-4">
              {dataset && split && runs.length > 0 && (
                <TopRuns top={top} split={split} distinct={distinct} onDistinct={setDistinct} selected={selectedIds} colors={colors}
                  onToggle={toggle} onOpen={setDetail} onCompare={(ids) => update({ runs: ids, view: 'compare' })} />
              )}
              {split && <div className="flex flex-wrap items-center gap-3">
                <Tabs className="max-w-full overflow-x-auto" value={url.view} onValueChange={(v) => update({ view: v as View })}>
                  <TabsList>
                    <TabsTrigger value="market">Trh × PnL</TabsTrigger>
                    <TabsTrigger value="book">Kniha</TabsTrigger>
                    <TabsTrigger value="autopsy">Rozbor</TabsTrigger>
                    <TabsTrigger value="blocks">Bloky</TabsTrigger>
                    <TabsTrigger value="compare">Srovnání{selected.length > 1 ? ` ${selected.length}` : ''}</TabsTrigger>
                    <TabsTrigger value="research">Hypotézy</TabsTrigger>
                  </TabsList>
                </Tabs>
                {zoom && (
                  <Button size="sm" variant="outline" className="tabular-nums" onClick={() => update({ t0: undefined, t1: undefined })} aria-label="Zrušit zoom">
                    Okno {clock(zoom[0])}–{clock(zoom[1])}<X />
                  </Button>
                )}
              </div>}
              {error && <div className="border-destructive/40 bg-destructive/10 rounded-md border px-3 py-2 text-sm">{error}</div>}
              {state?.errors.length ? <details className="text-muted-foreground text-xs"><summary className="cursor-pointer">Chyby načítání ({state.errors.length})</summary>{state.errors.map((e) => <div key={e}>{e}</div>)}</details> : null}

              {!split ? <Empty /> : !series || !dataset ? <Skeleton className="h-[640px] w-full rounded-lg" /> : (
                <>
                  {url.view === 'market' && <MarketView dataset={dataset.id} series={series} runs={selected} colors={colors} dark={dark} zoom={zoom}
                    micro={url.micro} onMicro={(micro) => update({ micro })} onZoom={(r) => update({ t0: r?.[0], t1: r?.[1] })} onOpen={setDetail} />}
                  {url.view === 'book' && <BookView series={series} dark={dark} at={url.at} onAt={(at) => update({ at })} />}
                  {url.view === 'autopsy' && <section className="flex flex-col gap-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div><h2 className="font-medium">Rozbor jádra · celý R4 TRAIN</h2>
                        <p className="text-muted-foreground text-sm">PnL, 64 jump shluků, filly, pozice a riziko z uložených výsledků.</p></div>
                      <a href="/analysis/r4-baseline/" target="_blank" rel="noreferrer" className="text-sm underline">Otevřít celý report ↗</a>
                    </div>
                    <iframe src="/analysis/r4-baseline/" title="Rozbor jádra strategie Round 4" className="h-[80dvh] min-h-[600px] w-full rounded-lg border bg-white" />
                  </section>}
                  {url.view === 'blocks' && <BlocksView series={series} runs={selected} colors={colors} dark={dark}
                    onJump={(r) => update({ view: 'market', t0: r[0], t1: r[1] })} />}
                  {url.view === 'compare' && state && <CompareView dataset={dataset.id} ids={selectedIds} colors={colors}
                    metrics={state.metrics} definitions={state.definitions} onOpen={setDetail} />}
                  {url.view === 'research' && <ResearchView dataset={dataset.id} runs={inSplit} selected={selectedIds} onSelect={(ids) => update({ runs: ids })} />}
                </>
              )}
              {dataset && split && (
                <details className="text-muted-foreground px-1 text-xs">
                  <summary className="cursor-pointer">Původ datasetu a metodika</summary>
                  <p className="mt-2 max-w-prose">{dataset.provenance}</p>
                  <p className="mt-2 max-w-prose">{state?.eof} Bloky jsou zarovnané na celé násobky délky bloku na čase pásky; PnL bloku = poslední vzorek ≤ konec − poslední vzorek ≤ začátek, bez interpolace.</p>
                  <p className="mt-2 max-w-prose">Všechna veřejná data R4 jsou TRAIN. PnL pochází z jednoho souvislého replaye celého datasetu s původními váhami.</p>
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
