import type { Run } from '@/lib/api'
import { fmt, tone } from '@/lib/format'
import { WHOLE_MISSING } from '@/lib/scope'
import { cn } from '@/lib/utils'

type Props = { value: number | null | undefined; signed?: boolean; compact?: boolean; className?: string; title?: string }

/** A right-aligned PnL number coloured by sign. */
export function Pnl({ value, signed, compact, className, title }: Props) {
  return <span title={title} className={cn('tabular-nums', tone(value), className)}>{fmt(value, { signed, compact })}</span>
}

/** Whole-tape PnL from the saved audit, or an explicit "not saved" marker; never a split substitute. */
export function WholePnl({ run, signed, compact, className }: { run: Pick<Run, 'whole_dataset'> } & Omit<Props, 'value' | 'title'>) {
  if (!run.whole_dataset) return <span title={WHOLE_MISSING} className={cn('text-muted-foreground/70 text-xs', className)}>neuloženo</span>
  return <Pnl value={run.whole_dataset.pnl} signed={signed} compact={compact} className={className} title={`Audit celé pásky · ${run.whole_dataset.source}`} />
}
