# r2-20261107-212100z-thin-book-pnl — Economic ablation of thin-book protection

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
| ID / round | r2-20261107-212100z-thin-book-pnl / 2 |
| Team member / model / reasoning effort | Dominik Huml / gpt-6.1-sol / high |
| Branch | `experiments/r2-20261107-212100z-thin-book-pnl` |
| Parent | [Thin-book diagnostic](../r2-20261107-210700z-prejump-thin-book/README.md), archived after its fixed J≥5 incremental-coverage criterion failed |
| Baseline | Lufy's `hybrid_mm_hb5_r2vol.py`, SHA-256 `1c3f9358d1cbae937015b5cf5c00bb3c2b5fadb0d8b6409b8c53e89edd7caa2c`; remeasured through the same HTTP evaluator |
| Decision | archive as a measured, unpromoted research alternative; the wider research task continues |

## 1. Hypothesis

If passive execution on a thin side is withheld, shifted back one tick, or limited to reducing existing inventory, then HB5-R2vol earns more PnL on the five expanding train folds. Thin depth may protect a small number of costly fills that Lufy's trailing volatility gate misses. Signal overlap alone does not measure this marginal economic value.

This is a new economic ablation after the diagnostic's failure, not a retroactive pass of its criterion. The user explicitly asked to continue the broader research task. The parent already exposed all diagnostic thresholds and train jumps. There is no fresh holdout claim.

