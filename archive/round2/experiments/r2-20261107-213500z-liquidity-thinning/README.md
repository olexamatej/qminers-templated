# r2-20261107-213500z-liquidity-thinning — Top-of-book liquidity thinning as a leading jump indicator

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
| ID / round | r2-20261107-213500z-liquidity-thinning / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-213500z-liquidity-thinning` |
| Created | 2026-11-07 21:35 UTC |
| Parents | [hb5-vol-extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (baseline); shock-guard (`experiments/r2-20261107-201000z-shock-guard` branch, remote 111129); sweep-follow and deep-book-target (archived on their branches) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) with EDGE2 1.0: remote runner walk-forward 103573 (29510 / 24763 / 13214 / 17586 / 18500) |
| Experimental code | `experiments/r2-20261107-213500z-liquidity-thinning/strategy_r2vol.py` on the experiment branch |
| Decision | pending |

## 1. Hypothesis

Price jumps in a FIFO book happen when the touch queue is consumed or cancelled. A rapid drop of the best-level size (or of the size within 2-3 ticks) relative to its recent level signals liquidity withdrawal before the jump. The deep-book experiment found slow depth imbalance too weak, but this is a fast, one-sided thinning signal. **If** the passive quote on the thinning side (or both sides) is pulled while that side's near-touch size has fallen below a fraction of its trailing average, **then** remote walk-forward PnL improves over the EDGE2 1.0 reference.

- Success criterion: remote walk-forward above 103573, ≥ 4/5 folds above the reference folds, penalty ≤ 2400, neighbours also above the reference.
- Protocol: remote runner (`experiment.py run`, 5 expanding folds inside Round 2 train, HB25 refit per fold), all-off parity 97133; ≤ 80 configurations, all recorded. Validation and test not opened.

## 2. Mechanism

Proposed, not yet verified.

## 3. Results

not run

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:35 | Padias / claude-opus-5-5 / high | Registration | not run |
