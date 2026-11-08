import { useEffect, useMemo, useState } from 'react'
import { AlertTriangle, PanelRightOpen } from 'lucide-react'
import { EChart, type EChartsOption } from '@/components/EChart'
import { Pnl } from '@/components/Pnl'
import { SCOPE } from '@/lib/scope'
import { Button } from '@/components/ui/button'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { get, type Fill, type Run, type Series } from '@/lib/api'
import { chrome } from '@/lib/palette'
import { clock, fmt, shortName, tone } from '@/lib/format'
import type { Micro } from '@/lib/url'
import { cn } from '@/lib/utils'

const MICRO: { key: Micro; label: string; unit: string; hint: string }[] = [
  { key: 'flow', label: 'Flow', unit: 'lot', hint: 'Σ podepsaný objem obchodů v bloku; + = agresivní nákupy' },
  { key: 'ofi', label: 'OFI', unit: 'lot', hint: 'Σ order-flow imbalance na nejlepších cenách (Cont et al.), event po eventu' },
  { key: 'imbalance', label: 'Imbalance', unit: '', hint: 'Ø (bid_q − ask_q)/(bid_q + ask_q) na nejlepší ceně' },
  { key: 'spread', label: 'Spread', unit: 'tick', hint: 'Ø spread ze sekundových vzorků' },
  { key: 'volume', label: 'Objem', unit: 'lot', hint: 'Σ zobchodovaný objem trhu v bloku' },
]

type Props = {
  dataset: string; series: Series; runs: Run[]; colors: Record<string, string>; dark: boolean
  zoom: [number, number] | null; micro: Micro
  onZoom: (range: [number, number] | null) => void; onMicro: (m: Micro) => void; onOpen: (id: string) => void
}

