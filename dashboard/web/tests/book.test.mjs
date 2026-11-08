import assert from 'node:assert/strict'
import test from 'node:test'
import { bookStats, ladder } from '../src/lib/book.ts'

test('ladder accumulates from the best price outward and diffs against the previous second', () => {
  const rows = ladder([[100, 5], [99, 3], [98, 2]], [[100, 8], [99, 3]])
  assert.deepEqual(rows.map((r) => r.cumulative), [5, 8, 10])
  assert.deepEqual(rows.map((r) => r.change), [-3, 0, 2])
  assert.deepEqual(ladder([[100, 5]]).map((r) => r.change), [null])
})

test('stats use the best level for imbalance and the whole visible side for depth', () => {
  const s = bookStats({ t: 1, bids: [[100, 30], [99, 10]], asks: [[101, 10], [102, 50]] })
  assert.equal(s.mid, 100.5)
  assert.equal(s.spread, 1)
  assert.equal(s.imbalance, 0.5)
  assert.equal(s.bidTotal, 40)
  assert.equal(s.askTotal, 60)
  assert.equal(s.depthImbalance, -0.2)
})

test('a one-sided book has no mid, spread or best-level imbalance', () => {
  const s = bookStats({ t: 1, bids: [[100, 30]], asks: [] })
  assert.deepEqual([s.mid, s.spread, s.imbalance], [null, null, null])
  assert.equal(bookStats({ t: 1, bids: [], asks: [] }).depthImbalance, null)
})
