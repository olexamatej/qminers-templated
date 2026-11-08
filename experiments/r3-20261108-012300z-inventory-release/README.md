# r3-20261108-012300z-inventory-release — release unsupported inventory

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · gpt-6.1-sol · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T012728272972Z-854800f2c86f](../runs/20261108T012728272972Z-854800f2c86f/outcome.json) | r3-20261108-012300z-inventory-release-baseline | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T012743463833Z-fe862faedfdb](../runs/20261108T012743463833Z-fe862faedfdb/outcome.json) | r3-inventory-release-disabled | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261108T012858702750Z-0b212cd12d62](../runs/20261108T012858702750Z-0b212cd12d62/outcome.json) | r3-inventory-release-disabled-v2 | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T013041164474Z-83804f10db0a](../runs/20261108T013041164474Z-83804f10db0a/outcome.json) | r3-inventory-release-release1-v3 | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 198676 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 39735.2 | 5298.03 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 23131.0; F2: 38479.0; F3: 67114.0; F4: 25268.0; F5: 44684.0 |
| [20261108T013044711737Z-7eb6971f48a0](../runs/20261108T013044711737Z-7eb6971f48a0/outcome.json) | r3-inventory-release-release5-v3 | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 213471 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42694.2 | 5692.56 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26994.0; F2: 41102.0; F3: 68531.0; F4: 29449.0; F5: 47395.0 |
| [20261108T013048284380Z-43ad3c5e2066](../runs/20261108T013048284380Z-43ad3c5e2066/outcome.json) | r3-inventory-release-cap60-v3 | LufyCZ · gpt-6.1-sol · high | 1021586b / train | Dokončeno | 143411 | 5744 | 100 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 28682.2 | 3824.29 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 19134.0; F2: 27229.0; F3: 45614.0; F4: 19273.0; F5: 32161.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| Member / model / effort | LufyCZ / gpt-6.1-sol / high (session detected) |
| Branch | `experiments/r3-20261108-012300z-inventory-release` |
| Parent | C003, [viewer audit run](../runs/20261108T011356276907Z-7a706947599c/request.json), source `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec` |
| Prior evidence | [Viewer checklist](../../research/r3_viewer_checklist_20261108/README.md), [earlier failures](../KEY_FINDINGS.cs.md), [sprint guards](../../sprint/README.md) |
| Code | `baseline.py` exact parent; `strategy.py` conditional release; nothing promoted |

## 1. Hypothesis (before measurement)

When inventory beyond 60 lots persists and the existing causal forecast no longer
supports its direction, cancel passive orders and release excess toward 60 lots.
This should reduce time pinned at the limit and losses from unsupported positions.
High inventory utilization alone is not a defect: lowering it at the expense of the
strategy's economic edge is a failed intervention. The earlier broad inventory-skew
and size-reduction failures motivate a conditional rule and an unconditional control.

**Fixed budget: five five-fold native evaluations**, with execution observer: exact
C003, augmented disabled control, release after 1 s, release after 5 s, and blanket
`MAX_POS=60`. No widening after results. The disabled control additionally retains
read-only public/private diagnostics for [2616,2621) tape seconds, to inspect the
already identified loss; those timestamps never enter trading decisions.

One compatible cohort only: Round 3 `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`,
train [1095,3600000000) us, default five expanding folds, initial fraction .375,
fixed historical HB25/FV coefficients, model available at 1350000000 us.
The FV last label is 1349983773 us; no new labels/fits or embargo. Book prefix is
reconstructed before each fold; strategy/account starts cold and flat; EOF drains
pending actions. Train is repeatedly explored development data. Prior full Round 3
exposure exists for joint6; that does not authorize tuning this experiment outside train.

Success is **either**:

- Economic improvement: >=2% PnL, >=3/5 positive paired folds, penalty and sampled DD
  no higher than C003; maker/taker 1 s markouts do not fall more than .03 ticks/lot.
- Risk contribution: >=98% retained aggregate PnL, >=20% reduction in worst sampled
  fold DD, >=10 percentage-point reduction in time |inventory|>=100, penalty no higher,
  no fold loses >10% against its paired baseline, and the same markout floors.

Disabled control must reproduce every economic metric, curve hash and action/private
stream digest. A conditional rule must offer a demonstrable advantage over the simpler
blanket-cap control to justify its extra code. These are development screens, not
held-out proof or permission to submit.

## 2. Proposed mechanism and controls

Use the existing forecast (including the FV passive contribution) and private-fill
inventory. Track continuous public observation of |inventory|>60 in the same direction.
After 1 s or 5 s, if sign(inventory)*forecast<=0, latch a 60-lot same-direction cap.
Restore the original cap only after forecast support reaches the existing `PULL_TH`
(0.6 ticks), or inventory changes sign. This hysteresis avoids reopening full exposure
on each small forecast fluctuation. A fill dropping exposure to <=60 resets the dwell
clock. No future midpoints, known jump times or drawdown labels enter this rule.

If excess remains and spread is one tick, cancel passive quotes, wait for **all**
remaining own orders (including pending cancellations and IOC) to resolve, then send
an IOC only for the excess above 60. Never double-send; reuse the existing unwind
order lifecycle and 200 ms take cooldown. No deliberate penalty-band breach. While
latched, passive and aggressive opening capacity both respect 60. Existing inherited
C003 oversubscription otherwise remains unchanged. Wider spreads do not trigger an IOC.

