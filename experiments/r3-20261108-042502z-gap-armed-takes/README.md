# r3-20261108-042502z-gap-armed-takes

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T042627891864Z-8a9a5804c18f](../runs/20261108T042627891864Z-8a9a5804c18f/outcome.json) | r3-20261108-042502z-gap-armed-takes-baseline | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T042627896281Z-1710525d8aec](../runs/20261108T042627896281Z-1710525d8aec/outcome.json) | r3-20261108-042502z-gap-armed-takes-ga300 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 235412 | 1299 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 47082.4 | 6277.66 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27275.0; F2: 44468.0; F3: 80888.0; F4: 31157.0; F5: 51624.0 |
| [20261108T042627908260Z-fda567e980c9](../runs/20261108T042627908260Z-fda567e980c9/outcome.json) | r3-20261108-042502z-gap-armed-takes-off | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 217012 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 43402.4 | 5786.99 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27010.0; F2: 41347.0; F3: 71905.0; F4: 29355.0; F5: 47395.0 |
| [20261108T042627926739Z-e18aa67384ce](../runs/20261108T042627926739Z-e18aa67384ce/outcome.json) | r3-20261108-042502z-gap-armed-takes-ga100 | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 236623 | 1299 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 47324.6 | 6309.95 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27561.0; F2: 44902.0; F3: 81179.0; F4: 31029.0; F5: 51952.0 |
| [20261108T042645320662Z-33fd6b98893a](../runs/20261108T042645320662Z-33fd6b98893a/outcome.json) | r3-20261108-042502z-gap-armed-takes-ga100late | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 214196 | 9624 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 42839.2 | 5711.9 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 25695.0; F2: 40574.0; F3: 71092.0; F4: 29886.0; F5: 46949.0 |
| [20261108T042646586662Z-2bec57836ce8](../runs/20261108T042646586662Z-2bec57836ce8/outcome.json) | r3-20261108-042502z-gap-armed-takes-ga100fo | LufyCZ · claude-opus-5-5 · high | 1021586b / train | Dokončeno | 235233 | 1299 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 47046.6 | 6272.88 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 27491.0; F2: 44323.0; F3: 80779.0; F4: 31719.0; F5: 50921.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Who: LufyCZ / claude-opus-5-5 / high.

## Hypothesis

If C003 lets its calm take channel use the gated take rule (pred+fv > .5, 50 ms cooldown, no mid-change wait, no calibration) for GA_WIN_US after an order-ID gap is revealed (unseen market inserts, not within 5 ms after a market trade), PnL improves vs C003, because calm IOC edge at 1 s for |pred+fv|>.5 is +0.99 ticks/lot within 100 ms after a gap (n 922; +0.81/+1.30/+0.95 by train thirds) against +0.03 without gap or fast vol; a 1 s-delayed placebo should not reproduce the gain.

Mechanism: Track the highest market order ID seen in snapshots and trades; unseen IDs (non-trading IOCs, inserts beyond 20 ticks) are revealed when a higher ID appears. A gap arms gated take parameters in calm for GA_WIN_US (optionally starting GA_DELAY_US later as placebo). Passive quoting unchanged. Direction still from the forecast. Offline: research/fresh_mechanisms_20261108/gap_onset.py.

Baseline: [request](../runs/20261108T014214795881Z-2280d24274f4/request.json), [outcome](../runs/20261108T014214795881Z-2280d24274f4/outcome.json). Frozen strategy SHA-256: `f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`. Parent params/seed copied.

Dataset: `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`; train only; plan `4027adf632f26e3f1ad2d6a7287f22e3cee5058f201328fcb2f79a576006c7cf`. Protocol/fit: `expanding-walk-forward-v1` / `fixed`.

Criterion: Development screen fixed before measurement: {'min_gain_pct': 2.0, 'min_gain': 0.0, 'min_wins': None, 'max_penalty': None, 'max_drawdown': None, 'min_t': 2.0}; unset risk budgets use baseline values; paired block t >= min_t; unset min_wins adds no fold gate. No automatic promotion; disabled/control parity required.

## Mechanism and control

Proposed, not measured. Change one mechanism; control: GA_WIN_US=0 reproduces C003 exactly; GA_DELAY_US=1e6 is the delayed placebo; ga100_fo combines with the fast-onset detector from r3-20261108-041427z-fast-onset-takes.

Keep parent risk/execution settings unless they are the declared hypothesis. Use causal features and prefix-only fitting; account/reset policy stays in the frozen plan.

## Results

