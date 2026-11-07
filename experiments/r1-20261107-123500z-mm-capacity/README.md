# r1-20261107-123500z-mm-capacity — market maker using the full inventory budget

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Commits by Padi142 (Padias) with Co-Authored-By: Claude Opus 5.5; effort assumed.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T125429496274Z-0a0eb06d4931](../runs/20261107T125429496274Z-0a0eb06d4931/outcome.json) | r1-20261107-123500z-mm-capacity-C005 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T125429535155Z-4b20207f4133](../runs/20261107T125429535155Z-4b20207f4133/outcome.json) | r1-20261107-123500z-mm-capacity-C003 | — | 362e8208 / train | Dokončeno | 122225 | 306 | 0 |
| [20261107T125429712453Z-06074daafa96](../runs/20261107T125429712453Z-06074daafa96/outcome.json) | r1-20261107-123500z-mm-capacity-C004 | — | 362e8208 / train | Dokončeno | 178899 | 604 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round / author | r1-20261107-123500z-mm-capacity / Round 1 / Matyas + Claude agent |
| Branch | `experiments/r1-20261107-123500z-mm-capacity` (same commits as `feat/market-making-strategies`) |
| Status / decision | `completed` / `promote`, scoped to the `market_maker.py` defaults and Round 1 train development evidence. Not the team's lead candidate: C005 is stronger. |
| Created / updated | 2026-11-07 12:35 UTC / 2026-11-07 13:00 UTC |
| Parent | `strategies/market_maker.py` at `d0de030`, a passive touch quoter tuned on the old tape `dd4e00…`; those results do not carry over. Related campaign nodes, not taken over: T20 (skew), T21 (imbalance filter), R26 (refresh), R27 (size), R28 (cap). |
| Baseline / reference | C003: the same snapshot with its previous defaults. C005: the team's [`strategies/inventory_market_maker.py`](../../strategies/inventory_market_maker.py), unchanged ([audit](../r1-20261107-123100z-inventory-mm-audit/README.md)). |
| Code | [strategy.py](strategy.py) (SHA-256 `0f90883c…`, the measured snapshot) → [`strategies/market_maker.py`](../../strategies/market_maker.py) (`51e9e79d…`; differs only in defaults and docstring) |

## Exposure note (read first)

This experiment started before the team's Round 1 lock reached this checkout. It explored the tape under a **local** registration of the same hash, with train `[0, 6000 s)`, validation `[6000 s, 9000 s)` and test `[9000 s, end)`. Against the [team lock](../ROUND1_SPLITS.cs.md) that work touched:

- **Team train `[0, 7200 s)`:** about 100 market_maker configurations swept with `tools/compare.py` over `[0, 6000 s)`. Book and flow statistics were also computed over `[0, 6000 s)`.
- **Team validation `[7200, 9600 s)`, 75% of it:** six market_maker configurations (listed below) were scored over `[6000, 9000 s)` with `tools/compare.py`. Two runner runs (C001/C002 under r1) covered the same window. Their records are removed from the tree (they would misstate their window) and remain in history at `dbb527a`.
- **Team test `[9600 s, end)`:** never read, plotted or backtested.

The r1 hypothesis was written after the train sweeps, so it is post hoc. r2 restates it on the team train split only.

## 1. Hypothesis (r2)

**If market_maker quotes 95 lots with a second level, `soft_limit` 80 and `inventory_skew` 0.01 (C004), then its Round 1 train PnL is at least 1.3× that of its previous defaults (C003: 60 lots, 1 level, `soft_limit` 50, skew 0.05), with no penalty. Passive fills earn a roughly constant edge per lot, and the binding constraint is the worst-case inventory cap.**

- Prediction target: none. This is pure liquidity provision.
- Success criterion: C004 ≥ 1.3× C003 on train, breach penalty 0, and positive C004 PnL increments in at least 5 of the 6 twenty-minute train blocks. C005 is reported alongside and is not part of the criterion.
- Protocol: one runner run per candidate over the whole team train split (flat cold start, book rebuilt from the prefix, EOF drain). No validation or test runs in this report; the validation slot belongs to the campaign coordinator.

## 2. What works and how

- Flow: the touch is taken from market orders only. Fair = mid − `inventory_skew` × inventory. The bid is `min(floor(fair − 0.25), best_bid)` and the ask is symmetric, with one LIMIT order per side and level. A quote is cancelled and replaced when its target moves 1 tick.
- Risk: an order is sent only if inventory plus every open same-side order stays ≤ `hard_limit` 95, so the ±100 penalty is unreachable. A side stops quoting when |inventory| ≥ `soft_limit`.
- New flags, all off by default and kept for reuse: `levels`/`level_step`, `flatten_above`/`flatten_to` (IOC back towards flat), `shrink_imbalance`/`shrink_to`/`regrow` (shrink a threatened quote with modify instead of cancel). The constructor accepts keyword overrides of `MarketMakerParams` for runner candidates; the no-argument submission is unchanged.
- Limits: inventory sits at the cap (abs q95 = 95). The replayed tape never reacts to our quotes.

### Diagnostics on `[0, 6000 s)` (inventory_skew 0.02, 554k lots filled)

