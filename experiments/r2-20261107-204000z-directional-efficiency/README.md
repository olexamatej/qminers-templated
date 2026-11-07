# Directional-efficiency inventory controller on the remote runner

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-204000z-directional-efficiency / 2 |
| Member / model / effort | Padi142 / gpt-6.1-sol / high |
| Branch | experiments/r2-20261107-204000z-directional-efficiency |
| Created | 2026-11-07 20:40 UTC |
| Parent | [Ordinary execution ablations](../r2-20261107-201000z-ordinary-ablations/RESULTS.md), [R2 loss diagnosis](../r2-20261107-185500z-vol-regime-params/README.md) |
| Primary baseline | HB5-R2 MAX_POS=50, PULL_TH=0.6, TSL_MIN_US=0, OPPQ_LO=0, CAL_MODE=0; prior IOC-all winner |
| Other controls | Original HB5, HB5-R2 with original IOC gates, disabled-controller exact copy, accounting-only controller |
| Experimental code | [strategy.py](strategy.py), standalone HB5-derived policy |

## 1. Hypothesis, declared before measurement

Directional efficiency (absolute net midpoint change divided by sampled absolute path length) distinguishes persistent price moves from choppy volatility. Reducing inventory capacity against persistent movement should lower adverse inventory accumulation while retaining both directions in choppy markets. This is a new causal risk controller, not a new HB25 predictive feature or another constant forecast gate. Symmetric-cap ablations distinguish directional allocation from generic exposure reduction. Earlier slow-reversal and forecast quote-selection failures are retained as contrary evidence; this hypothesis uses trailing path efficiency and per-side capacity instead.

Success requires aggregate PnL >= max(1.05 * baseline, baseline + 1000), >=3/5 paired fold wins, >=4/5 positive folds, total penalty <= baseline+500, and maximum sampled fold drawdown <=1.10 * baseline. Compare to the freshly measured IOC-all control. If multiple candidates pass, choose the highest aggregate; within 2%, prefer a larger retained capacity, then a larger movement trigger. A selected candidate must reproduce on one remote repeat. Failed or inconclusive results are archived. No automatic active-strategy promotion or submission.

## Evaluation and prior exposure

User initially requested no split, then explicitly chose the remote runner's five folds because its HTTP API has no continuous option. Use that unchanged default: expanding-walk-forward-v1, five folds, initial train fraction 0.375, Round 2 train [67,3600000000) us only. Five reset accounts score [1350000041,3600000000), approximately 450 s each. Prefix reconstructs book and FIFO; online strategy state starts cold in each scored account. Native simulator, public depth 20, 5ms action latency, inventory penalty-free +/-100, potential limit 1000, penalty 10000/s. Strategy cap remains 50 except original-HB5 context control at 100.

Remote service invokes experiment.py run --config with automatic HB25 OLS prefix fitting. Keep the exact original _features AST and FEATS contract; OLS labels/horizon, feature intervals, purge receipts and learned coefficients are owned by the runner's per-fold records. New controller has no fitted transforms or labels. This differs from the earlier fixed-weight 41820 benchmark: remeasure every control; never claim the old number is directly comparable. Whole Round 2 already has economic exposure; no untouched holdout or private-generalization claim. Do not open validation/test/full tape in this suite.

## 2. Proposed mechanism and frozen budget

Sample observed midpoint at least 250 ms apart, retaining actual observation timestamps and cumulative absolute sampled midpoint changes. At every callback use the last sampled point at or before now-window as the anchor. Include current midpoint as the causal endpoint. Net move is current minus anchor; path is cumulative sampled path plus absolute current-minus-last-sampled-mid, minus anchor cumulative path. Require full warm-up. Efficiency is abs(net)/path (zero if path is zero), bounded [0,1]. Retain bounded history and reset per fold; no future interpolation.

Activate when abs(net)>=MOVE and efficiency>=EFF. Directional mode reduces the capacity against the net direction to floor(50*FRACTION); aligned side retains 50. Symmetric mode reduces both sides under the same activation. Existing positions are worked down through ordinary quotes; no forced controller liquidation or increased position band. Reserve same-side pending/canceling quantities before new quotes/takes, cancel oversized retained quotes when a cap falls, and keep the original fill guard/emergency unwind. A cancellation remains fillable during 5ms latency. Accounting-only control uses these same reservations with constant full limits.

Frozen unique-configuration budget: 72 directional configurations = WINDOW {1,3,10,30}s x MOVE {1,2,4} ticks x EFF {0.2,0.5} x FRACTION {0,0.25,0.5}; 12 symmetric controls = WINDOW {1,3,10,30}s x MOVE {1,2,4}, EFF=0.2, FRACTION=0.25; five controls listed above. Total 89 unique configurations / 445 scored folds, plus one unchanged selected-candidate repeat (5 folds) if any candidate passes. No adaptive extra tuning. All attempts including failures remain discoverable. Submit in capacity-aware waves, up to 24 concurrent uploads on the shared 32-slot node. Verify source identity and native backend, retain response/request/outcome and available remote artifacts, and report any unavailable evidence explicitly.

## 3. Results

Not run at registration. Exact sources must be committed before uploads. Test causal as-of/warm-up/trim, directional symmetry, cap changes and pending cancellation reservations, and default _features identity. Disabled-controller copy must match IOC-all fold metrics before interpreting new policies.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:40 / registration | Padi142 / gpt-6.1-sol / high | Freeze hypothesis, budget, fit recipe, risk rule and remote-only protocol | not run |

### Remote evidence boundary

The upload API returns run IDs, aggregate/fold metrics, native backend, engine settings and PnL-curve SHA-256 values. It does **not** export original worker requests, environment/source manifests, fit/feature interval receipts or PnL CSV bytes. Central `experiments/runs/<remote-run>/request.json` files in this campaign are explicitly labelled **client receipts**, with `evidence_origin=remote-http-client-receipt-v1`; they are not fabricated original worker requests. `remote-response.json` and `outcome.json` preserve the original API response and outcome; `source/strategy.py` is the exact uploaded file. Local immutable candidate manifests describe local source identities only. Remote originals remain on the allocated node. Source/environment compatibility beyond exported fields is unverified; no active promotion is justified from these partial receipts. The standard compare command will be attempted and its provenance limitation retained, rather than populating missing fields with guesses.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:43–20:44 / five controls | Padi142 / gpt-6.1-sol / high | Native remote default HB25 expanding fits | IOC-all 29032.03; reference 27174; original 9994.64; accounting-only 26399. Disabled copy matches every fold metric and all five curve hashes. |
| 2026-11-07 20:44 / frozen search | Padi142 / gpt-6.1-sol / high | Dispatch remaining 84 policies, up to 24 concurrent uploads | running; no parameter changes after results |
