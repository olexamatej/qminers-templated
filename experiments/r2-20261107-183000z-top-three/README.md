# Round 2: top three carried-over strategies

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T183342580805Z-cffb3448ab74](../runs/20261107T183342580805Z-cffb3448ab74/outcome.json) | r2-20261107-183000z-top-three-v | LufyCZ · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 6522.64 | 45561 | 1209.36 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1304.53 | 173.937 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17585.0; F2: -33914.0; F3: -9272.36; F4: 13646.0; F5: 18478.0 |
| [20261107T183343744518Z-877ab4b8f0ec](../runs/20261107T183343744518Z-877ab4b8f0ec/outcome.json) | r2-20261107-183000z-top-three-g | LufyCZ · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 10086.1 | 30130.2 | 1872.87 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2017.23 | 268.963 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17125.16; F2: -19469.17; F3: -6500.59; F4: 5834.0; F5: 13096.73 |
| [20261107T183344112005Z-a7af836057c5](../runs/20261107T183344112005Z-a7af836057c5/outcome.json) | r2-20261107-183000z-top-three-hb5 | LufyCZ · gpt-6.1-sol · xhigh | 88ff641e / train | Dokončeno | 9994.64 | 45488 | 1009.36 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1998.93 | 266.524 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 18840.0; F2: -32968.0; F3: -8679.36; F4: 13766.0; F5: 19036.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-183000z-top-three / 2 |
| Team member / model / reasoning effort | LufyCZ / gpt-6.1-sol / xhigh |
| Branch | `experiments/r2-20261107-183000z-top-three` |
| Created | 2026-11-07 18:31 UTC |
| Parent | [Comparable Round 1 baselines](../r1-20261107-175800z-walk-forward-baselines/RESULTS.cs.md) |
| Baseline / code | [HB5](../../strategies/hybrid_mm_hb5.py), [V](../r1-20261107-175800z-walk-forward-baselines/v.py), [G](../r1-20261107-151500z-take-replace/strategy.py), exact hashes in [active.json](../../strategies/active.json) |
| Decision | archive: completed baseline evidence; no promotion or submission |

## Hypothesis and criterion registered before measurement

The top three strategies in the existing comparable Round 1 train-only ranking are HB5 (262916), V (258573), and G (255385). Their unchanged trading policies may retain positive PnL on Round 2 after causal refitting. HB5 is the baseline; V removes its ENTRY rule, and G is the earlier take-replace policy. This is a transfer comparison, with no parameter search and no policy edits.

Transfer support requires positive aggregate PnL and at least four of five positive folds per strategy. A challenger ranks above HB5 only if its aggregate PnL is higher, it wins at least three paired folds, its total penalty is no higher, and its maximum fold sampled drawdown is no higher. A successful measurement requires 15/15 completed folds under identical data, plan, environment and engine settings; any failure remains recorded. These criteria do not authorize promotion.

## Mechanism and locked protocol

The causal HB25 forecast uses book count/volume imbalance, aggressive trade flow and recent price changes to shift passive quotes. G adds spread-1 take-replace IOC; V adds take gates and online calibration; HB5 additionally enables ENTRY. These mechanisms are supported by the parent Round 1 reports; their Round 2 benefit is unverified at registration.

