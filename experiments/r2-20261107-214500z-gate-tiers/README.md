# r2-20261107-214500z-gate-tiers — Two-tier volatility gate (reduce-only, then pull-all)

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
| ID / round | r2-20261107-214500z-gate-tiers / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-214500z-gate-tiers` |
| Created | 2026-11-07 21:45 UTC |
| Parents | [hb5-vol-extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (baseline; its stage-1 sweep compared single-threshold reduce-only and pull-all gates); shock-guard (`experiments/r2-20261107-201000z-shock-guard` branch, frozen remote 111129) |
| Baseline | [strategies/hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) with EDGE2 1.0: remote runner walk-forward 103573 (29510 / 24763 / 13214 / 17586 / 18500); with the frozen shock guard 111129 (30941 / 25657 / 17068 / 18734 / 18729) |
| Experimental code | `experiments/r2-20261107-214500z-gate-tiers/strategy_r2vol.py` on the experiment branch |
| Decision | pending |

## 1. Hypothesis

The volatility-gated HB5 has one threshold (10 s realized vol 1.5 ticks/√s): quote normally below it, pull everything above it. Its parent sweep found both reduce-only and pull-all gates beat no gate, with pull-all best at a single threshold. **If** a lower tier VT_LO_TH (< 1.5) switches the strategy to reduce-only passive quoting (only the side that shrinks |inventory|, optionally with a smaller cap) and the existing threshold keeps pull-all, **then** remote walk-forward PnL improves over the single-threshold gate, because inventory is already being reduced in moderately elevated volatility before the full pull, and calm-period quoting is unchanged.

- Success criterion: remote walk-forward above the reference (103573 without, 111129 with the shock guard), ≥ 4/5 folds above the respective reference folds, penalty ≤ reference + 2000, neighbours also above the reference.
- Protocol: remote runner (`experiment.py run`, 5 expanding folds inside Round 2 train, HB25 refit per fold), all-off parity 97133; ≤ 80 configurations, all recorded. Validation and test not opened.

## 2. Mechanism

Proposed, not yet verified.

## 3. Results

not run

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:45 | Padias / claude-opus-5-5 / high | Registration | not run |
