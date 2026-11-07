import { useEffect, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Sheet, SheetContent, SheetHeader, SheetTitle } from '@/components/ui/sheet'
import { get, type Hypotheses, type Run } from '@/lib/api'
import { fmt, memberNames, shortName, tone } from '@/lib/format'

type Props = { dataset: string; runs: Run[]; selected: string[]; onSelect: (ids: string[]) => void }

export function ResearchView({ dataset, runs, selected, onSelect }: Props) {
  const [data, setData] = useState<Hypotheses | null>(null)
  const [report, setReport] = useState<{ id: string; markdown: string } | null>(null)
  useEffect(() => { get<Hypotheses>('hypotheses', { dataset }).then(setData).catch(() => setData({ hypotheses: [] })) }, [dataset])
  const byId = Object.fromEntries(runs.map((r) => [r.id, r]))
  const membersOf = (h: Hypotheses['hypotheses'][number]) =>
    memberNames(h.revisions.flatMap((r) => r.runs.flatMap((id) => byId[id] ?? [])))
  const open = (id: string) => get<{ markdown: string }>('report', { id }).then((r) => setReport({ id, markdown: r.markdown }))
    .catch((e) => setReport({ id, markdown: `_${e.message}_` }))

  return (
    <div className="grid gap-4 lg:grid-cols-2">
      {data?.hypotheses.map((h) => (
        <Card key={h.id} size="sm">
          <CardHeader className="flex flex-row items-start justify-between gap-2">
            <div className="min-w-0">
              <CardTitle className="truncate text-sm">{h.id}</CardTitle>
              <CardDescription>{h.revisions.length} revize · {h.revisions.reduce((a, r) => a + r.runs.length, 0)} běhů{membersOf(h) && ` · ${membersOf(h)}`}</CardDescription>
            </div>
            <div className="flex shrink-0 gap-1">
              <Button size="xs" variant="outline" onClick={() => onSelect(h.revisions.flatMap((r) => r.runs).filter((id) => byId[id]?.status === 'completed').slice(0, 8))}>Porovnat</Button>
              <Button size="xs" variant="ghost" onClick={() => open(h.id)}>Report</Button>
            </div>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 text-sm">
            {h.revisions.map((rev) => (
              <div key={rev.revision}>
                <div><span className="text-muted-foreground">r{rev.revision}</span> · {rev.claim}</div>
                <div className="mt-1 flex flex-wrap gap-1.5">
                  {rev.runs.map((id) => byId[id] && (
                    <button key={id} onClick={() => onSelect(selected.includes(id) ? selected.filter((x) => x !== id) : [...selected, id].slice(-8))}
                      className={`rounded-md border px-2 py-0.5 text-xs tabular-nums ${selected.includes(id) ? 'border-primary bg-primary/10' : 'hover:bg-muted'}`}>
                      {shortName(byId[id].candidate)} <span className={tone(byId[id].metrics?.pnl)}>{fmt(byId[id].metrics?.pnl ?? null, { compact: true })}</span>
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </CardContent>
        </Card>
      ))}
      {data && !data.hypotheses.length && <p className="text-muted-foreground text-sm">Pro tento dataset nejsou registrované hypotézy s běhy.</p>}
      <Sheet open={!!report} onOpenChange={(o) => !o && setReport(null)}>
        <SheetContent className="w-full overflow-y-auto sm:max-w-3xl">
          <SheetHeader><SheetTitle>{report?.id}</SheetTitle></SheetHeader>
          <article className="prose-sm px-4 pb-8 text-sm leading-relaxed [&_code]:bg-muted [&_code]:rounded [&_code]:px-1 [&_h1]:mt-4 [&_h1]:text-lg [&_h1]:font-semibold [&_h2]:mt-4 [&_h2]:font-semibold [&_h3]:mt-3 [&_h3]:font-medium [&_li]:ml-4 [&_li]:list-disc [&_p]:my-2 [&_table]:my-3 [&_table]:block [&_table]:overflow-x-auto [&_td]:border [&_td]:px-2 [&_td]:py-1 [&_th]:border [&_th]:px-2 [&_th]:py-1">
            {/* Reports are untrusted text: no raw HTML, no images, no links. */}
            <ReactMarkdown remarkPlugins={[remarkGfm]} skipHtml components={{ img: ({ alt }) => <span>{alt}</span>, a: ({ children }) => <span className="underline decoration-dotted">{children}</span> }}>
              {report?.markdown ?? ''}
            </ReactMarkdown>
          </article>
        </SheetContent>
      </Sheet>
    </div>
  )
}
