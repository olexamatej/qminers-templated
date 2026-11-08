# r2-20261107-211500z-mechanism-stack — Stack the winning mechanisms on the volatility-gated HB5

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
| ID / round | r2-20261107-211500z-mechanism-stack / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-211500z-mechanism-stack` |
| Created | 2026-11-07 21:15 UTC |
| Parents | [hb5-vol-extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (baseline), and the mechanism experiments [shock-guard](../r2-20261107-201000z-shock-guard/README.md), [take-engine](../r2-20261107-201000z-take-engine/README.md), [mbo-order-signals](../r2-20261107-201000z-mbo-order-signals/README.md), [inv-sizing](../r2-20261107-201000z-inv-sizing/README.md) (reports on their experiment branches until merged) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) SHA-256 `1c3f9358…` with EDGE2 1.0: remote runner walk-forward 103573 (29510 / 24763 / 13214 / 17586 / 18500); unchanged file 97133 |
| Experimental code | `experiments/r2-20261107-211500z-mechanism-stack/strategy_stack.py` on the experiment branch |
| Decision | pending |

## 1. Hypothesis

Each mechanism measured separately on the volatility-gated HB5 beat the EDGE2 1.0 reference on the remote walk-forward: the shock guard (both sides blocked for a cooldown after a ≥4-tick 1 s move; best 111129), the take engine (best 105568), the market-by-order fair-value term (best 105748 at 5 configs) and inventory-aware sizing (best 104233). They act on different parts of the policy (passive quoting after jumps, IOC takes, fair value, quote size), so their gains may be largely additive. **If** they are combined in one file, **then** the remote walk-forward total exceeds the best single mechanism, with at least 4/5 folds above the reference and penalty ≤ reference + 2000.

- Protocol: remote runner (`experiment.py run` on the Barbora2 node, default 5 expanding folds inside Round 2 train, HB25 forecast refit per fold). Each ported mechanism, enabled alone, must reproduce its source agent's remote number; all off must reproduce 97133. Then a small factorial over the mechanisms at their best settings, plus neighbourhood checks. Budget ≤ 120 remote configs, all recorded.
- Data: Round 2 `88ff641e…f9f4`, locked train only. Validation and test are not opened.
- Overfitting risk: the component settings were each selected on the same walk-forward folds, so the stacked total is optimistic. Report the per-fold pattern and prefer settings whose neighbours also hold.

## 2. Mechanism

Proposed, not yet verified.

## 3. Results

not run

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:15 | Padias / claude-opus-5-5 / high | Registration | not run |
