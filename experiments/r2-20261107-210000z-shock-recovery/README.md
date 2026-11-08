# Shock recovery hysteresis

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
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
Completed 67 remote evaluations (335 folds), all native and successful. Baseline 97133; original HB5 9994.64; disabled control 97133 with exact fold parity. Best recovery-53: 97282 (+149, +0.153%), penalty 250 (same as baseline), one improved fold and four ties. Parameters: reopening ratio 1.0, calm dwell 250000 us, entry threshold 1.5. Best folds: 29014, 25885, 13601, 13240, 15542. This is a dwell-only result; a distinct lower reopening threshold did not beat baseline.

Decision: archive. Predeclared four-fold improvement criterion failed. Longer withdrawal plausibly sacrifices useful calm-market participation; this explanation is a hypothesis. No promotion or organizer submission. No validation/test runs. Two focused latch tests pass; disabled full remote evaluation establishes parity. All attempted parameter sets, hashes, runtime, penalties, fills, volume and inventory are retained in [results.jsonl](results.jsonl), exact uploads in sources/, full API responses in remote/. Native backend is recorded in every remote outcome. Remote request/fit artifacts remain on the service, not exposed by this result endpoint.

Attribution for all 67 runs: Padi142 / gpt-6-astra / medium. Source committed before measurement at 095b980. User subsequently flagged a newer Lukas result around 250k: not found in origin/main f522b2d; remote status lookup timed out. Do not claim this sweep establishes superiority to that run.

Lookup update: remote status succeeded (523 jobs). No listed completed result reaches 250k; latest LufyCZ frozen_hb5_r2vol is 97133 on five folds. Existing full-tape report records 232308.75, which is a different evaluation. Exact 250k run remains unidentified.