export function MarketView({ dataset, series, runs, colors, dark, zoom, micro, onZoom, onMicro, onOpen }: Props) {
  const c = chrome(dark)
  const focus = runs.find((r) => series.runs[r.id]?.status === 'ověřeno')
  const [fills, setFills] = useState<{ status: string; fills: Fill[] } | null>(null)
  const range = zoom ?? [series.interval[0] / 1e6, series.interval[1] / 1e6]

  // Individual fills only once the window is small enough to read them.
  useEffect(() => {
    setFills(null)
    if (!focus || !zoom || zoom[1] - zoom[0] > 1800) return
    const timer = setTimeout(() => {
      get<{ status: string; fills: Fill[] }>('fills', { dataset, run: focus.id, t0: Math.floor(zoom[0] * 1e6), t1: Math.ceil(zoom[1] * 1e6) })
        .then(setFills).catch((e) => setFills({ status: String(e.message), fills: [] }))
    }, 200)
    return () => clearTimeout(timer)
  }, [dataset, focus?.id, zoom?.[0], zoom?.[1]])

  const meta = MICRO.find((m) => m.key === micro)!
  const option = useMemo<EChartsOption>(() => {
    const m = series.market
    const [lo, hi] = [series.interval[0] / 1e6, series.interval[1] / 1e6]
    const axes = [0, 1, 2, 3]
    const grids = [
      { top: 28, height: '30%' }, { top: '38%', height: '22%' }, { top: '63%', height: '12%' }, { top: '78%', height: '11%' },
    ].map((g) => ({ ...g, left: 64, right: 20 }))
    const xAxis = axes.map((i) => ({
      type: 'value', gridIndex: i, min: lo, max: hi, axisLine: { lineStyle: { color: c.axis } }, splitLine: { show: false },
      axisTick: { show: i === 3 }, axisLabel: { show: i === 3, color: c.muted, formatter: (v: number) => clock(v), hideOverlap: true },
    }))
    const titles = ['Mid · tick', 'PnL · tick·lot', 'Pozice · lot', `${meta.label}${meta.unit ? ` · ${meta.unit}` : ''} / blok`]
    const yAxis = axes.map((i) => ({
      type: 'value', gridIndex: i, scale: i === 0, name: titles[i], nameLocation: 'end', nameGap: 8,
      nameTextStyle: { color: c.muted, align: 'left', fontSize: 11 }, splitNumber: i >= 2 ? 2 : 4,
      axisLabel: { color: c.muted, fontSize: 11, formatter: (v: number) => fmt(v, { compact: i !== 0 }) },
      splitLine: { lineStyle: { color: c.grid } },
    }))
    const stress = series.blocks.filter((b) => b.stress).map((b) => [
      { xAxis: b.start_us / 1e6, itemStyle: { color: b.stress === 'down' ? c.down : c.up, opacity: dark ? 0.16 : 0.1 } },
      { xAxis: b.end_us / 1e6 },
    ])
    const out: object[] = [{
      id: 'mid', name: 'Mid', type: 'line', xAxisIndex: 0, yAxisIndex: 0, showSymbol: false, sampling: 'lttb',
      data: m.t.map((t, i) => [t, m.mid[i]]), lineStyle: { width: 1.25, color: c.price }, itemStyle: { color: c.price },
      connectNulls: false, markArea: { silent: true, data: stress },
    }]
    for (const run of runs) {
      const curve = series.runs[run.id]
      if (curve?.status !== 'ověřeno') continue
      const color = colors[run.id]
      out.push({ id: `pnl-${run.id}`, name: shortName(run.candidate), type: 'line', xAxisIndex: 1, yAxisIndex: 1, showSymbol: false,
        sampling: 'lttb', step: 'end', data: curve.t!.map((t, i) => [t, curve.pnl![i]]), lineStyle: { width: 1.5, color }, itemStyle: { color } })
      const inventory = curve.inventory
      if (inventory) out.push({ id: `inv-${run.id}`, name: shortName(run.candidate), type: 'line', xAxisIndex: 2, yAxisIndex: 2, showSymbol: false,
        sampling: 'lttb', step: 'end', data: curve.t!.map((t, i) => [t, inventory[i]]), lineStyle: { width: 1, color, opacity: 0.7 }, itemStyle: { color } })
    }
    // Per-block micro metric as rectangles spanning each block.
    const blockData = series.blocks.map((b) => [b.start_us / 1e6, b.end_us / 1e6, (b as Record<string, unknown>)[micro] ?? null])
    out.push({
      id: 'micro', name: meta.label, type: 'custom', clip: true, xAxisIndex: 3, yAxisIndex: 3, data: blockData,
      encode: { x: [0, 1], y: 2 },
      renderItem: (_: unknown, api: { value: (i: number) => number; coord: (p: number[]) => number[]; style: (o: object) => object }) => {
        const v = api.value(2)
        if (v === null || Number.isNaN(v)) return null
        const [x0, y0] = api.coord([api.value(0), 0])
        const [x1, y1] = api.coord([api.value(1), v])
        const signed = micro !== 'spread' && micro !== 'volume'
        return { type: 'rect', shape: { x: x0 + 1, y: Math.min(y0, y1), width: Math.max(1, x1 - x0 - 2), height: Math.abs(y1 - y0) },
          style: { fill: signed ? (v >= 0 ? c.up : c.down) : c.muted, opacity: 0.8 } }
      },
    })
    if (fills?.status === 'ověřeno') {
      for (const side of ['B', 'A'] as const) {
        out.push({ id: `fills-${side}`, name: side === 'B' ? 'Náš nákup' : 'Náš prodej', type: 'scatter', xAxisIndex: 0, yAxisIndex: 0,
          symbol: side === 'B' ? 'triangle' : 'path://M0,0 L10,0 L5,10 Z', symbolSize: 8,
          itemStyle: { color: side === 'B' ? c.up : c.down, borderColor: c.surface, borderWidth: 1 },
          data: fills.fills.filter((f) => f.side === side).map((f) => [f.t, f.price, f.quantity]) })
      }
    }
    return {
      animation: false, backgroundColor: 'transparent', textStyle: { fontFamily: 'Geist Variable, sans-serif' },
      grid: grids, xAxis, yAxis, series: out,
      axisPointer: { link: [{ xAxisIndex: 'all' }], lineStyle: { color: c.muted, type: 'dashed' }, label: { show: false } },
      tooltip: {
        trigger: 'axis', confine: true, backgroundColor: dark ? '#232730' : '#ffffff', borderColor: c.axis,
        textStyle: { color: dark ? '#e6e9ee' : '#232833', fontSize: 12 },
        formatter: (items: { seriesId: string; seriesName: string; value: number[]; color: string; axisValue: number }[]) => {
          if (!items.length) return ''
          const t = items[0].axisValue
          const block = series.blocks.find((b) => b.start_us / 1e6 <= t && t < b.end_us / 1e6)
          const rows = items.filter((p) => p.seriesId !== 'micro').map((p) => {
            const kind = p.seriesId === 'mid' ? '' : p.seriesId.startsWith('pnl') ? 'PnL ' : p.seriesId.startsWith('inv') ? 'pozice ' : ''
            return `<div style="display:flex;gap:12px;justify-content:space-between"><span><span style="display:inline-block;width:8px;height:8px;border-radius:2px;background:${p.color};margin-right:6px"></span>${kind}${p.seriesName}</span><b>${fmt(p.value[1])}</b></div>`
          })
          const ctx = block ? `<div style="margin-top:6px;opacity:.75">Blok ${clock(block.start_us / 1e6)}–${clock(block.end_us / 1e6)} · Δmid ${fmt(block.ret ?? null, { signed: true })} · flow ${fmt(block.flow ?? null, { signed: true })} · spread ${fmt(block.spread ?? null)}</div>` : ''
          return `<div style="min-width:220px"><div style="margin-bottom:4px;font-weight:600">${clock(t)}</div>${rows.join('')}${ctx}</div>`
        },
      },
      dataZoom: [
        { type: 'inside', xAxisIndex: axes, filterMode: 'none', startValue: zoom?.[0], endValue: zoom?.[1] },
        { type: 'slider', xAxisIndex: axes, filterMode: 'none', bottom: 8, height: 22, startValue: zoom?.[0], endValue: zoom?.[1],
          borderColor: c.axis, fillerColor: dark ? 'rgba(57,135,229,.15)' : 'rgba(42,120,214,.12)', labelFormatter: (v: number) => clock(v),
          textStyle: { color: c.muted }, dataBackground: { lineStyle: { color: c.muted }, areaStyle: { color: c.grid } } },
      ],
    }
  }, [series, runs, colors, dark, micro, fills, zoom?.[0], zoom?.[1]])

  // Window statistics: what did the market do in the visible range?
  const stats = useMemo(() => {
    const m = series.market
    const idx = m.t.map((t, i) => [t, i] as const).filter(([t]) => t >= range[0] && t <= range[1]).map(([, i]) => i)
    const mids = idx.map((i) => m.mid[i]).filter((v): v is number => v !== null)
    const sum = (k: 'signed_volume' | 'ofi') => idx.reduce((a, i) => a + (m[k][i] ?? 0), 0)
    const avg = (k: 'spread' | 'imbalance') => { const v = idx.map((i) => m[k][i]).filter((x): x is number => x !== null); return v.length ? v.reduce((a, b) => a + b, 0) / v.length : null }
    const pnl = Object.fromEntries(runs.map((r) => {
      const cv = series.runs[r.id]
      if (cv?.status !== 'ověřeno') return [r.id, null]
      const at = (t: number) => { let v = 0; for (let i = 0; i < cv.t!.length && cv.t![i] <= t; i++) v = cv.pnl![i]; return v }
      return [r.id, at(range[1]) - at(range[0])]
    }))
    return { move: mids.length ? mids[mids.length - 1] - mids[0] : null, high: mids.length ? Math.max(...mids) : null,
      low: mids.length ? Math.min(...mids) : null, flow: sum('signed_volume'), ofi: sum('ofi'), spread: avg('spread'), imbalance: avg('imbalance'), pnl }
  }, [series, runs, range[0], range[1]])


  const stressCount = series.blocks.filter((b) => b.stress).length
  const height = useChartHeight()
  return (
    <section className="bg-card rounded-lg border">
      <div className="flex flex-wrap items-center gap-x-6 gap-y-3 px-4 pt-3 pb-3">
        <h2 className="text-sm font-medium">
          Trh × PnL <span className="text-muted-foreground font-normal tabular-nums">{zoom ? `${clock(zoom[0])}–${clock(zoom[1])}` : 'celý TRAIN dataset'}</span>
        </h2>
        <dl className="flex flex-wrap gap-x-5 gap-y-1 text-xs">
          <Stat label="Δ mid" value={fmt(stats.move, { signed: true })} className={tone(stats.move)} title={`Rozsah ${fmt(stats.low)} – ${fmt(stats.high)} tick`} />
          <Stat label="Flow" value={fmt(stats.flow, { signed: true, compact: true })} className={tone(stats.flow)} title="Σ podepsaný objem obchodů; + = agresivní nákupy" />
          <Stat label="OFI" value={fmt(stats.ofi, { signed: true, compact: true })} className={tone(stats.ofi)} title="Σ order-flow imbalance na nejlepších cenách" />
          <Stat label="Ø spread" value={fmt(stats.spread, { digits: 2 })} title="tick" />
          <Stat label="Ø imbalance" value={fmt(stats.imbalance, { digits: 3, signed: true })} title="na nejlepší ceně" />
          <Stat label="Stres" value={String(stressCount)} title="Bloky s |Δmid| ≥ 2σ, podbarvené v grafu" />
        </dl>
        <ToggleGroup className="ml-auto" value={[micro]} onValueChange={(v) => v[0] && onMicro(v[0] as Micro)} variant="outline" size="sm" aria-label="Spodní panel">
          {MICRO.map((m) => <ToggleGroupItem key={m.key} value={m.key} title={m.hint}>{m.label}</ToggleGroupItem>)}
        </ToggleGroup>
      </div>

      {runs.length > 0 ? <Ledger runs={runs} series={series} colors={colors} windowPnl={stats.pnl} zoom={zoom} onOpen={onOpen} />
        : <p className="text-muted-foreground border-t px-4 py-2.5 text-sm">Vyber běhy vlevo pro PnL a pozici.</p>}

      {series.market.status !== 'ověřeno' && (
        <div className="mx-4 mt-3 flex items-center gap-2 rounded-md border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-sm">
          <AlertTriangle className="size-4 text-amber-500" /> {series.market.status}
        </div>
      )}
      <div className="px-1 pt-2"><EChart option={option} height={height} onZoom={onZoom} /></div>
      <div className="text-muted-foreground flex flex-wrap items-center gap-x-4 gap-y-1 border-t px-4 py-2 text-xs">
        <span className="flex items-center gap-1.5"><Swatch color={c.down} />stres dolů</span>
        <span className="flex items-center gap-1.5"><Swatch color={c.up} />stres nahoru</span>
        <span>
          {fills ? (fills.status === 'ověřeno' ? `${fills.fills.length} fillů ${shortName(focus!.candidate)} v okně` : fills.status)
            : focus ? 'Filly prvního běhu se ukážou pod 30 min.' : null}
        </span>
        <span className="ml-auto">Blok {series.block / 60} min · táhni nebo scrolluj pro zoom</span>
        {runs.length > 0 && runs.every((run) => !series.runs[run.id]?.inventory) && <span>Průběh pozice není uložený; konečná pozice je v detailu běhu.</span>}
      </div>
    </section>
  )
}

