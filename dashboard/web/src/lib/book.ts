export type Level = [price: number, quantity: number]
export type Snapshot = { t: number; bids: Level[]; asks: Level[] }
export type Row = { price: number; quantity: number; cumulative: number; change: number | null }

/**
 * One side of the book as ladder rows, best price first. `change` is the quantity difference at the
 * same price against `previous` (null without a previous snapshot); a price new to the visible window counts from zero.
 */
export function ladder(levels: Level[], previous?: Level[]): Row[] {
  const before = previous && new Map(previous)
  let cumulative = 0
  return levels.map(([price, quantity]) => {
    cumulative += quantity
    return { price, quantity, cumulative, change: before ? quantity - (before.get(price) ?? 0) : null }
  })
}

const sum = (levels: Level[]) => levels.reduce((total, [, quantity]) => total + quantity, 0)

/** Headline numbers of a snapshot; any figure that needs an empty side is null. */
export function bookStats({ bids, asks }: Snapshot) {
  const bid = bids[0], ask = asks[0]
  const bidTotal = sum(bids), askTotal = sum(asks)
  const imbalance = (a: number, b: number) => (a + b ? (a - b) / (a + b) : null)
  return {
    mid: bid && ask ? (bid[0] + ask[0]) / 2 : null,
    spread: bid && ask ? ask[0] - bid[0] : null,
    imbalance: bid && ask ? imbalance(bid[1], ask[1]) : null,
    bidTotal, askTotal, depthImbalance: imbalance(bidTotal, askTotal),
  }
}
