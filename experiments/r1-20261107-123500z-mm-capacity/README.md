# r1-20261107-123500z-mm-capacity — market maker using the full inventory budget

| Field | Value |
| --- | --- |
| ID / round / author | r1-20261107-123500z-mm-capacity / Round 1 / Claude (agent) for Matyas |
| Branch | `feat/market-making-strategies` (not the standard `experiments/<id>` branch; see Limits) |
| Status / decision | `completed` / `promote` |
| Created / updated | 2026-11-07 12:35 UTC / 2026-11-07 12:50 UTC |
| Parent | `strategies/market_maker.py` at `d0de030` (passive quoter tuned earlier on the replaced sample tape `dd4e00…`) |
| Baseline | C001: the same file with its committed defaults (quote_size 60, inventory_skew 0.05, levels 1, soft_limit 50) |
| Code | [strategy.py](strategy.py) (SHA-256 `0f90883c…`, measured snapshot); promoted to [`strategies/market_maker.py`](../../strategies/market_maker.py) with these values as defaults |

## 1. Hypothesis

**Post-hoc, not pre-registered.** The claim below was formed from train-split sweeps and recorded before the runner measured validation. But six configurations had already been scored on validation with `tools/compare.py`, so validation is not a clean holdout for this claim. The test split `[9000 s, end)` has not been opened.

- Claim: quoting `quote_size` 95 with a second level, `soft_limit` 80 and `inventory_skew` 0.01 raises market_maker PnL on Round 1 validation versus C001, with zero breach penalty.
- Mechanism: on Round 1 the spread is 1 tick 93% of the time. The maker joins the touch and earns about 0.2 ticks per lot 1 s after a fill, whatever the book imbalance, so PnL scales with filled volume. The binding limit is the worst-case inventory cap: position plus all open same-side orders ≤ `hard_limit` 95.
- Success criterion: validation PnL ≥ 1.3× C001, penalty 0, and train and validation PnL per second within 25% of each other.
- Data: [locked dataset `362e82…`](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json), registered with its splits before any strategy run on this tape: train `[0, 6000 s)`, validation `[6000 s, 9000 s)`, test `[9000 s, end)` uninspected. Each run starts flat after the engine replays the earlier book history.

## 2. What works and how

- Flow: the touch is computed from market orders only. Fair = mid − `inventory_skew` × inventory. A bid is placed at `min(floor(fair − 0.25), best_bid)` and an ask symmetrically, with one LIMIT order per side and level. A quote is cancelled and replaced when its target moves 1 tick.
- Risk: an order is sent only if inventory + every open same-side order stays ≤ 95, so the ±100 penalty is unreachable. A side stops quoting once |inventory| ≥ `soft_limit`.
- Reusable flags, all off by default: `flow_skew`, `imbalance_weight`, `pull_imbalance`, `shrink_imbalance`/`shrink_to`/`regrow` (shrink a threatened quote with modify instead of cancelling), and `flatten_above`/`flatten_to` (IOC back towards flat).
- Fails or limits: PnL relies on passive fills in a tape that never reacts to our quotes. Inventory sits at the cap 5% of the time (q95 = 95), so a strong trend in private data costs up to about 95 lots × the move.

### Train-split diagnostics (market_maker, inventory_skew 0.02, 554k lots filled)

| Fill condition | Lots | Markout 1 s | Markout 5 s |
| --- | ---: | ---: | ---: |
| Book imbalance strongly against us (d·imb < −0.6) | 190,956 | +0.008 | +0.044 |
| Neutral (−0.2 … 0.2) | 86,063 | +0.248 | +0.259 |
| Strongly for us (> 0.6) | 94,813 | +0.479 | +0.393 |
| Spread 1 / spread 2 | 528,459 / 25,859 | +0.191 / +0.418 | +0.190 / +0.469 |

Markouts are in ticks per lot, volume-weighted. Signal correlation with the 0.5 s mid move: L1 imbalance 0.34, 1 s taker flow 0.20.

### Train sweeps (tools/compare.py, `--end 6000`, PnL)

| Variant | Result | Note |
| --- | --- | --- |
| C001 defaults | 101,339 | baseline |
| `flow_skew` 0.05–0.5 | 72–79k | inventory pinned at 95 |
| `imbalance_weight` 0.5 / 1 | ±0.3k | no effect |
| `pull_imbalance` 0.6 | ~57k | losing queue priority costs more than the adverse fills it avoids |
| `shrink_imbalance` 0.4–0.8 (modify) | 15–63k | shrunk quotes never regrow |
| …with `regrow` | 67–91k | |
| `max_improve` 1 | −20k | |
| `requote_ticks` 2 / 3 | 92–100k / 47–66k | |
| `inventory_skew` 0 | 99–132k | lower PnL/se |
| `hard_limit` 130/180 + flatten at 100 | 26–76k | penalty 51–96k |
| `quote_size` 60→80→95 (skew 0.02) | 111k → 125k → 135k | |
| **95, skew 0.01, levels 2, soft 80 (C002)** | **147,964** | best |

## 3. Results

| Split | Run (baseline / candidate) | PnL C001 | PnL C002 | Δ | Penalty | Fills / volume C002 | abs q95 C002 | Runtime s |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| train | [fa17a00f](../runs/20261107T123532303543Z-fa17a00f76e7/outcome.json) / [e69bccc4](../runs/20261107T123532308723Z-e69bccc4fdee/outcome.json) | 101,339 | 147,964 | +46,625 | 0 / 0 | 10,865 / 735,588 | 95 | 50 / 55 |
| validation | [8130af08](../runs/20261107T124621626162Z-8130af08351b/outcome.json) / [a70c3424](../runs/20261107T124708104063Z-a70c34242a62/outcome.json) | 52,776 | 80,605 | +27,829 | 0 / 0 | 5,444 / 373,684 | 95 | 41 / 43 |

Validation-split scores from `tools/compare.py` before registration (from the 12-config team budget, 6 used):

| Config | PnL |
| --- | ---: |
| C001 | 52,776 |
| 60 / 0.02 | 59,369 |
| 80 / 0.02 / 2 levels | 69,593 |
| 95 / 0.01 / soft 80 | 77,810 |
| 95 / 0.02 / 2 levels | 77,714 |
| C002 | 80,605 |

The train ranking held on validation.

### Conclusion

- Supported: C002 / C001 = 1.53 on validation (criterion 1.3), no penalty. PnL per second was 24.7 on train and 26.9 on validation (within 9%).
- Unknown: performance on unseen data. Validation is partly exposed, and the test block is untouched and left for the team's single `experiment.py final`. Also unknown is how much of the passive fill volume survives a market that reacts to our quotes.
- Decision: `promote`. `strategies/market_maker.py` now has C002's values as defaults. Its file differs from the snapshot only in the defaults and docstring; re-run on validation with `tools/compare.py`, it gives the same PnL (80,605).
- Limits: the work was done on `feat/market-making-strategies`, not a separate `experiments/<id>` branch, and is not yet merged into `main`.
- Next: open test once for C002 with `experiment.py final` if the team agrees, then try other ways to free inventory capacity faster, such as size skew instead of price skew.