/** Chart height follows the viewport so the whole panel stays in view on laptops and grows on tall screens. */
function useChartHeight() {
  const pick = () => Math.round(Math.min(780, Math.max(480, window.innerHeight - 300)))
  const [height, setHeight] = useState(pick)
  useEffect(() => {
    const onResize = () => setHeight(pick())
    window.addEventListener('resize', onResize)
    return () => window.removeEventListener('resize', onResize)
  }, [])
  return height
}

function Swatch({ color }: { color: string }) {
  return <span aria-hidden className="size-2.5 rounded-[3px] opacity-60" style={{ background: color }} />
}

function Stat({ label, value, title, className }: { label: string; value: string; title?: string; className?: string }) {
  return (
    <div className="flex items-baseline gap-1.5" title={title}>
      <dt className="text-muted-foreground">{label}</dt>
      <dd className={cn('font-medium tabular-nums', className)}>{value}</dd>
    </div>
  )
}

type LedgerProps = {
  runs: Run[]; series: Series; colors: Record<string, string>; windowPnl: Record<string, number | null>
  zoom: [number, number] | null; onOpen: (id: string) => void
}

/**
 * One row per selected run. Scope columns run widest to narrowest: whole tape, split, zoom window
 * (the window column appears only while zoomed, so it is never mistaken for the split result).
 */
