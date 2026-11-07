import { EChart, type EChartsOption } from '@/components/EChart'
import type { Run, Series } from '@/lib/api'
import { clock, shortName } from '@/lib/format'
import { chrome } from '@/lib/palette'

type Props = { series: Series; runs: Run[]; colors: Record<string, string>; dark: boolean }

export function FoldCurves({ series, runs, colors, dark }: Props) {
  const c = chrome(dark)
  const folds = [...new Set(runs.flatMap((run) => (series.runs[run.id]?.folds ?? []).map((f) => f.fold)))].sort((a, b) => a - b)
  return <section className="flex flex-col gap-4">
    <p className="text-muted-foreground text-sm">PnL jednotlivých foldů · tick·lot. Každý fold začíná s novým účtem. Křivky se nesčítají ani nespojují. Poslední bod zahrnuje konečné ocenění a doběh příkazů.</p>
    {!runs.length && <p>Vyber běhy pro porovnání křivek.</p>}
    {runs.filter((run) => !series.runs[run.id]?.folds?.length).map((run) => <p key={run.id}>{shortName(run.candidate)}: {series.runs[run.id]?.status ?? 'křivky chybí'}</p>)}
    {folds.map((fold) => {
      const entries = runs.flatMap((run) => {
        const curve = series.runs[run.id]?.folds?.find((f) => f.fold === fold)
        return curve ? [{ run, curve }] : []
      })
      const valid = entries.filter(({ curve }) => curve.status === 'ověřeno')
      const bounds = entries.flatMap(({ curve }) => curve.validation.map((t) => t / 1e6))
      const option: EChartsOption = {
        animation: false,
        tooltip: { trigger: 'axis' },
        legend: { top: 0, type: 'scroll', textStyle: { color: c.muted } },
        grid: { left: 70, right: 25, top: 40, bottom: 55 },
        xAxis: { type: 'value', min: Math.min(...bounds), max: Math.max(...bounds), axisLabel: { color: c.muted, formatter: clock }, splitLine: { show: false } },
        yAxis: { type: 'value', name: 'PnL', axisLabel: { color: c.muted }, splitLine: { lineStyle: { color: c.grid } } },
        dataZoom: [{ type: 'inside' }, { type: 'slider', height: 18, bottom: 4 }],
        series: valid.map(({ run, curve }) => ({
          name: `${shortName(run.candidate)} · ${run.id}`, type: 'line', showSymbol: false,
          lineStyle: { color: colors[run.id], width: 1.5 }, itemStyle: { color: colors[run.id] },
          data: curve.t.map((t, i) => [t, curve.pnl[i]]),
        })),
      }
      return <div key={fold} className="rounded-lg border p-3">
        <h3 className="text-sm font-medium">Fold {fold}</h3>
        {entries.map(({ run, curve }) => <p key={run.id} className="text-muted-foreground text-xs">{shortName(run.candidate)} · {clock(curve.validation[0] / 1e6)}–{clock(curve.validation[1] / 1e6)} · {curve.status} · {curve.integrity}</p>)}
        {!!valid.length && <EChart option={option} height={280} />}
      </div>
    })}
  </section>
}