Measured 2026-11-08 04:26 UTC by LufyCZ / claude-opus-5-5 / high. Baseline C003 `20261108T014214795881Z-2280d24274f4`
(217,012; matched re-measure `20261108T042627891864Z-8a9a5804c18f`). Screen:
[screens/20261108T042701320143Z-b1f5496bb75d.md](screens/20261108T042701320143Z-b1f5496bb75d.md).
Offline motivation: [gap_onset.py](../../research/fresh_mechanisms_20261108/gap_onset.py) (README finding 11). The grid
(100/300 ms, 1 s-delayed placebo, one FO combination) was fixed before measuring. Prefix smoke [0,1011) s,
continuous: off 73,982.05 (= C003), ga100 76,465.05; 548 gaps revealed (32.5/min).

| Variant | Run | Overrides | PnL | Δ | Paired t | Fold Δ | DD | Notes |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: | --- |
| off | 20261108T042627908260Z-fda567e980c9 | — | 217,012 | 0 | — | — | 9624 | control ok (fold for fold) |
| ga100 | 20261108T042627926739Z-e18aa67384ce | GA_WIN_US=1e5 | 236,623 | **+19,611 (+9.04%)** | **+1.90** | +551/+3555/+9274/+1674/+4557 | **1299** | inspect; Δ without top-3 blocks +4,235 |
| ga300 | 20261108T042627896281Z-1710525d8aec | GA_WIN_US=3e5 | 235,412 | +18,400 (+8.48%) | +1.77 | +265/+3121/+8983/+1802/+4229 | 1299 | inspect |
| ga100late | 20261108T042645320662Z-33fd6b98893a | GA_WIN_US=1e5, GA_DELAY_US=1e6 (placebo) | 214,196 | −2,816 (−1.30%) | −1.88 | −1315/−773/−813/+531/−446 | 9624 | placebo loses; calm −3,304 (t −3.13) |
| ga100fo | 20261108T042646586662Z-2bec57836ce8 | ga100 + FO_TH=2, FO_WIN_US=5e5 | 235,233 | +18,221 (+8.40%) | +1.77 | +481/+2976/+8874/+2364/+3526 | 1299 | no additivity with FO |

Observations (`explain` ga100 vs baseline): +65 take orders, +8,855 taker lots, −4,927 passive lots. Δ `_take`
markout-PnL +10.2k at 0.1 s, +19.5k at 1 s (≈ +2.2 ticks/lot). Δ PnL = spread −6.7k, carry +26.3k (calm +7.5k,
volatile +18.8k). **Markout-PnL t: 0.1 s +0.92, 1 s +1.50, 5 s +2.14, 30 s +1.59.** Regimes (retrospective):
calm +2,625 (t +1.23), volatile +16,986 (t +1.71). Best blocks: F3 [2610,2640) s +8,984 and F5 [3390,3420) s +4,488
(the same two jumps as the fast-onset experiment); top-3 blocks 78% of Δ; 36% of blocks positive.

Interpretation (separate from the numbers): the gap acts as a timing signal for C003's own forecast. It does not
supply a direction. Arming the aggressive take rule for 100 ms after a revealed gap adds about 65 takes that earn
≈ 2 ticks/lot at 1 s. The same arming 1 s later loses in calm (t −3.13), so the gain is tied to gap timing, not to
arming the rule more often. It is less concentrated than the fast-onset gain (+4.2k vs +0.8k without the top three
blocks) and gives the same drawdown reduction (9624 → 1299). FO adds nothing on top: both catch the same jump onsets.
Caveat: the offline table that motivated the 100 ms window used all of train (stable by thirds), so the window is not
an untouched choice. The walk-forward screen itself had no further tuning.

Decision: **pending / not promoted; strongest lead of this session.** PnL t 1.90 < 2 misses the screen.
Markout-PnL t at 5 s is 2.14, so the mechanism works but train PnL barely resolves it. Do not widen the
GA_WIN_US/filter grid. Next: a matched combination with the parent's forecast work and/or the explicit validation
decision (user only). The frozen variant is `strategy.py` with `GA_WIN_US=100000`.

## Full-tape confirmation (user-authorized, 2026-11-08)

Preregistered continuous full-tape replay of frozen ga100 vs C003 `f8857abc`: unseen [3600 s, end) Δ +7 817 (+3.6 %), paired 30 s block t 1.999, so the preregistered t ≥ 2 is **not met**. Validation +4 447 (t 1.24), test +3 370 (t 2.11), identical penalty, concentrated (top-3 blocks 69 %). Details: [full-tape/RESULTS.md](full-tape/RESULTS.md).