`RELEASE_AFTER_US=0` disables the mechanism; `TRACE_WINDOW=()` disables diagnostics.
A blanket `MAX_POS=60` changes no signal and is the opportunity-cost control. Tests
must cover long/short symmetry, pending-cancel waits, pending IOC waits, partial fills,
cap hysteresis/restoration, dwell reset, one-tick execution and disabled parity.

## 3. Results

**Decision: archive all three enabled policies; C003 stays unchanged.** The five predeclared policies completed; one earlier constructor failure is retained as a technical attempt with zero replayed folds.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 01:23 UTC | LufyCZ / gpt-6.1-sol / high | Register one release mechanism, five-run budget and risk/economic criteria | Not run |

### Technical retry before policy measurement

The first disabled attempt (`20261108T012743463833Z-fe862faedfdb`) failed at constructor loading, before any fold replay: candidate params are constructor kwargs, not automatic class-attribute overrides. Added explicit optional constructor parameters and a loader integration test; recaptured four overlay candidates as v2. This is one technical retry of the same five-policy budget, not an additional policy or threshold choice.

Before enabled measurements, code review added an early return inside `_release` when |inventory| exceeds the strategy cap, preserving the parent emergency unwind priority. A focused test covers it. Enabled candidates are v3; the disabled v2 control cannot call this function (`RELEASE_AFTER_US=0`), so this internal guard does not change its trading path.

### Measured outcomes

| Policy | Run | PnL | Delta | Sampled DD | Time at >=100 lots | Penalty | Maker / taker 1s markout |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact C003 | 20261108T012728272972Z-854800f2c86f | 217012 | 0 | 9624 | 74.44% | 350 | .242 / .875 |
| Disabled + trace | 20261108T012858702750Z-0b212cd12d62 | 217012 | 0 | 9624 | 74.44% | 350 | .242 / .875 |
| Release after 1 s | 20261108T013041164474Z-83804f10db0a | 198676 | -18336 (-8.45%) | 9624 | 62.51% | 350 | .229 / .725 |
| Release after 5 s | 20261108T013044711737Z-7eb6971f48a0 | 213471 | -3541 (-1.63%) | 9624 | 74.05% | 350 | .242 / .848 |
| Blanket cap 60 | 20261108T013048284380Z-43ad3c5e2066 | 143411 | -73601 (-33.92%) | 5744 | 0% | 100 | .240 / .886 |

The 1 s rule loses in every fold and sends 805 release orders; its taker markout
falls below the predeclared floor. The 5 s rule sends 20 releases and retains 98.37%
PnL, but improves neither the worst drawdown nor inventory saturation materially.
The blanket cap reduces DD by 40.3% but sacrifices 33.9% PnL. None passes either
predeclared screen. No further release ages or caps were measured.

[summary.json](summary.json) and [summarize.py](summarize.py) retain the complete
per-fold figures, acceptance booleans, identities and parity checks. Baseline and
disabled match all economic metrics, all five curve hashes and both ordered action
and private-event digests per fold. Baseline curves also reproduce the previous audit.
Nine focused tests pass, including loader parameters, emergency unwind priority,
long/short reduction, pending cancel/IOC waits, partial fills and cap hysteresis.

### What the loss trace establishes

The disabled control's [F3 execution trace](../runs/20261108T012858702750Z-0b212cd12d62/folds/3/execution.json)
contains 1722 public/private rows in [2616,2621) seconds. At 2616.943940 s a resting
buy of 200 lots at 9862 flips inventory from -100 to +100. The market-only touch just
before the fill is bid 9861 / ask 9865; the existing fast forecast is +.2013 ticks
and the FV contribution +.0833, so the combined forecast is only +.2846 ticks.
The order is one tick ahead of the market bid. It was already long 100 when the
market bid drops to 9771 at 2617.224352 s, about 280 ms later. This is exposure
carried into the jump, not a fresh stale fill during that jump's cancellation delay.
Later IOC trades flip inventory repeatedly; they do not undo the initial loss.

Both age policies can miss such a young position. This supports investigating the
quality/size of *opening* fills, not tuning an age threshold to the known 280 ms gap.
Next separate hypothesis: require strong current forecast support before improving
inside a wide spread; compare with never improving. No jump timestamp enters policy.

### Reproduction

Run each registered config through `experiment.py run --config ... --fit fixed
--folds 5 --initial-train-fraction .375 --model-available-us 1350000000 --observe-execution`.
Use `QMINERS_FOLD_JOBS=1` and the native backend. Config IDs, code, settings, hashes,
fit recipes and full commands are retained in each runner request/source bundle.
Run `python -m unittest tests.test_inventory_release -q` for focused checks.

No active strategy or registry changed. No new validation/test or private evaluation
was used. This is repeatedly explored train evidence, with sampled PnL/DD and EOF drain
limits from the original audit; markouts are not independent realized profits.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 01:33 UTC | LufyCZ / gpt-6.1-sol / high | Five-policy native expanding screen and disabled trace | All enabled policies fail; archive; preserve C003 |
