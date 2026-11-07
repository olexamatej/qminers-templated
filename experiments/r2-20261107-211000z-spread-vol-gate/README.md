# Spread-compensated volatility gate

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Padi142 / gpt-6-astra / medium. Parent: ../r2-20261107-202500z-hb5-vol-extension/README.md. Branch experiments/r2-spread-vol-gate.

## 1. Hypothesis
Lukas showed that withdrawing passive quotes above trailing 10 s volatility 1.5 removes adverse fills. His 345 configurations tested gate, cap, edge and flattening; our recovery hysteresis subsequently failed. New hypothesis: a wider spread can compensate higher volatility, so raise the gate threshold by a capped spread factor. Baseline exact strategies/hybrid_mm_hb5_r2vol.py. Success: +5% aggregate PnL, at least 3 paired fold wins, penalty <= baseline+500; otherwise archive. Budget 12 candidates, baseline and disabled control. No further tuning.
Default remote five expanding folds, fraction .375, Round 2 locked train [67,3600000000) us. Native engine; automatic HB25 prefix fits, existing label purge and feature contract unchanged. Reset accounts/book prefix reconstruction per fold. No check/test access; full tape historically exposed.

## 2. Mechanism
Unverified: effective volatility threshold = VG_TH * min(cap, 1 + weight * (spread-1)). Weights .25,.5,1; caps 1.5,2; thresholds 1.25,1.5. Current market-only spread available causally; no new labels. Orders, reservations and risk unchanged. Weight zero must reproduce baseline.

## 3. Results
Not run. Exact sources and remote outcomes will be retained. No submission authorization.