| Fill condition | Lots | Markout 1 s | Markout 5 s |
| --- | ---: | ---: | ---: |
| Book imbalance strongly against us (d·imb < −0.6) | 190,956 | +0.008 | +0.044 |
| Neutral (−0.2 … 0.2) | 86,063 | +0.248 | +0.259 |
| Strongly for us (> 0.6) | 94,813 | +0.479 | +0.393 |
| Spread 1 / spread 2 | 528,459 / 25,859 | +0.191 / +0.418 | +0.190 / +0.469 |

Markouts are entry markouts against the market-only mid, in ticks per lot, volume-weighted. Correlation with the next 0.5 s mid move: L1 imbalance 0.34, 1 s taker flow 0.20. The spread was 1 tick in 93% of one-second samples.

### Sweeps on `[0, 6000 s)` (tools/compare.py, not runner records)

| Variant | PnL | Note |
| --- | --- | --- |
| previous defaults | 101,339 | |
| `flow_skew` 0.05–0.5 | 72–79k | inventory pinned at the cap (T21/T22 territory) |
| `imbalance_weight` 0.5 / 1 | ±0.3k | no effect |
| `pull_imbalance` 0.6 | ~57k | losing queue priority costs more than the adverse fills it avoids |
| `shrink_imbalance` 0.4–0.8 | 15–63k | shrunk quotes never regrow |
| …with `regrow` | 67–91k | |
| `max_improve` 1 (improve a 2-tick spread) | −20k | |
| `requote_ticks` 2 / 3 (R26) | 92–100k / 47–66k | |
| `inventory_skew` 0 / 0.01 / 0.02 (T20) | 99–132k / 111–140k / 111–135k | depends on size |
| `hard_limit` 130/180 + IOC flatten at 100 (R28) | 26–76k | penalty 51–96k |
| `quote_size` 60 → 80 → 95, skew 0.02 (R27) | 111k → 125k → 135k | |
| **95, skew 0.01, levels 2, soft 80** | **147,964** | chosen |

### Pre-lock validation scoring on `[6000, 9000 s)`

| Config | PnL |
| --- | ---: |
| previous defaults | 52,776 |
| 60 / skew 0.02 | 59,369 |
| 80 / skew 0.02 / 2 levels | 69,593 |
| 95 / skew 0.01 / soft 80 | 77,810 |
| 95 / skew 0.02 / 2 levels | 77,714 |
| 95 / skew 0.01 / 2 levels / soft 80 | 80,605 |

## 3. Results (runner, team train `[8661, 7200000000)` µs)

All runs: dataset `362e8208…`, Python reference engine (no C compiler on this host, so the native build was not used), Python 3.13.18. Records: `../runs/<run-id>/`.

| Run | Candidate | PnL | Δ vs C003 | DD sampled | Penalty | Fills / volume | Final inv / abs q95 | 20-min blocks | Runtime |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- | ---: |
| [`…4b20207f4133`](../runs/20261107T125429535155Z-4b20207f4133/outcome.json) | C003 previous defaults | 122,225 | — | 306 | 0 | 11,156 / 593,253 | 11 / 56 | 19,569 · 19,295 · 20,821 · 21,170 · 20,499 · 20,871 | 59 s |
| [`…06074daafa96`](../runs/20261107T125429712453Z-06074daafa96/outcome.json) | **C004 new defaults** | **178,899** | +56,674 (1.46×) | 604 | 0 | 13,043 / 885,186 | 0 / 95 | 28,311 · 28,912 · 28,824 · 29,679 · 32,239 · 30,934 | 67 s |
| [`…0a0eb06d4931`](../runs/20261107T125429496274Z-0a0eb06d4931/outcome.json) | C005 InventoryMarketMaker | 245,851 | +123,626 | 899 | 0 | 17,800 / 1,571,277 | 49 / 100 | 39,934 · 36,907 · 42,619 · 40,783 · 40,757 · 44,851 | 51 s |

C005 reproduces the [team audit](../r1-20261107-123100z-inventory-mm-audit/README.md) C001 exactly (PnL and block increments), so the two engine and runner setups agree.

### Conclusion and decision

- Supported: C004 / C003 = 1.46 (criterion 1.3), penalty 0, 6 of 6 blocks positive. Validation also ranked these configurations the same way before the lock (80.6k vs 52.8k), but that evidence is exposed.
- Not supported as a team pick: C005 earns 37% more than C004 on the same split. Its larger order size (200 lots against a ±100 cap, three orders) and 1-tick improvement at spreads ≥ 3 fill about 1.8× the volume. On this tape volume matters more than edge per lot.
- Unknown: validation and test behaviour under the team protocol, and private data.
- Decision: `promote` the C004 values as `market_maker.py` defaults (already in the file; the promoted file reproduces C004 on train, 178,899). Recommend C005 as the lead for the validation cohort. If the coordinator spends validation slots on market_maker, note that 6 of the 12 already saw `[7200, 9000 s)`.
- Next: port into C005 the findings that held here: imbalance pulls and shrinks lose queue priority; skew hurts at large size; and add an extra price level.

### Run log

| UTC / commit | Attempt | Result |
| --- | --- | --- |
| 12:05–12:30 / `d0de030` | Sweeps and diagnostics on `[0, 6000 s)` | see tables above |
| 12:35–12:48 / `dbb527a` | r1 + C001/C002 runner runs on local train `[0, 6000 s)` and local validation `[6000, 9000 s)` | 101,339 / 147,964 and 52,776 / 80,605; records retired (superseded split) |
| 12:54 / `3e435ca` + r2 | C003/C004/C005 on team train | table above |
