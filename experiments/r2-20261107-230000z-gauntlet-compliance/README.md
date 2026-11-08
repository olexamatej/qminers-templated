# r2-20261107-230000z-gauntlet-compliance

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. Registration: gpt-6.1-sol / high. Assigned worker: gpt-6-astra / high.

## 1. Hypothesis

Adversarial, bounded examination can expose a reproducible defect or a demonstrable policy contribution in the current IFJ leader. Lane: Audit final standalone baseline against submission import/AST restrictions, size and callback/state bounds; native/reference parity on bounded synthetic streams, feature prefix-invariance and action-accounting checks. Prove concrete counterexamples; no economic tuning.

Parent: ../r2-20261107-225200z-niche-inventory-value/README.md and ../../research/ifj_deep_research_20261107/REPORT.cs.md. Baseline: ../../research/ifj_fast_gauntlet_20261107/baseline.py, SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e. Reconstructed prior score 181377 is unverified and must be remeasured. Baseline includes original prefix-fitted weights, not recent full-tape refits.

Round 2 CSV SHA256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4; train [67,3600000000) us only. Five expanding folds, initial fraction 0.375; baseline identical plan. Fixed original learned weights available at 1350000000us must be declared honestly; no OOS coefficient claim. A changed feature contract needs a verified corresponding fitter. Validation/test remain closed.

Success for policy contribution: positive total paired delta, at least 4/5 winning folds, no higher penalty, sampled max drawdown <=1.10 baseline. Defect success: minimal reproducible input and actual observed mismatch to documented contract. All trials including failures retained; no automatic promotion or submission.

## 2. Mechanism and verification

Premeasurement plan, 2026-11-07 23:00 UTC, Dominik Huml / gpt-6-astra / high:
1. Check the exact pinned file for known prohibited AST/import constructs, single subclass,
   no-argument construction, and 1 MiB size. This is a documented-rule audit, not server acceptance.
2. Compare real unmodified baseline decisions, private events, features and final accounting
   on bounded generated CSV streams in native and reference processes. Compare shared prefixes
   with changed future suffixes, and independently sum actual private fills.
3. Probe one-sided books, dense timestamps and cancel-pending exposure through actual strategy
   callbacks/context. Hypothesis: early returns skip history expiry and flow consumption; pending
   cancellation is excluded from strategy exposure before exchange confirmation. Retain concrete
   witnesses and distinguish risk observations from proven exchange-limit breaches.
Success: reproducible mismatch to the stated bound/accounting/feature contract, or explicitly
bounded passing evidence. No learned-feature change, coefficient refit or economic run is planned.
This audit uses verify-properties (prefix/value relations) and verify-state-model (order histories),
with deterministic generated histories through the actual strategy consumer. No retained formal model. Native simulator; 5ms; depth20; free position100; hard1000; penalty10000/s. One active simulation per worker, BLAS threads1; no simulator or shared-runner edits. Feature-verification: behavior examples, causal/value relationships, synthetic lifecycle histories as relevant, actual native run receipts and paired folds. Synthetic performance is not market evidence.

## 3. Actual results

Completed technical checks on the **wrong original target**, before the user corrected source.
These results are quarantined; they do not establish corrected-HB25 behavior. Exact source remained
`e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e`.

- Known-rule AST/import/constructor/size audit passed (35,766 bytes).
- Four 602-event seeds passed exact native/reference trace/result equality, suffix invariance,
  and independent inventory/cash/volume/fill-ID accounting; plain callbacks reproduced observed outcomes.
- A deletion-minimized four-row real-engine witness reached inventory +199 through cancel/replacement
  latency. One-sided callbacks retained 21,001 inserts (20,501 expired); recovery trimmed to 499.
  A four-row witness delivered 20 aggressive buy lots but left cumulative feature flow at zero.
- No market data or economic runs. Baseline/candidate runner IDs, folds, deltas and sampled drawdown:
  not applicable. Synthetic PnL is technical accounting only. No 181377 reproduction or attribution claim.

Receipts: `evidence-01/summary.json`, `evidence-02/native.json`, `evidence-02/reference.json`;
exact synthetic inputs/traces are retained, large files losslessly compressed with `archive-manifest.json`.
The original seven-row seed prefix is `cancel-race.csv`; the four-row reduced witness is
`evidence-02/cancel-race.csv`. The old counterexamples driver prints an incorrect final witness-row
count because its variable was reused; the retained CSV and receipt `events: 4` are authoritative.
No check assertion or measurement depends on that printed count; the corrected-source driver fixes it.

Member / model / effort for all actual checks: Dominik Huml / gpt-6-astra / high.
Decision: **archive, superseded wrong target**. Corrected work is independently recorded in
[HB25 compliance](../r2-20261107-230400z-hb25-gauntlet-compliance/README.md).
