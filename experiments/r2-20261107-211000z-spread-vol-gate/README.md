# Spread-compensated volatility gate

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Padi142 / gpt-6-astra / medium. Parent: ../r2-20261107-202500z-hb5-vol-extension/README.md. Branch experiments/r2-spread-vol-gate.

## 1. Hypothesis
Lukas showed that withdrawing passive quotes above trailing 10 s volatility 1.5 removes adverse fills. His 345 configurations tested gate, cap, edge and flattening; our recovery hysteresis subsequently failed. New hypothesis: a wider spread can compensate higher volatility, so raise the gate threshold by a capped spread factor. Baseline exact strategies/hybrid_mm_hb5_r2vol.py. Success: +5% aggregate PnL, at least 3 paired fold wins, penalty <= baseline+500; otherwise archive. Budget 12 candidates, baseline and disabled control. No further tuning.
Default remote five expanding folds, fraction .375, Round 2 locked train [67,3600000000) us. Native engine; automatic HB25 prefix fits, existing label purge and feature contract unchanged. Reset accounts/book prefix reconstruction per fold. No check/test access; full tape historically exposed.

## 2. Mechanism
Unverified: effective volatility threshold = VG_TH * min(cap, 1 + weight * (spread-1)). Weights .25,.5,1; caps 1.5,2; thresholds 1.25,1.5. Current market-only spread available causally; no new labels. Orders, reservations and risk unchanged. Weight zero must reproduce baseline.

## 3. Results
All 14 remote evaluations completed (70 folds), native backend. Disabled control matches baseline on every fold and recorded metric. Baseline 97133; best extension 90187.0 (spread-00, parameters {'SPREAD_WEIGHT': 0.25, 'SPREAD_CAP': 1.5, 'VG_TH': 1.25}). All 12 extensions lose to baseline. Decision: archive, no promotion. A wider spread does not justify relaxing this volatility gate on the measured training windows. It may itself signal stress; that explanation remains a hypothesis.

Evidence: results.jsonl contains parameters, source SHA256, remote IDs, fold metrics and runtime; sources/ contains exact uploads; remote/ contains full API outcomes. Source committed at e789c5f before measurements. Attribution throughout Padi142 / gpt-6-astra / medium. No validation/test or organizer submission. Existing HB25 fit contract unchanged. Source parses; full disabled-control replay validates parity.
