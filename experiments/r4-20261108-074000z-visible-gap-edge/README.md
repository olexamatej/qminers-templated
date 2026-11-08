# R4 observable ID-gap bursts and executable jump liquidity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Model: gpt-6-astra. Reasoning effort: xhigh.
Started 2026-11-08 07:40 UTC. Local research; no Arena submission.

The user explicitly confirmed that the whole public R4 tape (0–6000 s) is the
training dataset. All full-tape scores below are development results. R3 remains
subject to its existing split restrictions in this session.

## Hypothesis, before measurement

The existing B strategy earns 1,228,398.69 on R4. An observable burst of missing
market order IDs may expose a jump before the existing spread-closure rider.
Visible new quotes or the existing forecast may identify its direction while
stale liquidity remains available. This differs from oversizing ordinary large
forecasts, whose entry depth and penalty economics already failed.

The earlier hidden-insert study used invisible tape-row timestamps in its burst
statistics. Those timestamps are unavailable to the strategy. Here every gap is
dated at the callback that first reveals a higher ID, counting visible orders and
public trade IDs. No raw event operation, lifespan, hidden price or future ID is a
strategy feature.

Baseline: byte-identical copy of `sprint/r4/q/strat/B-t1000.py`.
Native engine, 5 ms action latency, public depth 20, inventory limits 100/1000,
penalty 10,000/s. Instrumentation must reproduce the recorded B PnL exactly.

## Gates and verification

Screen missing-ID counts 2, 3, 4 over the preceding 20 ms, with a 300 ms episode
cooldown. Direction candidates are fixed in advance: existing total forecast,
new visible quote side at the inside touch, and the direction of inventory.
Measure direction, executable entry after 5 ms, spread/depth costs and overlap
with B's existing rides. A raw hidden-insert label is diagnostic only.

Only implement an additional trigger if there are at least five causal episodes,
positive depth-adjusted incremental economics, and meaningful headroom toward
the missing 271,601.31. Any implementation uses a disabled flag reproducing B,
full R4 parity and paired 60 s PnL blocks (t >= 2 for a demonstrated gain),
concentration and penalty checks. No parameter grid after an inconclusive result.

Verification choice: public-observation causality / false or late jump alarms and
oversize penalty / replay parity, episode-level depth accounting, targeted
observation examples, and full simulator ablation / actual net incremental PnL.

## Results

**Archive. No trading variant implemented: the pre-registered episode/depth gate
failed.** The native recorder reproduced every field of B's `result.json`,
including PnL 1,228,398.69, 7,288 fills and penalty 13,648.31. It recorded 2,032
gap callbacks on B's actual feed. Source data SHA-256:
`61c0b6d149e5e50806f1b09ba17fa69ac3e5d8d2cf884d6f11ce17b833af8a56`.

| Missing IDs / 20 ms | Episodes with valid book | New episodes outside an active B ride | Complete-exit depth proxy, forecast direction |
| --- | ---: | ---: | ---: |
| >=2 | 119 | 115 | -248,057 across 97 complete exits; 18 incomplete |
| >=3 | 14 | 13 | -11,814 across 9 complete exits; 4 incomplete |
| >=4 | 2 | 2 | +8,873 across 2 complete exits |

These are **not simulated strategy PnLs**. The proxy sweeps the actual baseline
book after 5 ms, using the original touch +/-2 ticks for entry and visible depth
for exit 150 ms later, less 1,500 as an isolated-oversize penalty budget. It omits
the changed strategy's own impact. Unfilled exit residuals are unpriced, never
valued at zero; partial-row totals do not establish the total policy return.
The assumption that the extra position is already above the safe band can
overcharge small fills if the actual starting inventory is opposite. More
importantly, baseline profits around later B rides are not subtracted: this is
an opportunity screen, not an incremental-PnL claim.

The >=4 events are 464.974100 s (6 executable lots, -1,380 proxy) and
2170.880216 s (161 lots, +10,253). B already enters its ordinary ride at
2170.885724 s, only 5.508 ms later. There are fewer than the required five
episodes and no evidence of the missing 271,601 gain.

The earlier raw-tape count of missing inserts is not the live alarm. It places
unobservable inserts at their true CSV time, and a market-only replay also has
a different book from B after B consumes liquidity. At 1394, 1740 and 2689 s,
B is already riding; the apparent hidden-ID opportunity is not an additional
trade for this strategy. At 5245 s only two missing IDs were observable with a
valid book in this record. Public trade IDs and newly visible IDs must be
counted before declaring a gap.

Two secondary execution checks also rejected easy liquidity fixes:

- All 15 original B entry IOCs obtained at least some fill. None was a wholly
  rejected entry. Filled amounts ranged 3–1,100 lots; most genuine jump books
  contained no additional levels between 2 and 19 ticks from the touch.
- Posting the unfilled entry as a resting LIMIT until confirmation/90 ms would
  find eligible opposite-side incoming volume in only two of those 15 windows:
  100 lots in a flat/false episode and 1,474 in the wrong-direction 2942 s jump.
  The latter has severe adverse selection. This raw-tape counterfactual is a
  diagnostic, not an implemented strategy or an exact simulator result.

Verification: four stdlib tests passed, including 500 fixed-seed depth sweeps
against an independent per-lot oracle, price translation, empty books, partial
fills, direction filtering and exact cooldown boundary. The `verify-properties`
skill selected those value relationships. Native recording itself passed the
full B parity control. No R3 data was newly replayed by this study.

Reproduce from repository root (use a writable UV_CACHE_DIR if needed):

```bash
uv run python experiments/r4-20261108-074000z-visible-gap-edge/record.py data/round4.csv /tmp/r4-visible-gap.pkl
uv run python experiments/r4-20261108-074000z-visible-gap-edge/screen.py /tmp/r4-visible-gap.pkl experiments/r4-20261108-074000z-visible-gap-edge/screen.json
uv run python -m unittest discover -s experiments/r4-20261108-074000z-visible-gap-edge -p 'test_*.py' -v
```

The large pickle is scratch evidence in `/tmp`; the source, result receipt,
compact gap observations and screen are retained here. This research-local
test suite is run by the command above; it is not added to the project CI.