- Data: Round 2 CSV `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, train only `[67,3600000000)` µs. No validation, test or full-tape run.
- Protocol: HTTP service executes `experiment.py run --config` with five expanding folds, initial fraction 0.375, HB25 prefix refit, reconstructed market prefix, reset account per scored fold. Native backend is checked by the existing service before accepting work.
- Thin side: sum market-owned quantity at prices strictly less than 5 ticks from that side's best market price. Threshold D5 ∈ {50,100,250} lots. Snapshot is the only input. No future event schedule or fitted jump labels enter the strategy.
- Three actions: cancel that passive side; move that passive target one tick behind market touch; allow only reductions of existing inventory on that side. IOC take and unwind logic remains unchanged. No extra hold time in this first ablation.
- Budget: baseline, default-off parity, 9 action/threshold combinations, and at most 2 matched random-action controls for the selected setting. All attempts, sources and job IDs are retained. No retries of a POST after an ambiguous transport failure.
- Success fixed before PnL: ≥3% and ≥2000 total PnL improvement over the remeasured baseline, ≥3/5 paired fold wins, penalty ≤baseline+2000. An adjacent tested D5 threshold must retain ≥50% of the gain. The selected rule must beat both deterministic random-action controls, with side duty rates taken from the parent's measured time shares. These controls approximate exposure reduction and do not reproduce the exact state-dependent gate duration.
- Selection: maximum total PnL among settings satisfying those constraints. When within 1%, prefer one-tick retreat over cancellation, then the narrower threshold. If no setting passes, report the failure and reassess the next mechanism instead of interpreting it as completion of the broader research task.

## 2. Mechanism and verification

Proposed, not yet measured. Copy the frozen standalone HB5-R2vol source and add a default-off block before `self.lim` and passive `_side` calls. The usual `_side` path retains pending cancel and reserve handling. A disabled block must match baseline on all five folds before results are interpreted.

Rule / risk / method / observable result: only a thin market side may change its passive order path. Test both sides, user-order exclusion, exact depth boundary, each action, and default-off behavior with public API fixtures. Test the upload receipt boundary with a dropped acknowledgement: reserve the name durably before POST, retain an uncertain state, and refuse a duplicate POST on resume. Persist an acknowledged job ID immediately and poll only that job. These transport checks do not claim server-side exactly-once execution.

## 3. Results

Not run at registration. No submission is authorized.

## Attempts

| Attempt | Member / model / effort | Result |
| --- | --- | --- |
| Registration after diagnostic | Dominik Huml / gpt-6.1-sol / high | Hypothesis and bounded economic test fixed before PnL. |

Pre-upload verification: eight checks passed, including public callback order/cancel behavior, default-off order-stream parity, lost acknowledgement, and a disposable client process killed after its external-effect fixture. The latter tests local reservation recovery, not server-side exactly-once delivery. Random controls apply the selected action, not necessarily withdrawal.

### Economic stage 1, before random controls

All 11 uploads completed all five native folds. The literal baseline and disabled extension both equal 97133, with identical per-fold metrics. Withdrawal D5≤50 gives 104427, delta +7294, penalty unchanged at 250. Fold deltas are [0, -116, -774, +4959, +3225]. Adjacent D5≤100 gives 102529, retaining 74% of the gain. However both win only 2/5 folds, so neither passes the preregistered promotion rule. No other tested action reaches 3/5 paired wins.

The largest gain is in F4, which had no J≥5 side jumps in the parent diagnostic. Protecting large jumps therefore cannot by itself explain these gains. Changed low-liquidity fills and inventory paths are plausible, unverified alternatives.

Run the budgeted controls on the provisional highest-PnL setting, without declaring it qualified: mode 1, D5=50, fixed seeds 20261107 and 73471, 20ms time buckets. Per-side duty rates are the parent's D5≤50 full-train rates rounded to parts per million. Both controls use the same action; no post-control tuning is authorized within this experiment. Attribution remains Dominik Huml / gpt-6.1-sol / high.

### Completed economic comparison

Decision: no promotion under the fixed criterion. The best observed setting improves total train WF by 7.51% and beats both random controls, but wins only two folds. Keep its standalone source as a reusable research alternative. Do not replace the active incumbent or open validation on this evidence.

| Source / action | Total PnL | Delta vs baseline | Paired wins | Penalty |
| --- | ---: | ---: | ---: | ---: |
| [baseline](uploads/baseline.py) | 97133.00 | +0.00 | 0/5 | 250.00 |
| [disabled_parity](uploads/disabled_parity.py) | 97133.00 | +0.00 | 0/5 | 250.00 |
| [m1_d50](uploads/m1_d50.py) | 104427.00 | +7294.00 | 2/5 | 250.00 |
| [m1_d100](uploads/m1_d100.py) | 102529.00 | +5396.00 | 2/5 | 250.00 |
| [m1_d250](uploads/m1_d250.py) | 97932.00 | +799.00 | 2/5 | 250.00 |
| [m2_d50](uploads/m2_d50.py) | 99729.00 | +2596.00 | 2/5 | 250.00 |
| [m2_d100](uploads/m2_d100.py) | 97876.00 | +743.00 | 1/5 | 250.00 |
| [m2_d250](uploads/m2_d250.py) | 91865.00 | -5268.00 | 1/5 | 250.00 |
| [m3_d50](uploads/m3_d50.py) | 100114.00 | +2981.00 | 1/5 | 250.00 |
| [m3_d100](uploads/m3_d100.py) | 98578.00 | +1445.00 | 1/5 | 250.00 |
| [m3_d250](uploads/m3_d250.py) | 98816.00 | +1683.00 | 2/5 | 250.00 |
| [random_m1_d50_s20261107](uploads/random_m1_d50_s20261107.py) | 93832.00 | -3301.00 | 1/5 | 250.00 |
| [random_m1_d50_s73471](uploads/random_m1_d50_s73471.py) | 92071.00 | -5062.00 | 0/5 | 250.00 |

Two random controls give 93832 and 92071, versus 104427 for the state-dependent withdrawal. These two realizations support studying the book information further. They do not establish statistical significance or guarantee transfer. Source selection and threshold development already consumed train.

All 13 jobs use `simulator._engine_native`, the same five validation windows, and identical engine settings. Disabled parity is exact on every metric in every fold. [The comparison script](summarize.py) verifies these fields and all uploaded source hashes before calculating the paired deltas. [Machine summary](results/summary.json), per-job original API responses in `results/<name>.json`, and immediately persisted job IDs in `receipts/<name>.json` retain every attempt. No previous job was resubmitted when controls were added.

Reproduction: `python3 client.py submit` reads the local ignored `.env` and refuses to repeat accepted, reserved or uncertain names. `python3 client.py poll` only collects accepted jobs. Run `python3 summarize.py` from the repository root using this file's full path. Sources were frozen in `da735be8`; controls in `fb29d004`. The API returns outcomes, not the complete remote request/source tree. Full fitted snapshots remain in the runner's original per-job records. The local snapshots identify the actual uploaded files, and the outcome records identify native execution, engine configuration and fold boundaries.

Attribution for all 13 actual evaluations: Dominik Huml / gpt-6.1-sol / high. No validation/test/full-tape evaluation and no organizer submission occurred. The next separately registered hypothesis asks whether forecast-conditioned withdrawal avoids losing useful fills in F2/F3 while preserving the book-dependent benefit. That is a new measured attempt, not a revision of these results.

### Explicit user full-tape reporting directive, 2026-11-07

The user now explicitly authorizes measurement/reporting of the entire public Round 2 CSV for every measured candidate, alongside each WF fold and its reset-account aggregate. This is an exception to ordinary train-only access. Full-tape results remain explored development evidence; they do not become an independent holdout or an optimizer objective. No competition submission is authorized.

[Machine reporting](results/reporting.json) now separates both measures for every source. WF is the sum of five independently reset accounts on [1350000041,3600000000) µs, with individual fold boundaries and PnLs. Full tape means one continuous account over all 2193064 CSV rows, first event 67 µs, last event 5999996014 µs using the engine's rounding. The dataset manifest truncates that last timestamp by 1 µs; it must not be used to drop the final row from a full CSV replay.

A retained historical incumbent full replay gives 232308.75, on the exact incumbent source and verified CSV hash. [Original result](full/historical-baseline-result.json), [metadata](full/historical-baseline-metadata.json), and [qualification](full/baseline.json) identify it. This is a literal-coefficient continuous replay, whereas WF refits coefficients per prefix. The old engine commit is unavailable in that receipt, so a future matched full-tape comparison still needs a remote baseline under the same new mode.

For the other twelve uploaded candidates, continuous full-tape PnL is pending. The verified service source and live /health currently expose only expanding-walk-forward-v1, not a documented continuous mode. No full-tape number is inferred from folds or extrapolated. This is a concrete remote capability blocker, and no local heavy replay is started. The client/reporting code preserves these pending fields and the reason while WF research continues.

User follow-up: the service has no full-tape replay mode and implementing that mode is deferred for now. Keep full-tape values explicitly pending and continue remote train-only WF research.
