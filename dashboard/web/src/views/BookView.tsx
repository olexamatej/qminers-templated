import { useEffect, useMemo, useRef, useState } from 'react'
import { ChevronLeft, ChevronRight, Pause, Play } from 'lucide-react'
import { EChart, type EChartsOption } from '@/components/EChart'
import { Button } from '@/components/ui/button'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { get } from '@/lib/api'
import { bookStats, ladder, type Row, type Snapshot } from '@/lib/book'
import { clock, fmt, tone } from '@/lib/format'
import { chrome } from '@/lib/palette'
import { cn } from '@/lib/utils'

const CHUNK = 60
const SPEEDS = [1, 5, 20] as const

type Props = { series: { interval: [number, number] }; dark: boolean; at?: number; onAt: (t: number) => void }

/** Snapshots by whole second, fetched in chunks; one second of look-behind feeds the change column. */
function useSnapshots() {
  const cache = useRef(new Map<number, Snapshot>())
  const pending = useRef(new Set<number>())
  const [version, setVersion] = useState(0)
  const [error, setError] = useState('')

  const ensure = (t: number) => {
    const from = Math.max(1, t - 1)
    const chunk = Math.floor(from / CHUNK) * CHUNK
    if (cache.current.has(t) || pending.current.has(chunk)) return
    pending.current.add(chunk)
    get<{ snapshots: Snapshot[] }>('book', { t: Math.max(1, chunk) * 1e6, count: CHUNK + 1 })
      .then((r) => { for (const s of r.snapshots) cache.current.set(s.t, s); setVersion((v) => v + 1) })
      .catch((e) => setError(e.message))
      .finally(() => pending.current.delete(chunk))
  }
  return { at: (t: number) => cache.current.get(t), ensure, version, error }
}

export function BookView({ series, dark, at, onAt }: Props) {
  const c = chrome(dark)
  const last = Math.floor(series.interval[1] / 1e6)
  const clamp = (t: number) => Math.min(last, Math.max(1, Math.round(t)))
  const [t, setT] = useState(() => clamp(at ?? 1))
  const [playing, setPlaying] = useState(false)
  const [speed, setSpeed] = useState<(typeof SPEEDS)[number]>(5)
  const books = useSnapshots()

  // Prefetch the current chunk and the next one so playback never waits on the network.
  useEffect(() => { books.ensure(t); books.ensure(t + CHUNK) }, [t, books.version])
  useEffect(() => { const timer = setTimeout(() => onAt(t), 250); return () => clearTimeout(timer) }, [t])

  // Advance one second per tick; hold on a second that has not arrived yet instead of skipping it.
  useEffect(() => {
    if (!playing) return
    if (t >= last) { setPlaying(false); return }
    if (!books.at(t + 1)) return
    const timer = setTimeout(() => setT(t + 1), 1000 / speed)
    return () => clearTimeout(timer)
  }, [playing, speed, t, last, books.version])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLElement && /^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) return
      if (e.key === 'ArrowLeft') setT((x) => clamp(x - (e.shiftKey ? 10 : 1)))
      else if (e.key === 'ArrowRight') setT((x) => clamp(x + (e.shiftKey ? 10 : 1)))
      else if (e.key === ' ') { e.preventDefault(); setPlaying((p) => !p) }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [last])

  const snapshot = books.at(t)
  const previous = books.at(t - 1)
  const stats = snapshot && bookStats(snapshot)
  const bids = useMemo(() => snapshot && ladder(snapshot.bids, previous?.bids), [snapshot, previous])
  const asks = useMemo(() => snapshot && ladder(snapshot.asks, previous?.asks), [snapshot, previous])
  const scale = Math.max(1, ...[...(bids ?? []), ...(asks ?? [])].map((r) => r.quantity))

  const option = useMemo<EChartsOption | null>(() => {
    if (!bids || !asks) return null
    const area = (rows: Row[], color: string, step: 'start' | 'end', name: string) => ({
      name, type: 'line', step, showSymbol: false, lineStyle: { width: 1.5, color }, itemStyle: { color },
      areaStyle: { color, opacity: dark ? 0.22 : 0.16 },
      // Bids run far → near so the area closes at the best bid; asks run near → far.
      data: (step === 'start' ? [...rows].reverse() : rows).map((r) => [r.price, r.cumulative]),
    })
    return {
      animation: false, backgroundColor: 'transparent', textStyle: { fontFamily: 'Geist Variable, sans-serif' },
      grid: { top: 24, left: 56, right: 20, bottom: 28 },
      xAxis: { type: 'value', scale: true, axisLine: { lineStyle: { color: c.axis } }, splitLine: { show: false },
        axisLabel: { color: c.muted, fontSize: 11 } },
      yAxis: { type: 'value', name: 'Σ lot', nameTextStyle: { color: c.muted, align: 'left', fontSize: 11 },
        axisLabel: { color: c.muted, fontSize: 11, formatter: (v: number) => fmt(v, { compact: true }) }, splitLine: { lineStyle: { color: c.grid } } },
      series: [area(bids, c.up, 'start', 'Bid'), area(asks, c.down, 'end', 'Ask')],
      tooltip: { trigger: 'axis', confine: true, backgroundColor: dark ? '#232730' : '#ffffff', borderColor: c.axis,
        textStyle: { color: dark ? '#e6e9ee' : '#232833', fontSize: 12 } },
    }
  }, [bids, asks, dark])

  return (
    <section className="bg-card rounded-lg border">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-3 px-4 py-3">
        <h2 className="text-sm font-medium">Kniha <span className="text-muted-foreground font-normal tabular-nums">{clock(t)}</span></h2>
        <dl className="flex flex-wrap gap-x-5 gap-y-1 text-xs">
          <Stat label="Mid" value={fmt(stats?.mid)} />
          <Stat label="Spread" value={fmt(stats?.spread)} title="tick" />
          <Stat label="Imbalance" value={fmt(stats?.imbalance, { digits: 3, signed: true })} className={tone(stats?.imbalance)} title="(bid_q − ask_q)/(bid_q + ask_q) na nejlepší ceně" />
          <Stat label="Hloubka" value={fmt(stats?.depthImbalance, { digits: 3, signed: true })} className={tone(stats?.depthImbalance)}
            title={`Bid ${fmt(stats?.bidTotal)} / ask ${fmt(stats?.askTotal)} lot v celém viditelném booku`} />
        </dl>
      </div>

      <div className="flex flex-wrap items-center gap-3 border-t px-4 py-2.5">
        <Button variant="outline" size="icon-sm" aria-label={playing ? 'Pauza' : 'Přehrát'} title="Mezerník" onClick={() => setPlaying((p) => !p)}>{playing ? <Pause /> : <Play />}</Button>
        <Button variant="ghost" size="icon-sm" aria-label="O sekundu zpět" title="←" onClick={() => setT(clamp(t - 1))}><ChevronLeft /></Button>
        <Button variant="ghost" size="icon-sm" aria-label="O sekundu vpřed" title="→" onClick={() => setT(clamp(t + 1))}><ChevronRight /></Button>
        <input type="range" min={1} max={last} step={1} value={t} aria-label="Čas" onChange={(e) => setT(clamp(Number(e.target.value)))}
          className="accent-foreground h-1 min-w-48 flex-1 cursor-pointer" />
        <span className="text-muted-foreground text-xs tabular-nums">{clock(t)} / {clock(last)}</span>
        <ToggleGroup value={[String(speed)]} onValueChange={(v) => v[0] && setSpeed(Number(v[0]) as typeof speed)} variant="outline" size="sm" aria-label="Rychlost">
          {SPEEDS.map((s) => <ToggleGroupItem key={s} value={String(s)}>{s}×</ToggleGroupItem>)}
        </ToggleGroup>
      </div>

      {books.error ? <p className="border-t px-4 py-3 text-sm">{books.error}</p> : !snapshot || !bids || !asks || !option ? (
        <p className="text-muted-foreground border-t px-4 py-3 text-sm">Načítám knihu…</p>
      ) : (
        <div className="grid gap-px border-t lg:grid-cols-[minmax(0,1fr)_minmax(0,22rem)]">
          <div className="px-1 pt-2"><EChart option={option} height={420} /></div>
          <Ladder bids={bids} asks={asks} scale={scale} up={c.up} down={c.down} spread={stats?.spread ?? null} />
        </div>
      )}
      <div className="text-muted-foreground border-t px-4 py-2 text-xs">
        Veřejný book po sekundě (stav po posledním eventu ≤ t), agregovaný po cenových úrovních · ← → po sekundě, Shift ×10, mezerník přehraje
      </div>
    </section>
  )
}

