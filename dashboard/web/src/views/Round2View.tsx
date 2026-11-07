import { useEffect, useMemo, useState } from 'react'
import { ExternalLink } from 'lucide-react'
import { EChart, type EChartsOption } from '@/components/EChart'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { ToggleGroup, ToggleGroupItem } from '@/components/ui/toggle-group'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { get, type Transfer } from '@/lib/api'
import { clock, fmt, tone } from '@/lib/format'
import { chrome, seriesColor } from '@/lib/palette'

const sourceUrl = (path: string) => `https://github.com/olexamatej/qminers-templated/blob/main/${path}`

export function Round2View({ dark, reload }: { dark: boolean; reload: number }) {
  const [data, setData] = useState<Transfer | null>(null)
  const [error, setError] = useState('')
  const [metric, setMetric] = useState<'pnl' | 'drawdown'>('pnl')
  useEffect(() => {
    let active = true
    get<Transfer>('round2-transfer').then((result) => { if (active) { setData(result); setError('') } })
      .catch((e: Error) => { if (active) { setData(null); setError(e.message) } })
    return () => { active = false }
  }, [reload])

  const option = useMemo<EChartsOption>(() => {
    const c = chrome(dark)
    return {
      animation: false, backgroundColor: 'transparent', textStyle: { fontFamily: 'Geist Variable, sans-serif' },
      grid: { top: 48, left: 76, right: 24, bottom: 72 },
      legend: { top: 4, textStyle: { color: c.text }, icon: 'roundRect', itemWidth: 16, itemHeight: 3 },
      tooltip: {
        trigger: 'axis', confine: true, backgroundColor: c.surface, borderColor: c.axis, textStyle: { color: c.text },
        valueFormatter: (value: number) => fmt(value),
      },
      xAxis: { type: 'value', min: 0, max: data?.duration_seconds ?? 6000, splitLine: { show: false },
        axisLabel: { color: c.muted, formatter: (v: number) => clock(v), hideOverlap: true },
        axisLine: { lineStyle: { color: c.axis } } },
      yAxis: { type: 'value', name: 'tick·lot', nameTextStyle: { color: c.muted },
        axisLabel: { color: c.muted, formatter: (v: number) => fmt(v, { compact: true }) },
        splitLine: { lineStyle: { color: c.grid } } },
      dataZoom: [{ type: 'inside', filterMode: 'none' }, { type: 'slider', bottom: 8, height: 20,
        borderColor: c.axis, textStyle: { color: c.muted }, labelFormatter: (v: number) => clock(v) }],
      series: data?.runs.map((run, i) => ({
        id: run.id, name: run.strategy, type: 'line', showSymbol: false, step: 'end',
        lineStyle: { width: 1.75 }, itemStyle: { color: seriesColor(i, dark) },
        data: run.curve.map((point) => [point[0], point[metric === 'pnl' ? 1 : 2]]),
        markLine: { silent: true, symbol: 'none', label: { show: false },
          lineStyle: { color: c.muted, type: 'dashed', opacity: 0.6 }, data: [{ yAxis: 0 }] },
      })) ?? [],
    }
  }, [data, dark, metric])

  if (error) return <p role="alert" className="border-destructive/40 bg-destructive/10 rounded-md border p-4 text-sm">{error}</p>
  if (!data) return <Skeleton className="h-[640px] w-full rounded-lg" />
  const baseline = data.runs.find((run) => run.strategy === 'HB5')
  const best = data.runs.reduce<Transfer['runs'][number] | undefined>((a, b) => !a || b.metrics.pnl > a.metrics.pnl ? b : a, undefined)
  const allNegative = data.runs.length === 3 && data.runs.every((run) => run.metrics.pnl < 0)

  return (
    <section className="flex flex-col gap-4" aria-label="Round 1 strategie na Round 2">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold tracking-tight">Round 1 strategie na Round 2</h1>
          <p className="text-muted-foreground mt-1 max-w-prose text-sm">
            HB5, V a G beze změn na celé {fmt(data.duration_seconds / 60, { digits: 0 })}minutové pásce. Původní koeficienty, jeden souvislý účet.
          </p>
        </div>
        <Button variant="outline" size="sm" render={<a href={sourceUrl(data.report)} target="_blank" rel="noreferrer" />}>
          Lukasův report<ExternalLink />
        </Button>
      </div>

      {data.errors.length > 0 && <div role="alert" className="border-destructive/40 bg-destructive/10 rounded-md border p-3 text-sm">
        <p>Část uložených výsledků nelze ověřit.</p>
        {data.errors.map((message) => <p key={message} className="mt-1 break-words text-xs">{message}</p>)}
      </div>}

      {best && <p className="border-l-2 border-primary pl-3 text-sm">
        {allNegative ? <>Všechny tři strategie skončily ve ztrátě. Nejmenší ztrátu má <strong>G: {fmt(best.metrics.pnl)}.</strong></>
          : <>Nejvyšší uložené PnL má <strong>{best.strategy}: {fmt(best.metrics.pnl)}.</strong></>}
        <span className="text-muted-foreground"> Žádná strategie nebyla povýšena. PnL už zahrnuje pokuty.</span>
      </p>}

      <Card>
        <CardHeader className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <CardTitle>{metric === 'pnl' ? 'PnL celé Round 2' : 'Propad od maxima'}</CardTitle>
            <CardDescription>0–100 min · souvislý replay · {fmt(data.rows)} událostí</CardDescription>
          </div>
          <ToggleGroup aria-label="Metrika replaye" value={[metric]} variant="outline" size="sm"
            onValueChange={(values) => { if (values[0] === 'pnl' || values[0] === 'drawdown') setMetric(values[0]) }}>
            <ToggleGroupItem value="pnl">PnL</ToggleGroupItem>
            <ToggleGroupItem value="drawdown">Propad</ToggleGroupItem>
          </ToggleGroup>
        </CardHeader>
        <CardContent className="px-1 sm:px-3">
          {data.runs.length ? <EChart option={option} height={380} /> : <p className="p-6 text-sm">Žádný ověřený replay není dostupný.</p>}
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Výsledky souvislého replaye</CardTitle></CardHeader>
        <CardContent className="px-0">
          <Table className="text-xs tabular-nums">
            <TableHeader><TableRow>
              <TableHead className="pl-4">Strategie</TableHead><TableHead className="text-right">Celkové PnL</TableHead>
              <TableHead className="text-right">Δ proti HB5</TableHead><TableHead className="text-right">Pokuta</TableHead>
              <TableHead className="text-right" title="Největší propad od maxima na sekundových vzorcích">Max. propad</TableHead>
              <TableHead className="text-right" title="Počet vyplněných příkazů">Fills</TableHead>
              <TableHead className="text-right">Objem (lot)</TableHead><TableHead className="text-right">Konečná pozice</TableHead>
              <TableHead className="pr-4 text-right">Zdroj</TableHead>
            </TableRow></TableHeader>
            <TableBody>{data.runs.map((run, i) => <TableRow key={run.id}>
              <TableCell className="pl-4 font-medium"><span className="mr-2 inline-block size-2 rounded-sm" style={{ background: seriesColor(i, dark) }} />{run.strategy}</TableCell>
              <TableCell className={`text-right font-semibold ${tone(run.metrics.pnl)}`}>{fmt(run.metrics.pnl)}</TableCell>
              <TableCell className={`text-right ${baseline ? tone(run.metrics.pnl - baseline.metrics.pnl) : ''}`}>
                {baseline ? fmt(run.metrics.pnl - baseline.metrics.pnl, { signed: true }) : '—'}
              </TableCell>
              <TableCell className="text-right text-red-600 dark:text-red-400">{fmt(run.metrics.breach_penalty)}</TableCell>
              <TableCell className="text-right">{fmt(run.metrics.drawdown_sampled)}</TableCell>
              <TableCell className="text-right">{fmt(run.metrics.fills)}</TableCell>
              <TableCell className="text-right">{fmt(run.metrics.traded_volume)}</TableCell>
              <TableCell className="text-right">{fmt(run.metrics.inventory)}</TableCell>
              <TableCell className="pr-4 text-right"><a className="underline underline-offset-4" href={sourceUrl(run.source)} target="_blank" rel="noreferrer">result.json</a></TableCell>
            </TableRow>)}</TableBody>
          </Table>
          <p className="text-muted-foreground px-4 pt-3 text-xs">Celá páska včetně původní validace a testu je prozkoumaná. Výsledky jsou lokální backtesty; žádná část Round 2 zde není nedotčený holdout.</p>
        </CardContent>
      </Card>

      {data.folds.length > 0 && <details className="group rounded-lg border bg-card">
        <summary className="cursor-pointer px-4 py-3 text-sm font-medium">Dřívější walk-forward na train · 5 foldů s refitem</summary>
        <div className="border-t py-4">
          <p className="text-muted-foreground max-w-prose px-4 pb-3 text-sm">Jiný protokol: Round 2 refity, pět resetovaných účtů a pouze train. Součet foldů nelze zaměnit za PnL celé pásky. Každá strategie měla jen 3 z 5 foldů kladné; kritérium přenositelnosti nebylo splněno.</p>
          <Table className="text-xs tabular-nums">
            <TableHeader><TableRow>
              <TableHead className="pl-4">Strategie</TableHead><TableHead className="text-right">Součet PnL</TableHead>
              {[1, 2, 3, 4, 5].map((fold) => <TableHead key={fold} className="text-right">Fold {fold}</TableHead>)}
              <TableHead className="pr-4 text-right">Pokuta</TableHead>
            </TableRow></TableHeader>
            <TableBody>{data.folds.map((run) => <TableRow key={run.run}>
              <TableCell className="pl-4 font-medium">{run.strategy}</TableCell>
              <TableCell className={`text-right font-semibold ${tone(run.pnl)}`}>{fmt(run.pnl)}</TableCell>
              {run.pnl_by_fold.map((pnl, i) => <TableCell key={i} className={`text-right ${tone(pnl)}`}>{fmt(pnl)}</TableCell>)}
              <TableCell className="pr-4 text-right">{fmt(run.penalty)}</TableCell>
            </TableRow>)}</TableBody>
          </Table>
        </div>
      </details>}

      <details className="text-muted-foreground px-1 text-xs">
        <summary className="cursor-pointer">Původ a podmínky měření</summary>
        <p className="mt-2">Lukas / LufyCZ · gpt-6.1-sol · xhigh · 7. 11. 2026, 18:43 UTC. Nativní simulátor, latence 5 ms, hloubka 20 ticků, pozice ±100 bez pokuty, tvrdý limit 1 000, pokuta 10 000/s.</p>
        <p className="mt-2">Propad používá sekundové vzorky a může minout ztráty mezi nimi. Poslední bod zahrnuje doběh čekajících příkazů.</p>
        <p className="mt-2 break-all">Dataset SHA-256 {data.dataset}</p>
        {data.runs.map((run) => <p key={run.id} className="mt-2 break-all">{run.strategy}: {run.id} · {fmt(run.runtime_seconds)} s · strategie SHA-256 {run.strategy_sha256}</p>)}
      </details>
    </section>
  )
}
