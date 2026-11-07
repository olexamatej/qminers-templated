import { useMemo } from 'react'
import { EChart, type EChartsOption } from '@/components/EChart'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import type { Run, Series } from '@/lib/api'
import { chrome, diverging } from '@/lib/palette'
import { clock, fmt, shortName } from '@/lib/format'

type Props = { series: Series; runs: Run[]; colors: Record<string, string>; dark: boolean; onJump: (range: [number, number]) => void }

const scale = (values: (number | null | undefined)[]) => {
  const v = values.filter((x): x is number => x !== null && x !== undefined).map(Math.abs).sort((a, b) => a - b)
  return v.length ? v[Math.floor(v.length * 0.9)] || v[v.length - 1] : 0  // 90th pct keeps one outlier from washing out the rest
}

export function BlocksView({ series, runs, colors, dark, onJump }: Props) {
  const c = chrome(dark)
  const blocks = series.blocks
  const shown = runs.filter((r) => series.runs[r.id]?.status === 'ověřeno')
  const scales = useMemo(() => ({
    ret: scale(blocks.map((b) => b.ret)), flow: scale(blocks.map((b) => b.flow)), ofi: scale(blocks.map((b) => b.ofi)),
    imbalance: scale(blocks.map((b) => b.imbalance)),
    ...Object.fromEntries(shown.map((r) => [r.id, scale(blocks.map((b) => b.runs?.[r.id]?.pnl))])),
  }) as Record<string, number>, [series, runs])

  const scatter = useMemo<EChartsOption>(() => ({
    animation: false, backgroundColor: 'transparent', textStyle: { fontFamily: 'Geist Variable, sans-serif' },
    grid: { left: 64, right: 20, top: 44, bottom: 44 },
    legend: { top: 0, right: 0, textStyle: { color: c.text }, itemWidth: 10, itemHeight: 10 },
    xAxis: { type: 'value', name: 'Δ mid v bloku [tick]', nameLocation: 'middle', nameGap: 28, nameTextStyle: { color: c.muted },
      axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } }, axisLine: { lineStyle: { color: c.axis } } },
    yAxis: { type: 'value', name: 'ΔPnL v bloku', nameTextStyle: { color: c.muted, align: 'left' },
      axisLabel: { color: c.muted, formatter: (v: number) => fmt(v, { compact: true }) }, splitLine: { lineStyle: { color: c.grid } } },
    tooltip: { trigger: 'item', backgroundColor: dark ? '#262624' : '#fff', borderColor: c.axis, textStyle: { color: dark ? '#f0efec' : '#0b0b0b' },
      formatter: (p: { seriesName: string; value: number[] }) => `${p.seriesName}<br/>${clock(p.value[2])} · Δmid ${fmt(p.value[0], { signed: true })} · ΔPnL <b>${fmt(p.value[1], { signed: true })}</b>` },
    series: shown.map((r) => ({
      name: shortName(r.candidate), type: 'scatter', symbolSize: 9,
      itemStyle: { color: colors[r.id], borderColor: c.surface, borderWidth: 1.5, opacity: 0.85 },
      data: blocks.filter((b) => b.ret !== null && b.ret !== undefined && b.runs?.[r.id]).map((b) => [b.ret, b.runs![r.id].pnl, b.start_us / 1e6]),
    })),
  }), [series, runs, colors, dark])

  return (
    <div className="flex flex-col gap-4">
      {shown.length > 0 && blocks[0]?.ret !== undefined && (
        <Card>
          <CardHeader>
            <CardTitle>Vydělává strategie na směru trhu?</CardTitle>
            <CardDescription>Každá tečka je jeden blok: vodorovně pohyb midu, svisle PnL běhu. Šikmý mrak = směrová expozice, plochý = PnL nezávislé na směru.</CardDescription>
          </CardHeader>
          <CardContent><EChart option={scatter} height={300} /></CardContent>
        </Card>
      )}
      <Card>
        <CardHeader>
          <CardTitle>Bloky po {series.block / 60} min</CardTitle>
          <CardDescription>
            Klik na řádek přiblíží graf Trh × PnL. Barva: modrá kladná, červená záporná (škála dle 90. percentilu sloupce). Momentum = Δmid předchozího bloku.
          </CardDescription>
        </CardHeader>
        <CardContent className="px-0">
          <div className="max-h-[70vh] overflow-auto">
            <Table className="text-xs tabular-nums">
              <TableHeader className="bg-card sticky top-0 z-10">
                <TableRow>
                  <TableHead className="pl-4">Blok</TableHead>
                  <TableHead className="text-right">Δ mid</TableHead>
                  <TableHead className="text-right">Momentum</TableHead>
                  <TableHead className="text-right">Rozpětí</TableHead>
                  <TableHead className="text-right">Vol 1s</TableHead>
                  <TableHead className="text-right">Spread</TableHead>
                  <TableHead className="text-right">Imbalance</TableHead>
                  <TableHead className="text-right">Flow</TableHead>
                  <TableHead className="text-right">OFI</TableHead>
                  <TableHead className="text-right">Objem</TableHead>
                  {shown.map((r) => (
                    <TableHead key={r.id} className="border-l text-right" colSpan={3}>
                      <span className="inline-flex items-center gap-1.5"><span className="size-2 rounded-sm" style={{ background: colors[r.id] }} />{shortName(r.candidate)}</span>
                    </TableHead>
                  ))}
                </TableRow>
                {shown.length > 0 && (
                  <TableRow className="text-muted-foreground">
                    <TableHead colSpan={10} />
                    {shown.map((r) => [
                      <TableHead key={`${r.id}p`} className="border-l text-right">ΔPnL</TableHead>,
                      <TableHead key={`${r.id}f`} className="text-right">filly</TableHead>,
                      <TableHead key={`${r.id}i`} className="text-right">pozice</TableHead>,
                    ])}
                  </TableRow>
                )}
              </TableHeader>
              <TableBody>
                {blocks.map((b) => (
                  <TableRow key={b.start_us} className="cursor-pointer" onClick={() => onJump([b.start_us / 1e6, b.end_us / 1e6])}>
                    <TableCell className="pl-4 whitespace-nowrap">
                      {clock(b.start_us / 1e6)}–{clock(b.end_us / 1e6)}
                      {b.stress && <Badge variant={b.stress === 'down' ? 'destructive' : 'secondary'} className="ml-2 h-4 px-1 text-[10px]">{b.stress === 'down' ? '▼ stres' : '▲ stres'}</Badge>}
                    </TableCell>
                    <Heat v={b.ret} s={scales.ret} dark={dark} signed />
                    <Heat v={b.momentum} s={scales.ret} dark={dark} signed />
                    <TableCell className="text-right">{b.high != null && b.low != null ? fmt(b.high - b.low) : '—'}</TableCell>
                    <TableCell className="text-right">{fmt(b.vol, { digits: 2 })}</TableCell>
                    <TableCell className="text-right">{fmt(b.spread, { digits: 2 })}</TableCell>
                    <Heat v={b.imbalance} s={scales.imbalance} dark={dark} signed digits={3} />
                    <Heat v={b.flow} s={scales.flow} dark={dark} signed compact />
                    <Heat v={b.ofi} s={scales.ofi} dark={dark} signed compact />
                    <TableCell className="text-right">{fmt(b.volume, { compact: true })}</TableCell>
                    {shown.map((r) => {
                      const x = b.runs?.[r.id]
                      return [
                        <Heat key={`${r.id}p`} v={x?.pnl} s={scales[r.id]} dark={dark} signed className="border-l" />,
                        <TableCell key={`${r.id}f`} className="text-right">{fmt(x?.fills)}</TableCell>,
                        <TableCell key={`${r.id}i`} className="text-right">{fmt(x?.inventory)}</TableCell>,
                      ]
                    })}
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
          {blocks[0]?.ret === undefined && <p className="text-muted-foreground px-4 pt-3 text-sm">{series.market.status} — tržní sloupce chybí, PnL bloků zůstává.</p>}
        </CardContent>
      </Card>
    </div>
  )
}

function Heat({ v, s, dark, signed, digits, compact, className }: { v: number | null | undefined; s: number; dark: boolean; signed?: boolean; digits?: number; compact?: boolean; className?: string }) {
  return (
    <TableCell className={`text-right ${className ?? ''}`} style={{ background: diverging(v, s, dark) }}>
      {fmt(v, { signed, digits, compact })}
    </TableCell>
  )
}
