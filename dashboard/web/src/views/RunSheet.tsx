import { useEffect, useState } from 'react'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/components/ui/sheet'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { get, type Detail } from '@/lib/api'
import { fmt, shortName } from '@/lib/format'
import { Pnl, WholePnl } from '@/components/Pnl'
import { SCOPE, WHOLE_MISSING } from '@/lib/scope'

type Props = { dataset: string; id: string | null; metrics: string[]; definitions: Record<string, string>; eof: string; onClose: () => void }

export function RunSheet({ dataset, id, metrics, definitions, eof, onClose }: Props) {
  const [run, setRun] = useState<Detail | null>(null)
  const [error, setError] = useState('')
  useEffect(() => {
    setRun(null); setError('')
    if (id) get<Detail>('run', { dataset, id }).then(setRun).catch((e) => setError(e.message))
  }, [dataset, id])
  return (
    <Sheet open={!!id} onOpenChange={(o) => !o && onClose()}>
      <SheetContent className="w-full overflow-y-auto sm:max-w-xl">
        <SheetHeader>
          <SheetTitle>{run ? shortName(run.candidate) : 'Detail běhu'}</SheetTitle>
          <SheetDescription className="break-all">{id}</SheetDescription>
        </SheetHeader>
        {error && <p className="text-destructive px-4 text-sm">{error}</p>}
        {run && (
          <div className="flex flex-col gap-4 px-4 pb-8 text-sm">
            <dl className="grid grid-cols-2 overflow-hidden rounded-lg border">
              <div className="flex flex-col gap-0.5 p-3">
                <dt className="text-muted-foreground text-xs">{SCOPE.whole}</dt>
                <dd className="text-xl font-semibold"><WholePnl run={run} signed /></dd>
                <dd className="text-muted-foreground text-[11px] break-all">{run.whole_dataset ? `Audit: ${run.whole_dataset.source}` : WHOLE_MISSING}</dd>
              </div>
              <div className="flex flex-col gap-0.5 border-l p-3">
                <dt className="text-muted-foreground text-xs">{SCOPE.split(run.split)}</dt>
                <dd className="text-xl font-semibold"><Pnl value={run.metrics?.pnl} signed /></dd>
                <dd className="text-muted-foreground text-[11px]">Účet resetovaný na začátku splitu</dd>
              </div>
            </dl>
            <div className="flex flex-wrap gap-1.5">
              <Badge variant="outline">{run.split}</Badge>
              <Badge variant={run.status === 'completed' ? 'secondary' : 'destructive'}>{run.status}</Badge>
              <Badge variant={run.log_status === 'ověřeno' ? 'outline' : 'destructive'}>křivka: {run.log_status}</Badge>
            </div>
            {run.author && (
              <p><span className="text-muted-foreground">Autor: </span>{run.author.member}
                <span className="text-muted-foreground"> · {run.author.model} · {run.author.reasoning_effort}{run.author.estimated && ' (odhad)'}</span></p>
            )}
            {run.author?.credited && (
              <p><span className="text-muted-foreground">Původní autor: </span>{run.author.credited.member}
                <span className="text-muted-foreground"> · {run.author.credited.model} · {run.author.credited.reasoning_effort}{run.author.credited.estimated && ' (odhad)'}</span></p>
            )}
            {run.claim && <p><span className="text-muted-foreground">Hypotéza: </span>{run.claim}</p>}
            {run.error && <p className="text-destructive">{run.error}</p>}
            {run.warnings.map((w) => <p key={w} className="text-amber-600">{w}</p>)}
            {run.notes.map((n, i) => <blockquote key={i} className="border-l-2 pl-3"><b>{n.conclusion}</b>: {n.text}</blockquote>)}
            <Separator />
            <dl className="grid grid-cols-[1fr_auto] gap-x-4 gap-y-1.5">
              {metrics.map((m) => [
                <dt key={`${m}t`} title={definitions[m]}>{m}<div className="text-muted-foreground text-[11px]">{definitions[m]}</div></dt>,
                <dd key={`${m}d`} className="text-right tabular-nums">{fmt(run.metrics?.[m] ?? null)}</dd>,
              ])}
            </dl>
            <Separator />
            <Section title="Parametry" value={run.params} />
            <Section title="Výstup" value={run.outcome} />
            <Section title="Prostředí" value={{ environment: run.environment, git: run.git }} />
            <Section title="Cesty logů" value={run.log_paths} />
            <p className="text-muted-foreground text-xs">{eof}</p>
          </div>
        )}
      </SheetContent>
    </Sheet>
  )
}

function Section({ title, value }: { title: string; value: unknown }) {
  return (
    <details>
      <summary className="cursor-pointer font-medium">{title}</summary>
      <pre className="bg-muted mt-2 max-h-80 overflow-auto rounded-md p-3 text-[11px] break-all whitespace-pre-wrap">{JSON.stringify(value, null, 2)}</pre>
    </details>
  )
}
