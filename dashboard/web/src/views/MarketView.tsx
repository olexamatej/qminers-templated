import { useEffect, useMemo, useState } from 'react'
import { AlertTriangle, TrendingDown, TrendingUp } from 'lucide-react'
import { EChart, type EChartsOption } from '@/components/EChart'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { Badge } from '@/components/ui/badge'
import { get, type Fill, type Run, type Series } from '@/lib/api'
import { chrome } from '@/lib/palette'
import { clock, fmt, shortName, tone } from '@/lib/format'
import type { Micro } from '@/lib/url'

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
  onZoom: (range: [number, number] | null) => void; onMicro: (m: Micro) => void
}

export function MarketView({ dataset, series, runs, colors, dark, zoom, micro, onZoom, onMicro }: Props) {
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
    ].map((g) => ({ ...g, left: 72, right: 24 }))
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
      out.push({ id: `inv-${run.id}`, name: shortName(run.candidate), type: 'line', xAxisIndex: 2, yAxisIndex: 2, showSymbol: false,
        sampling: 'lttb', step: 'end', data: curve.t!.map((t, i) => [t, curve.inventory![i]]), lineStyle: { width: 1, color, opacity: 0.7 }, itemStyle: { color } })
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
        trigger: 'axis', confine: true, backgroundColor: dark ? '#262624' : '#ffffff', borderColor: c.axis,
        textStyle: { color: dark ? '#f0efec' : '#0b0b0b', fontSize: 12 },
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
  return (
    <div className="flex flex-col gap-4">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
        <Stat label="Δ mid v okně" value={fmt(stats.move, { signed: true })} className={tone(stats.move)} sub={`${fmt(stats.low)} – ${fmt(stats.high)}`} />
        <Stat label="Flow (Σ podepsaný objem)" value={fmt(stats.flow, { signed: true, compact: true })} className={tone(stats.flow)} sub="+ = agresivní nákupy" />
        <Stat label="OFI" value={fmt(stats.ofi, { signed: true, compact: true })} className={tone(stats.ofi)} sub="best-level order flow" />
        <Stat label="Ø spread" value={fmt(stats.spread, { digits: 2 })} sub="tick" />
        <Stat label="Ø imbalance" value={fmt(stats.imbalance, { digits: 3, signed: true })} sub="na nejlepší ceně" />
        <Stat label="Stresové bloky" value={String(stressCount)} sub="|Δmid| ≥ 2σ bloků" />
      </div>
      {runs.length > 0 && (
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          {runs.map((r) => {
            const s = series.summary[r.id]
            const p = stats.pnl[r.id]
            return (
              <Card key={r.id} size="sm" className="gap-1">
                <CardHeader>
                  <CardTitle className="flex items-center gap-2 text-sm"><span className="size-2.5 rounded-sm" style={{ background: colors[r.id] }} />{shortName(r.candidate)}</CardTitle>
                </CardHeader>
                <CardContent className="flex flex-col gap-3">
                  <div title={r.whole_dataset?.source}>
                    <div className="text-muted-foreground text-xs">PnL celého datasetu</div>
                    <div className={`text-2xl font-semibold tabular-nums ${tone(r.whole_dataset?.pnl)}`}>{fmt(r.whole_dataset?.pnl, { signed: true })}</div>
                    <div className="text-muted-foreground text-[11px]">{r.whole_dataset ? 'tick·lot · uložený audit celé pásky' : 'Výsledek celé pásky není uložen.'}</div>
                  </div>
                  <div className="grid grid-cols-2 gap-x-3 gap-y-1 text-xs">
                    <span className="text-muted-foreground">PnL splitu · {r.split}</span><span className={`text-right font-medium tabular-nums ${tone(r.metrics?.pnl)}`}>{fmt(r.metrics?.pnl, { signed: true })}</span>
                    <span className="text-muted-foreground">PnL v okně</span><span className={`text-right font-medium tabular-nums ${tone(p)}`}>{fmt(p, { signed: true })}</span>
                    {s ? <>
                      <span className="text-muted-foreground">corr(ΔPnL, Δmid)</span><span className="text-right tabular-nums">{fmt(s.corr_ret, { digits: 2 })}</span>
                      <span className="text-muted-foreground">β na Δmid</span><span className="text-right tabular-nums">{fmt(s.beta_ret, { digits: 1 })}</span>
                      <span className="text-muted-foreground">PnL ve stresu</span><span className={`text-right tabular-nums ${tone(s.stress_pnl)}`}>{fmt(s.stress_pnl, { signed: true })}</span>
                      <span className="text-muted-foreground">Nejhorší blok</span><span className="text-right tabular-nums">{s.worst_block !== null ? clock(s.worst_block / 1e6) : '—'} · {fmt(s.worst_pnl, { signed: true })}</span>
                    </> : <span className="text-muted-foreground col-span-2">{series.runs[r.id]?.status ?? '—'}</span>}
                  </div>
                </CardContent>
              </Card>
            )
          })}
        </div>
      )}
      <Card className="gap-2 pb-2">
        <CardHeader className="flex flex-row flex-wrap items-start justify-between gap-3">
          <div>
            <CardTitle>Trh × PnL {zoom && <span className="text-muted-foreground font-normal">· {clock(zoom[0])}–{clock(zoom[1])}</span>}</CardTitle>
            <CardDescription>
              Sdílená časová osa. Podbarvené bloky: trh se pohnul ≥ 2σ (červeně dolů, modře nahoru). Táhni / scrolluj pro zoom; pod 30 min se zobrazí naše filly.
            </CardDescription>
          </div>
          <ToggleGroup value={[micro]} onValueChange={(v) => v[0] && onMicro(v[0] as Micro)} variant="outline" size="sm">
            {MICRO.map((m) => <ToggleGroupItem key={m.key} value={m.key} title={m.hint}>{m.label}</ToggleGroupItem>)}
          </ToggleGroup>
        </CardHeader>
        <CardContent className="px-2">
          {series.market.status !== 'ověřeno' && (
            <div className="mx-4 mb-2 flex items-center gap-2 rounded-md border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-sm">
              <AlertTriangle className="size-4 text-amber-500" /> {series.market.status}
            </div>
          )}
          <EChart option={option} height={720} onZoom={onZoom} />
          <p className="text-muted-foreground px-4 text-xs">
            {fills ? (fills.status === 'ověřeno' ? `${fills.fills.length} fillů běhu ${shortName(focus!.candidate)} v okně.` : fills.status)
              : focus ? 'Přibliž pod 30 min pro jednotlivé filly prvního vybraného běhu.' : 'Vyber běhy vlevo pro PnL a pozici.'}
            {' '}Mid/spread/imbalance: sekundové vzorky; flow/OFI/objem: součty za blok ({series.block / 60} min).
          </p>
        </CardContent>
      </Card>
      <ReadHint runs={runs} series={series} />
    </div>
  )
}

