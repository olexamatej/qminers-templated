# r2-20261107-212500z-fill-pause — Pause a side after an adverse own passive fill

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-212500z-fill-pause / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-212500z-fill-pause` |
| Created | 2026-11-07 21:25 UTC |
| Parents | [hb5-vol-extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (baseline); [shock-guard](../r2-20261107-201000z-shock-guard/README.md) (market-level pause after jumps, best remote 111129, on its branch until merged); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) with EDGE2 1.0: remote runner walk-forward 103573 (29510 / 24763 / 13214 / 17586 / 18500) |
| Experimental code | `experiments/r2-20261107-212500z-fill-pause/strategy_r2vol.py` on the experiment branch |
| Decision | pending |

## 1. Hypothesis

Passive fills in Round 2 are adversely selected when the price keeps moving through our level. The shock guard showed that pausing passive quotes after a market-wide jump adds about 7.6k on the remote walk-forward. **If**, after one of our own passive fills, the same side is paused for FP_COOL when the touch moves against the fill by at least FP_TICKS within FP_WIN (or immediately when the fill emptied our level, i.e. the level was swept), **then** remote walk-forward PnL improves over the EDGE2 1.0 reference, because the next fill on that side during a one-directional run is avoided while the opposite (inventory-reducing) side keeps quoting.

- Success criterion: remote walk-forward above 103573 with ≥ 4/5 folds above the reference folds and penalty ≤ 2400; neighbours of the selected setting must also beat the reference.
- Protocol: remote runner (`experiment.py run`, 5 expanding folds inside Round 2 train, HB25 refit per fold), all-off parity 97133. ≤ 80 configurations, all recorded. Validation and test not opened.

## 2. Mechanism

Proposed, not yet verified.

## 3. Results

not run

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:25 | Padias / claude-opus-5-5 / high | Registration | not run |