function Ledger({ runs, series, colors, windowPnl, zoom, onOpen }: LedgerProps) {
  const split = runs[0]?.split ?? ''
  const head = 'text-muted-foreground h-8 px-3 text-right text-[11px] font-normal whitespace-nowrap'
  return (
    <div className="overflow-x-auto border-t">
      <table className="w-full text-sm tabular-nums">
        <thead className="border-b">
          <tr>
            <th className={cn(head, 'pl-4 text-left')}>Běh</th>
            <th className={head} title="Jeden souvislý účet nad celým TRAIN datasetem">{SCOPE.split(split)}</th>
            {zoom && <th className={cn(head, 'text-foreground')}>{SCOPE.window} {clock(zoom[0])}–{clock(zoom[1])}</th>}
            <th className={head} title="Korelace ΔPnL a Δmid po blocích; popisná, bloky nejsou nezávislé">corr Δmid</th>
            <th className={head} title="Sklon ΔPnL na Δmid po blocích">β</th>
            <th className={head} title="Součet ΔPnL v blocích s |Δmid| ≥ 2σ">Ve stresu</th>
            <th className={head}>Nejhorší blok</th>
            <th className="w-8" />
          </tr>
        </thead>
        <tbody>
          {runs.map((r) => {
            const s = series.summary[r.id]
            const directional = s?.corr_ret != null && Math.abs(s.corr_ret) >= 0.5
            return (
              <tr key={r.id} className="border-b last:border-0">
                <td className="max-w-64 py-1.5 pr-3 pl-4">
                  <span className="flex min-w-0 items-center gap-2">
                    <span className="size-2.5 shrink-0 rounded-[3px]" style={{ background: colors[r.id] }} />
                    <span className="truncate font-medium" title={r.candidate}>{shortName(r.candidate)}</span>
                  </span>
                </td>
                <td className="px-3 text-right"><Pnl value={r.metrics?.pnl} signed /></td>
                {zoom && <td className="bg-muted/50 px-3 text-right"><Pnl value={windowPnl[r.id]} signed /></td>}
                {s ? <>
                  <td className={cn('px-3 text-right', directional && 'text-amber-600 dark:text-amber-400')}
                    title={directional ? 'PnL výrazně sleduje směr trhu: spíš směrová expozice než spread capture' : undefined}>{fmt(s.corr_ret, { digits: 2 })}</td>
                  <td className="px-3 text-right">{fmt(s.beta_ret, { digits: 1 })}</td>
                  <td className="px-3 text-right"><Pnl value={s.stress_pnl} signed /></td>
                  <td className="px-3 text-right whitespace-nowrap">
                    <span className="text-muted-foreground mr-1.5">{s.worst_block !== null ? clock(s.worst_block / 1e6) : '—'}</span><Pnl value={s.worst_pnl} signed />
                  </td>
                </> : <td colSpan={4} className="text-muted-foreground px-3 text-right text-xs">{series.runs[r.id]?.status ?? '—'}</td>}
                <td className="pr-2 text-right">
                  <Button variant="ghost" size="icon-xs" className="text-muted-foreground" aria-label={`Detail ${r.candidate}`} onClick={() => onOpen(r.id)}><PanelRightOpen /></Button>
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}