function Stat({ label, value, sub, className }: { label: string; value: string; sub?: string; className?: string }) {
  return (
    <Card size="sm" className="gap-0.5 py-3">
      <CardContent className="flex flex-col gap-0.5">
        <span className="text-muted-foreground text-xs">{label}</span>
        <span className={`text-lg font-semibold tabular-nums ${className ?? ''}`}>{value}</span>
        {sub && <span className="text-muted-foreground text-[11px]">{sub}</span>}
      </CardContent>
    </Card>
  )
}

/** One-line plain reading of the strongest relationship; descriptive, not causal proof. */
function ReadHint({ runs, series }: { runs: Run[]; series: Series }) {
  const lines = runs.flatMap((r) => {
    const s = series.summary[r.id]
    if (!s || s.corr_ret === null) return []
    const strong = Math.abs(s.corr_ret) >= 0.5
    return [{ r, s, strong }]
  })
  if (!lines.length) return null
  return (
    <Card size="sm">
      <CardContent className="flex flex-col gap-1.5 text-sm">
        {lines.map(({ r, s, strong }) => (
          <div key={r.id} className="flex flex-wrap items-center gap-2">
            {s.corr_ret! > 0 ? <TrendingUp className="size-4" /> : <TrendingDown className="size-4" />}
            <b>{shortName(r.candidate)}</b>
            <span className="text-muted-foreground">
              {strong
                ? `PnL po blocích výrazně sleduje směr trhu (corr ${fmt(s.corr_ret, { digits: 2 })}) — jde spíš o směrovou expozici než o spread capture.`
                : `PnL po blocích slabě závisí na směru trhu (corr ${fmt(s.corr_ret, { digits: 2 })}).`}
            </span>
            {s.stress_pnl !== null && <Badge variant={s.stress_pnl < 0 ? 'destructive' : 'secondary'}>stres {fmt(s.stress_pnl, { signed: true })}</Badge>}
          </div>
        ))}
        <span className="text-muted-foreground text-xs">Popisná korelace přes {series.blocks.length} bloků jednoho úseku pásky; bloky nejsou nezávislé, nejde o důkaz příčiny.</span>
      </CardContent>
    </Card>
  )
}
