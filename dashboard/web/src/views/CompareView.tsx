import { useEffect, useState } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Switch } from '@/components/ui/switch'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { get, type Comparison } from '@/lib/api'
import { fmt, shortName, tone } from '@/lib/format'
import { WholePnl } from '@/components/Pnl'
import { SCOPE, WHOLE_MISSING } from '@/lib/scope'

const BETTER: Record<string, 'high' | 'low'> = {
  pnl: 'high', breach_penalty: 'low', drawdown_sampled: 'low', abs_inventory_q95: 'low', abs_inventory_q997: 'low',
}
const LEVEL: Record<string, string> = { compatible: 'srovnatelné', warning: 'podmíněně', incompatible: 'nesrovnatelné' }

type Props = { dataset: string; ids: string[]; colors: Record<string, string>; metrics: string[]; definitions: Record<string, string>; onOpen: (id: string) => void }

export function CompareView({ dataset, ids, colors, metrics, definitions, onOpen }: Props) {
  const [data, setData] = useState<Comparison | null>(null)
  const [error, setError] = useState('')
  const [onlyDiff, setOnlyDiff] = useState(true)
  useEffect(() => {
    setError('')
    if (!ids.length) { setData(null); return }
    get<Comparison>('compare', { dataset, runs: ids.join(',') }).then(setData).catch((e) => setError(e.message))
  }, [dataset, ids.join(',')])

  if (!ids.length) return <Empty text="Vyber vlevo 2–8 běhů. První vybraný je reference pro Δ." />
  if (error) return <Empty text={error} />
  if (!data) return <Empty text="Načítám…" />
  const ref = data.runs[0]
  const params = data.params.filter((p) => !onlyDiff || p.differs)

  return (
    <div className="flex flex-col gap-4">
      <Card>
        <CardHeader>
          <CardTitle>Srovnání běhů</CardTitle>
          <CardDescription>Reference {shortName(ref.candidate)}. Δ jen u srovnatelných běhů.</CardDescription>
        </CardHeader>
        <CardContent className="px-0">
          <div className="overflow-x-auto">
            <Table className="text-xs tabular-nums">
              <TableHeader>
                <TableRow>
                  <TableHead className="pl-4">Metrika</TableHead>
                  {data.runs.map((r) => (
                    <TableHead key={r.id} className="text-right">
                      <button className="inline-flex items-center gap-1.5 hover:underline" onClick={() => onOpen(r.id)}>
                        <span className="size-2 rounded-sm" style={{ background: colors[r.id] }} />{shortName(r.candidate)}
                      </button>
                      <div className="text-muted-foreground font-normal">{r.split}</div>
                    </TableHead>
                  ))}
                </TableRow>
              </TableHeader>
              <TableBody>
                <TableRow>
                  <TableCell className="text-muted-foreground pl-4">Srovnatelnost</TableCell>
                  {data.runs.map((r, i) => (
                    <TableCell key={r.id} className="text-right">
                      {i === 0 ? <Badge variant="outline">reference</Badge> : r.comparison ? (
                        <Badge variant={r.comparison.level === 'incompatible' ? 'destructive' : r.comparison.level === 'warning' ? 'secondary' : 'outline'}
                          title={r.comparison.checks.map((c) => `${c.status} ${c.name}`).join('\n')}>
                          {LEVEL[r.comparison.level]}{r.comparison.checks.length ? ` · ${r.comparison.checks.length}` : ''}
                        </Badge>
                      ) : '—'}
                    </TableCell>
                  ))}
                </TableRow>
                <TableRow className="bg-muted/40">
                  <TableCell className="pl-4" title={WHOLE_MISSING}>
                    <span className="font-semibold">{SCOPE.whole}</span>
                    <div className="text-muted-foreground text-[11px]">uložený audit, ne součet splitů</div>
                  </TableCell>
                  {data.runs.map((r, i) => {
                    const v = r.whole_dataset?.pnl ?? null
                    const base = data.runs[0].whole_dataset?.pnl ?? null
                    const d = i > 0 && r.comparison && r.comparison.level !== 'incompatible' && v !== null && base !== null ? v - base : null
                    return (
                      <TableCell key={r.id} className="text-right">
                        <WholePnl run={r} className="font-semibold" />
                        {d !== null && d !== 0 && <div className={`text-[11px] ${tone(d)}`}>{fmt(d, { signed: true })}</div>}
                      </TableCell>
                    )
                  })}
                </TableRow>
                {metrics.map((m) => {
                  const values = data.runs.map((r) => r.metrics?.[m] ?? null)
                  const finite = values.filter((v): v is number => v !== null)
                  const best = BETTER[m] && finite.length > 1 ? (BETTER[m] === 'high' ? Math.max(...finite) : Math.min(...finite)) : null
                  return (
                    <TableRow key={m}>
                      <TableCell className="pl-4" title={definitions[m]}>
                        <span className={m === 'pnl' ? 'font-semibold' : ''}>{m === 'pnl' ? `pnl, ${SCOPE.split(ref.split).toLowerCase()}` : m}</span>
                        <div className="text-muted-foreground max-w-72 truncate text-[11px]">{definitions[m]}</div>
                      </TableCell>
                      {data.runs.map((r, i) => {
                        const v = values[i]
                        const comparable = i > 0 && r.comparison && r.comparison.level !== 'incompatible'
                        const d = comparable && v !== null && values[0] !== null ? v - values[0] : null
                        return (
                          <TableCell key={r.id} className={`text-right ${v !== null && v === best ? 'font-semibold' : ''}`}>
                            {fmt(v)}
                            {d !== null && d !== 0 && <div className={`text-[11px] ${BETTER[m] === 'low' ? tone(-d) : BETTER[m] ? tone(d) : 'text-muted-foreground'}`}>{fmt(d, { signed: true })}</div>}
                          </TableCell>
                        )
                      })}
                    </TableRow>
                  )
                })}
                <TableRow>
                  <TableCell className="text-muted-foreground pl-4">Závěr</TableCell>
                  {data.runs.map((r) => <TableCell key={r.id} className="max-w-60 text-right whitespace-normal">{r.note ? `${r.note.conclusion}: ${r.note.text}` : '—'}</TableCell>)}
                </TableRow>
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <div>
            <CardTitle>Parametry</CardTitle>
            <CardDescription>{data.params.filter((p) => p.differs).length} z {data.params.length} parametrů se liší.</CardDescription>
          </div>
          <label className="flex items-center gap-2 text-sm"><Switch checked={onlyDiff} onCheckedChange={setOnlyDiff} />jen rozdíly</label>
        </CardHeader>
        <CardContent className="px-0">
          <Table className="text-xs tabular-nums">
            <TableHeader>
              <TableRow>
                <TableHead className="pl-4">Parametr</TableHead>
                {data.runs.map((r) => <TableHead key={r.id} className="text-right">{shortName(r.candidate)}</TableHead>)}
              </TableRow>
            </TableHeader>
            <TableBody>
              <TableRow>
                <TableCell className="text-muted-foreground pl-4">strategie</TableCell>
                {data.runs.map((r) => <TableCell key={r.id} className="text-right">{r.strategy?.split('/').slice(-2).join('/')}</TableCell>)}
              </TableRow>
              {params.map((p) => (
                <TableRow key={p.name} className={p.differs ? 'bg-amber-500/5' : ''}>
                  <TableCell className="pl-4">{p.name}</TableCell>
                  {p.values.map((v, i) => <TableCell key={i} className="text-right">{v === null || v === undefined ? '—' : typeof v === 'number' ? fmt(v, { digits: undefined }) : JSON.stringify(v)}</TableCell>)}
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}

function Empty({ text }: { text: string }) {
  return <Card><CardContent className="text-muted-foreground py-10 text-center text-sm">{text}</CardContent></Card>
}