Use the [Round 2 manifest](../datasets/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.json), public CSV SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`. Only locked train `[67,3600000000)` microseconds is available for this experiment. Validation `[3600,4800)` seconds and reserved test remain closed. Before this experiment, import checked schema, timestamps and integrity; there were no Round 2 economic results in the main index. Prior team exploration outside these records is not independently audited.

Default `expanding-walk-forward-v1`: initial training fraction 0.375, five equal subsequent evaluation windows, `--fit auto` resolving to `hb25-ols-v1`, seed 0, no additional embargo. For every fold, OLS with an intercept fits the demeaned target on the expanding prefix, without scaling or parameter selection. Target is the 1 s midpoint change from activation at +5 ms to +1.005 s. All actual feature/label intervals must lie inside the fit prefix: nominal history 60 s plus any older last-mid-change dependency. Store exact row ranges, training masks and coefficients in each fold's `fit.json`; store exact time windows in `request.json`.

Every fold resets cash, inventory, orders, features and online calibration. Market-only prefix replay reconstructs the book and FIFO; features warm inside the scored window. Pending user actions drain after its last market row. Native backend, latency 5 ms, public depth 20 ticks, penalty-free inventory +/-100, hard potential-position limit 1000, penalty 10000/s, no fees. Trading policy constants and risk controls remain unchanged and are captured in each immutable candidate/run. Report aggregate PnL, per-fold PnL, PnL/s, penalty, fills/volume and maximum fold sampled drawdown. Aggregate is a sum of five reset accounts, not a continuous replay; sampled drawdown may miss between-sample losses.

## Results and evidence

Not run at registration. Central runner records will retain captured code, data/plan hashes, fits, results, metadata, PnL curves, runtime and failures. Refresh generated views with `python experiment.py catalog --write`.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 18:31 / registration | LufyCZ / gpt-6.1-sol / xhigh | Select HB5, V and G from the prior comparable ranking; lock default expanding evaluation | not run |

## Observed outcome, 2026-11-07 18:35 UTC

All 15/15 folds completed on the native engine, using identical plan and source identities verified against active.json. The runner comparison accepted all three runs as comparable; [machine comparison](comparison.json) retains the exact context and paired differences. No policy or schedule was changed after results.

| Model / evidence | Total PnL | PnL/s | Positive folds | Total penalty | Maximum fold sampled drawdown | Fills / traded lots |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [HB5](../runs/20261107T183344112005Z-a7af836057c5/outcome.json) | 9994.64 | 4.4421 | 3/5 | 1009.36 | 45488.00 | 5017 / 505112 |
| [V](../runs/20261107T183342580805Z-cffb3448ab74/outcome.json) | 6522.64 | 2.8990 | 3/5 | 1209.36 | 45561.00 | 5076 / 510202 |
| [G](../runs/20261107T183343744518Z-877ab4b8f0ec/outcome.json) | 10086.13 | 4.4827 | 3/5 | 1872.87 | 30130.17 | 5795 / 611924 |

Per-fold PnL: HB5 [18840.00, -32968.00, -8679.36, 13766.00, 19036.00]; V [17585.00, -33914.00, -9272.36, 13646.00, 18478.00]; G [17125.16, -19469.17, -6500.59, 5834.00, 13096.73].

G has the highest aggregate by 91.49 over HB5, but wins only folds 2 and 3 and has 863.51 more penalty. It fails the predeclared challenger criterion. All three have positive aggregate PnL but only 3/5 positive folds, so the predeclared transfer criterion is not supported. Two material losing windows limit the positive aggregate. This observation alone does not identify the economic cause and does not establish statistical significance.

Decision: archive the completed comparison as reusable Round 2 train baseline evidence. Retain HB5 as the existing incumbent; no new policy was promoted. Validation and reserved test were not opened, no full-tape run or submission was performed. Aggregate PnL sums five reset accounts over 2249.999959 scored seconds and is not a full-tape total or continuous-account result.

### Actual fit intervals

All timestamps below are absolute microseconds. These are HB5 fit receipts; V and G use the same HB25 extractor and mask hashes. Every actual information interval is contained inside its train prefix; endpoints are extrema of the rows actually fitted, including any older price-change anchor. Extra embargo is 0. Fold-specific coefficients and receipts remain under each central run's `folds/<n>/fit.json`.

| Fold | Train interval [start,end) | Scored interval [start,end) | Fit rows | First–last fitted row | Earliest feature dependency–latest label endpoint |
| --- | --- | --- | ---: | --- | --- |
| 1 | (67, 1350000041) | (1350000041, 1800000032) | 469502 | 60000857–1348993568 | 857–1349998568 |
| 2 | (67, 1800000032) | (1800000032, 2250000024) | 633032 | 60000857–1798994956 | 857–1799999956 |
| 3 | (67, 2250000024) | (2250000024, 2700000016) | 797444 | 60000857–2248994213 | 857–2249999213 |
| 4 | (67, 2700000016) | (2700000016, 3150000008) | 962135 | 60000857–2698991511 | 857–2699996511 |
| 5 | (67, 3150000008) | (3150000008, 3600000000) | 1126839 | 60000857–3148992910 | 857–3149997910 |

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 18:34 / three central runs | LufyCZ / gpt-6.1-sol / xhigh | Three unchanged policies, five expanding HB25 refits each | 15/15 completed; transfer criterion not supported (3/5 positive folds each); archive evidence |

## Authorized full Round 2 replay — registered before measurement

On 2026-11-07 at approximately 18:41 UTC, the user clarified: “I thought I said full round2? wdym five folds”. This explicitly supersedes the default train-only scope for this follow-up. The assistant's earlier five-fold results remain intact and answer a different question.

Run HB5, V and G, exactly as listed in active.json, once each over the entire original CSV: all 2193064 events, from 67 through 5999996013 microseconds. Each run starts cash/inventory/strategy state at zero, then uses one continuous account with no split resets or fold refits. Keep the existing source coefficients and all trading defaults unchanged. Online calibration remains causal. Use the existing native simulator CLI with standard 5 ms latency, depth 20, +/-100 penalty-free inventory, 1000 hard limit and 10000/s penalty. No new fitting, tuning or submissions.

This is a descriptive fixed-strategy replay. Report total PnL after inventory penalty for each strategy; technical success requires all three native runs to finish with identical data and engine settings and matching frozen-source hashes. No economic success criterion or new policy selection is being tested. Use unique manual replay records under this report's runs/ because the central runner deliberately supports locked segments rather than a full-tape multi-strategy protocol. Preserve source snapshots, command, provenance, original results/metadata, PnL CSV and runtime/exit status.

Exposure consequence: these runs include the originally reserved validation and test portions for all three strategies, at the user's express request. Once completed, the whole Round 2 tape must be treated as explored development evidence; the last 20 minutes can no longer be described as an untouched holdout. The immutable original dataset manifest and earlier run records remain unchanged.

Status at registration: not run.

## Full Round 2 outcome, 2026-11-07 18:43 UTC

All three unchanged-source continuous native runs completed. Each processed all 2193064 events; final progress is 100%, original result agrees with the final PnL sample, and frozen source hashes and identical engine risk settings were verified. All source weights were held fixed; there was no Round 2 fitting or tuning. These totals answer the user request and supersede the five-fold headline for that purpose.

| Strategy / original result | Total PnL | Penalty (already deducted) | Sampled drawdown | Fills / volume | Final inventory | Runtime s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [HB5](runs/full-20261107T184256Z-hb5/result.json) | -57925.74 | 937.74 | 133520.39 | 13368 / 1310067 | -29 | 29.79 |
| [V](runs/full-20261107T184256Z-v/result.json) | -64302.74 | 1087.74 | 138645.39 | 13787 / 1337458 | -46 | 29.34 |
| [G](runs/full-20261107T184256Z-g/result.json) | -10336.10 | 2326.10 | 107409.95 | 14993 / 1426452 | -46 | 29.19 |

All three full-tape totals are negative; G has the smallest loss in this fixed-policy comparison. Full-tape results use original carried-over coefficients and a continuous account; the earlier fold experiment used Round 2 prefix refits and account resets, so neither total is an extrapolation of the other. No strategy is promoted. Decision: archive the complete full-tape evidence. Validation and original test are now economically exposed; none of Round 2 may be claimed as an untouched holdout for these strategies.

Each linked run directory retains request.json (full command, source/data/environment identity, authorization and settings), strategy.py, command.txt, provenance.md, original result.json/metadata.json/pnl.csv, outcome.json with runtime/exit status, progress.jsonl and verification.json. This manual path was used because the central runner intentionally does not offer a multi-strategy full-tape protocol. Earlier central records and the immutable dataset registration were preserved.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 18:43 / full-20261107T184256Z-{hb5,v,g} | LufyCZ / gpt-6.1-sol / xhigh | User-authorized full Round 2, original weights, one continuous account per strategy | 3/3 completed; all 2193064 events each; archive evidence; no promotion/submission |

## Diagnostic follow-up registered before additional replay

User asks why all three policies lose on Round 2. Existing full-run curves show large common losses at minutes 60–70 and 90–100; penalties are too small to explain the loss. This is economic diagnosis rather than an established simulator defect. Source inspection confirms identical original COEF/INTERCEPT and the same quoting core across HB5/V/G; V/HB5 add gates/calibration and HB5 adds ENTRY. No new trading variant, fitted coefficient, parameter search or promotion is authorized by this diagnosis.

Ranked diagnostic hypotheses: (1) shared inventory exposure is hurt by price moves and adverse fills; predict negative signed post-fill markouts in the losing periods and substantial time near +/-100; (2) the frozen Round 1 forecast is poorly calibrated in Round 2; predict weak or adverse realized one-second returns conditional on its prediction; (3) V/HB5 take gates explain the gap to G; predict materially different take counts/volume and calibration ratios, while accounting remains identical to the original replay; (4) terminal liquidation valuation or penalties explain the headline; compare midpoint terminal value and penalty to the losses.

Replay unchanged frozen HB5 and G with the existing `diag` fill recorder and observation-only callback wrapping, retaining 100 ms forecast samples, all market midpoint changes, exact private-update inventory occupation and order-kind fill markouts at 0.1/1/5 s. These are intended quote/IOC kinds, not a claim about actual maker/taker role. Forward marks are retrospective diagnostics, never fed into strategy decisions. Match future midpoint as-of each target; discard targets after EOF. Explicitly label event-sampled vs time-weighted measurements and distinguish forecast association from causal PnL attribution. Record per-10-minute results. Require the complete original SimulationResult to match the corresponding full run exactly, full event count/timestamp, matching source/data hashes and reconstructed fill-ledger cash/inventory. This is the self-check that instrumentation did not change trading. If exact parity fails, archive the failure and do not interpret its economic metrics. Attribution: LufyCZ / gpt-6.1-sol / xhigh. Status: not run at registration.

## Diagnostic result, 2026-11-07 18:51 UTC

[Measured loss diagnosis and exact replay evidence](DIAGNOSIS.md). HB5 and G each matched every original full SimulationResult field, all 2193064 events, and reconciled fill-ledger cash/inventory/volume. Regular quote one-second markouts are negative, particularly in minutes 60–70 and 90–100; IOC marks remain positive. At the crash the common frozen forecast had essentially zero correlation and a positive mean prediction against negative realized moves. HB5 calibration throttles IOC but leaves passive quoting and its risk band unchanged. Penalties and terminal sweep costs are too small to explain the loss. The exact effect of calibration versus other gates needs a separate ablation; no strategy change was made. Decision: archive the diagnostic evidence.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 18:49 / diagnostics/20261107T184932Z-hb5 and 20261107T184933Z-g | LufyCZ / gpt-6.1-sol / xhigh | Observation-only full-policy replay, no fitting/tuning | 2/2 complete with exact original-result parity; negative ordinary quote marks, positive IOC marks; archive evidence |
