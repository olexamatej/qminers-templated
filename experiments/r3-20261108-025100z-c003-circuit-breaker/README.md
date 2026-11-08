# r3-20261108-025100z-c003-circuit-breaker

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## Hypothesis
On C003 independently, raw market spread >=3 or callback mid jump >=10 ticks triggers a 3-second cooldown. Cancel ordinary passive orders; block new passive entries and permit only inventory-reducing IOC quantities during cooldown. Empty market side also triggers cooldown. Preserve emergency unwind.

Parent: current strategies/hybrid_mm_r3_regime_fv.py, SHA256 f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d.
Member olexamatej / gpt-6.1-sol / medium (session attribution detector).

## Protocol and budget fixed before measurement
Remote HTTP runner, Round 3 dataset 1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15; five expanding train folds, initial fraction .375, default remote automatic fitting identically for parent and variants. Inspect actual worker requests before claiming comparison. Prefix-reconstructed market, cold accounts each fold; inherited feature and label contracts/embargo. User explicitly requests remote eval under runner guide, which also performs exposed full-tape diagnostic with uploaded weights; this is not independent holdout evidence. No organizer submission.

Budget: fresh C003 baseline, augmented OFF parity, strict inventory ON, independent circuit ON (four remote jobs total); no grid or combinations. Inventory first, circuit second. Success: >=2% net WF gain, >=3/5 paired wins, penalty and maximum sampled fold drawdown no higher than matched baseline. OFF must reproduce parent metrics and curves when available. Engineering safety and risk/PnL tradeoffs reported separately; no automatic promotion.

## Mechanism
On C003 independently, raw market spread >=3 or callback mid jump >=10 ticks triggers a 3-second cooldown. Cancel ordinary passive orders; block new passive entries and permit only inventory-reducing IOC quantities during cooldown. Empty market side also triggers cooldown. Preserve emergency unwind.
Flags remain optional; accepted results only may change active recommendation.

## Results
Completed; see remote results below.

## Remote results

Decision: archive enabled policy for promotion; retain as opt-in flag disabled by default in C003.

| Policy | WF PnL | Delta | Wins | Penalty | Max sampled fold DD | Full tape PnL |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 194339.53 | +0.00 | 0/5 | 410.47 | 9421.00 | 546432.76 |
| off | 194339.53 | +0.00 | 0/5 | 410.47 | 9421.00 | 546432.76 |
| circuit | 10457.53 | -183882.00 | 0/5 | 310.47 | 9315.00 | 148750.76 |

Paired fold deltas: [-25408.0, -26792.0, -71067.0, -18311.0, -42304.0]. Predeclared screen pass: False.

Eight focused tests pass (pending cancels, side symmetry, duplicate IOC, passive reservation, reduce-only circuit quantities, expiration and public spread/jump/empty-side triggers). OFF matches baseline economic metrics, all five PnL curve hashes, fold metrics and full-tape metrics. Native backend is recorded in every completed response.

Remote automatic HB25 fold refitting makes baseline WF 194339.53, rather than historical fixed-fit 217012. Uploaded FV weights remain inherited; full tape uses all uploaded weights unchanged. Same fold validation intervals, execution config and dataset were checked; embargo/default fit details follow runner implementation. Full tape is exposed diagnostic evidence, not independent holdout. No Arena submission.

Raw HTTP responses and secret-free receipts are retained here (inventory directory owns baseline/OFF). They include backend, fold intervals, metrics and PnL curve hashes. The HTTP API does not export original worker request/fit bundles or execution digests; source/environment identity cannot be fully audited with experiment.py compare from receipts alone. No fabricated local runner records were created. Numeric results are remote matched development evidence with this provenance limitation.

Disabled source bf653669e86bd9359bc421a765ab2d7d4964a53b641f22fb80ac009c26b31c8a is copied byte-for-byte to strategies/hybrid_mm_r3_regime_fv.py; STRICT_INVENTORY=False and CIRCUIT_BREAKER=False preserve the default policy. Enabled uploads remain standalone reproducible files.

Attribution: olexamatej / gpt-6.1-sol / medium. Four predeclared jobs only; no parameter widening.

## Naming and isolation

The measured OFF artifact now lives byte-for-byte at `strategies/hybrid_mm_r3_guard_lab.py`, registry ID `r3-guard-lab`, with both flags disabled. The earlier integration into the canonical C003 path described above is historical: `strategies/hybrid_mm_r3_regime_fv.py` has been restored byte-for-byte to this experiment’s original baseline. All measured uploads, hashes and remote job IDs remain unchanged. This rename does not launch another evaluation.
