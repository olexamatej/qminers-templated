export type Segment = { name: string; start_us: number; end_us: number; locked: boolean; exposure?: string }
export type Dataset = {
  id: string; name: string; label: string; provenance: string; first_us: number; segments: Segment[]
  market: { status: string; end_us: number | null; points: number; digest: string }
}
export type State = { datasets: Dataset[]; errors: string[]; definitions: Record<string, string>; metrics: string[]; eof: string }
export type Metrics = Record<string, number | null>
export type Credit = { member: string; model: string; reasoning_effort: string; estimated: boolean }
/** `credited` is the original author when someone else ran the measurement. */
export type Author = Credit & { credited: Credit | null }
export type Run = {
  author: Author | null
  id: string; name: string; candidate: string; experiment: string; revision: string; claim: string
  split: string; status: string; created: string | null; params: Record<string, unknown>; strategy: string
  metrics: Metrics; whole_dataset: { pnl: number; source: string } | null
  note: { conclusion: string; text: string } | null; warnings: string[]; error: string
  curve: string | null
}
export type BlockRun = { pnl: number; fills: number; net: number; inventory: number }
export type Block = {
  start_us: number; end_us: number; samples?: number; mid_open?: number | null; mid_close?: number | null
  ret?: number | null; high?: number | null; low?: number | null; vol?: number | null; spread?: number | null
  imbalance?: number | null; depth?: number | null; flow?: number; volume?: number; trades?: number; ofi?: number
  momentum?: number | null; z?: number | null; stress?: 'up' | 'down' | null; runs?: Record<string, BlockRun>
}
export type RunSummary = {
  corr_ret: number | null; beta_ret: number | null; corr_flow: number | null; positive_blocks: number
  negative_blocks: number; stress_pnl: number | null; worst_block: number | null; worst_pnl: number | null
}
export type FoldCurve = { fold: number; validation: [number, number]; status: string; integrity: string; t: number[]; pnl: number[] }
export type Curve = { status: string; t?: number[]; pnl?: number[]; inventory?: number[]; folds?: FoldCurve[] }
export type Series = {
  interval: [number, number]; block: number
  market: { status: string; t: number[]; mid: (number | null)[]; bid: (number | null)[]; ask: (number | null)[]
    spread: (number | null)[]; imbalance: (number | null)[]; signed_volume: (number | null)[]; volume: (number | null)[]; ofi: (number | null)[] }
  runs: Record<string, Curve>; blocks: Block[]; summary: Record<string, RunSummary>
}
export type Check = { name: string; candidate: unknown; baseline: unknown; status: string }
export type CompareRow = Run & { comparison: { level: string; delta: number | null; checks: Check[] } | null }
export type Comparison = { runs: CompareRow[]; params: { name: string; values: unknown[]; differs: boolean }[] }
export type Fill = { t: number; side: 'B' | 'A'; price: number; quantity: number }
export type Detail = Run & {
  notes: { conclusion: string; text: string; created_utc: string }[]
  hypothesis: Record<string, unknown>; segment: Segment; environment: Record<string, unknown>; git: Record<string, unknown>
  outcome: Record<string, unknown>; log_paths: string[]; log_status: string
}
export type Hypotheses = { hypotheses: { id: string; revisions: { revision: number; claim: string; reason: string; runs: string[] }[] }[] }

export type Transfer = {
  experiment: string; dataset: string; rows: number; duration_seconds: number; report: string; errors: string[]
  runs: {
    id: string; strategy: string; metrics: { pnl: number; breach_penalty: number; drawdown_sampled: number; fills: number; traded_volume: number; inventory: number }
    runtime_seconds: number; finished_utc: string; author: { member: string; model: string; reasoning_effort: string }
    strategy_sha256: string; execution_config: Record<string, number>; curve: [number, number, number][]; source: string
  }[]
  folds: { strategy: string; run: string; pnl: number; penalty: number; pnl_by_fold: number[] }[]
}

export async function get<T>(path: string, params: Record<string, string | number | undefined> = {}): Promise<T> {
  const query = new URLSearchParams()
  for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== '') query.set(k, String(v))
  const response = await fetch(`/api/${path}?${query}`)
  const body = await response.json().catch(() => ({ error: response.statusText }))
  if (!response.ok) throw new Error(body.error ?? response.statusText)
  return body as T
}
