# r3-20261108-012300z-inventory-release — release unsupported inventory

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

Not run. Decision pending. Register before measuring and preserve all failed results.

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-08 01:23 UTC | LufyCZ / gpt-6.1-sol / high | Register one release mechanism, five-run budget and risk/economic criteria | Not run |

### Technical retry before policy measurement

The first disabled attempt (`20261108T012743463833Z-fe862faedfdb`) failed at constructor loading, before any fold replay: candidate params are constructor kwargs, not automatic class-attribute overrides. Added explicit optional constructor parameters and a loader integration test; recaptured four overlay candidates as v2. This is one technical retry of the same five-policy budget, not an additional policy or threshold choice.

Before enabled measurements, code review added an early return inside `_release` when |inventory| exceeds the strategy cap, preserving the parent emergency unwind priority. A focused test covers it. Enabled candidates are v3; the disabled v2 control cannot call this function (`RELEASE_AFTER_US=0`), so this internal guard does not change its trading path.
