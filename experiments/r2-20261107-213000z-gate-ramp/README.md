# r2-20261107-213000z-gate-ramp — Gradual re-entry after the volatility gate releases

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
| ID / round | r2-20261107-213000z-gate-ramp / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-213000z-gate-ramp` |
| Created | 2026-11-07 21:30 UTC |
| Parents | [hb5-vol-extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (baseline and its VG_HOLD sweep) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) with EDGE2 1.0: remote runner walk-forward 103573 (29510 / 24763 / 13214 / 17586 / 18500) |
| Experimental code | `experiments/r2-20261107-213000z-gate-ramp/strategy_r2vol.py` on the experiment branch |
| Decision | pending |

## 1. Hypothesis

The volatility-gated HB5 pulls all passive quotes while 10 s realized volatility exceeds 1.5 ticks/√s and returns to full quoting (cap 100) the moment it drops below. Volatility clusters, so the minutes right after an episode are riskier than calm time. **If**, after the gate releases, the per-side inventory cap ramps back from RAMP_CAP0 to MAX_POS over RAMP_US (and/or the release uses a lower threshold than activation, i.e. hysteresis), **then** remote walk-forward PnL improves over the EDGE2 1.0 reference, because fewer passive fills are taken right before the volatility returns, while calm-period quoting is unchanged.

- Success criterion: remote walk-forward above 103573, ≥ 4/5 folds above the reference folds, penalty ≤ 2400, neighbours also above the reference.
- Protocol: remote runner (`experiment.py run`, 5 expanding folds inside Round 2 train, HB25 refit per fold), all-off parity 97133; ≤ 80 configurations, all recorded. Validation and test not opened. The parent already swept VG_HOLD (fixed hold after the last trigger); this tests a gradual ramp and threshold hysteresis instead.

## 2. Mechanism

Proposed, not yet verified.

## 3. Results

not run

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:30 | Padias / claude-opus-5-5 / high | Registration | not run |