type LadderProps = { bids: Row[]; asks: Row[]; scale: number; up: string; down: string; spread: number | null }

/** Asks above, bids below, best prices meeting at the spread; the bar behind each row is its size. */
function Ladder({ bids, asks, scale, up, down, spread }: LadderProps) {
  const head = 'text-muted-foreground h-8 px-3 text-right text-[11px] font-normal'
  const row = (r: Row, color: string, side: string) => (
    <tr key={`${side}${r.price}`} className="relative h-6" style={{ backgroundImage: `linear-gradient(to left, ${color}33 ${(r.quantity / scale) * 100}%, transparent 0)` }}>
      <td className="px-3 text-right font-medium">{r.price}</td>
      <td className="px-3 text-right">{fmt(r.quantity)}</td>
      <td className="text-muted-foreground px-3 text-right">{fmt(r.cumulative)}</td>
      <td className={cn('px-3 text-right', tone(r.change))}>{r.change ? fmt(r.change, { signed: true }) : ''}</td>
    </tr>
  )
  return (
    <div className="max-h-[540px] overflow-y-auto">
      <table className="w-full text-xs tabular-nums">
        <thead className="bg-card sticky top-0 border-b"><tr>
          <th className={head}>Cena</th><th className={head}>Objem</th><th className={head}>Σ</th><th className={head} title="Změna objemu za poslední sekundu">Δ 1 s</th>
        </tr></thead>
        <tbody>
          {[...asks].reverse().map((r) => row(r, down, 'a'))}
          <tr className="border-y"><td colSpan={4} className="text-muted-foreground h-6 px-3 text-center">spread {fmt(spread)}</td></tr>
          {bids.map((r) => row(r, up, 'b'))}
        </tbody>
      </table>
    </div>
  )
}

function Stat({ label, value, title, className }: { label: string; value: string; title?: string; className?: string }) {
  return (
    <div className="flex items-baseline gap-1.5" title={title}>
      <dt className="text-muted-foreground">{label}</dt>
      <dd className={cn('font-medium tabular-nums', className)}>{value}</dd>
    </div>
  )
}
