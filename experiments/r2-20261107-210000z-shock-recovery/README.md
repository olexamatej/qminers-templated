# Shock recovery hysteresis

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Padi142; model: gpt-6-astra; reasoning effort: medium.
Branch: experiments/r2-shock-recovery. Parent: ../r2-20261107-202500z-hb5-vol-extension/README.md.

## 1. Hypothesis
A volatility gate with a lower reopening threshold and a sustained calm interval will avoid premature re-entry during clustered shocks, improving the submitted R2 volatility-gated HB5. No matching recovery-hysteresis report found in existing Round 2 reports. Baseline: strategies/hybrid_mm_hb5_r2vol.py at f522b2d. Also measure HB5.
Success: aggregate PnL exceeds baseline, at least four paired fold wins, penalty no more than baseline + 500. Fixed budget: 64 combinations of reopening ratios [0.4,0.6,0.8,1.0], calm dwell [0,0.25,1,3] seconds, and entry thresholds [1.25,1.5,1.75,2.0], plus two baselines and disabled-overlay parity control. No adaptive follow-up tuning.
Protocol: remote experiment.py default five expanding folds, initial train fraction .375, Round 2 locked train only [67,3600000000) us, native backend. Existing HB25 fit adapter refits within each fold; preserve its feature/label/embargo records. Accounts reset and book reconstructs each fold. No validation/test access; all public data already exposed historically.

## 2. Mechanism
Proposed, unverified: trigger on existing realized volatility; latch until volatility stays below entry threshold times reopening ratio continuously for dwell time. No future information or new forecast fitting. Existing execution, outstanding-order accounting, and limits unchanged. Disabled overlay must reproduce baseline exactly. All generated sources and full HTTP result records retained.

## 3. Results
Not run. Decision pending.
