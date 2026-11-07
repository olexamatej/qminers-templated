# r2-20261107-213500z-intensity-gate — Trade-intensity gate as a leading stress indicator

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
| ID / round | r2-20261107-213500z-intensity-gate / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-213500z-intensity-gate` |
| Created | 2026-11-07 21:35 UTC |
| Parents | [hb5-vol-extension](../r2-20261107-202500z-hb5-vol-extension/README.md) (original baseline); [insert-fair-jump-mm](../r2-20261107-205200z-insert-fair-jump-mm/README.md) (IFJ — current baseline after team pivot 21:40 UTC); shock-guard (`experiments/r2-20261107-201000z-shock-guard` branch, remote 111129) |
| Baseline | IFJ [strategies/insert_fair_mm.py](../../strategies/insert_fair_mm.py): remote walk-forward **173027** (31808 / 52505 / 40641 / 23242 / 24831, penalty 250). Historical r2vol EDGE2 1.0: 103573 (29510 / 24763 / 13214 / 17586 / 18500) |
| Experimental code | `strategy_r2vol.py` (history) and `strategy_ifj.py` (current) in this directory on the experiment branch |
| Decision | pending |

## 1. Hypothesis

The volatility gate reacts to realized midpoint variance, i.e. after prices have already moved; the shock guard reacts after a 1 s jump. Bursts of aggressive trading (many trades / lots per second, or one-sided aggressor flow) often precede the price move. **If** passive quoting is pulled (both sides, or the side being hit) while a causal trade-intensity measure over a short window exceeds a threshold relative to its own trailing average, **then** remote walk-forward PnL improves over the EDGE2 1.0 reference, because some adverse fills just before a move are avoided.

- Success criterion (updated by pivot 2): remote walk-forward above **173027** on IFJ, ≥ 4/5 folds above the IFJ folds, penalty ≤ 2250, neighbours also above. (Original r2vol criterion: above 103573; recorded result §3.1 failed it.)
- Protocol: remote runner (`qminers-remote-sweep`, 5 expanding folds inside Round 2 train; r2vol HB25 refit per fold, IFJ fixed fitted literals untouched). r2vol ≤ 80 configs run (38), IFJ ≤ 60 configs. Validation and test not opened.

## 2. Mechanism

Causal trade-intensity gate (`_ti`), identical logic in both strategy files, behind default-off constants (`TI_MODE 0` = byte-equivalent base; IFJ parity with `{}` reproduced 173027 exactly).

- Fast leg: market-aggressor lots inside a trailing `TI_WIN_US` window (per-trade ask/bid cumulative volumes, O(1) amortized via parallel lists + cursor).
- Slow leg: EWMA (half-life `TI_SLOW_US`, default 30 s) of the same lots/µs rate over each inter-update gap. Burst-relative by construction, so it does not duplicate IFJ's raw signed-flow features (`f100`, `f1s`) or its 2 s realized-vol gate (`VG_*`, which is price-variance, not volume).
- Trigger: `fast_rate / slow_rate > TI_TH`. `TI_MODE 1` pulls all passive quotes; `TI_MODE 2` pulls only the side being hit (aggressor share ≥ `TI_IMB` of window volume). `TI_HOLD_US` keeps the pull after the last trigger. Takes/unwinds are never gated — the mechanism protects passive quoting only.

Tape sanity check (`sweep/extract_trades.py` FIFO book replay + `sweep/ti_fires.py`): with `TI_TH 3, win 0.2 s` the gate is closed 13 % of validation updates (not rare); `TI_TH 12, win 0.5 s` closes it 1.0 %. So the sweep spans "almost always on" to "rare burst veto".

## 3. Results

### 3.1 r2vol history (pre-pivot, superseded by IFJ baseline)

Reference EDGE2 1.0 = 103573. Stage 0: `parity_off` (`{}`, TI off, EDGE2 left at 0.85 default) = 97133 — matches the documented r2vol default-parameters score, so the TI code path is behaviorally inert when off. Stage 1: 36 configs (`sweep/stage1_remote.jsonl`), best few:

| Config (EDGE2 1.0 + TI) | Total | Folds | Gates (fires / activations, 5 folds) |
| --- | --- | --- | --- |
| m1 win 1 s th 12 hold 0.5 s | 103822 | 29738 / 24894 / 13375 / 17492 / 18323 | 6973 / 12 |
| m2 win 0.5 s imb 0.7 th 12 hold 0 | 103640 | 29647 / 24719 / 13320 / 17474 / 18480 | 6324 / 57 |
| m1 win 1 s th 12 hold 0 | 103445 | 29738 / 24954 / 12932 / 17498 / 18323 | 8062* / 46* |
| m2 win 0.5 s imb 0.7 th 5 hold 0 | 103316 | 29618 / 24500 / 13650 / 17068 / 18480 | — |

(*0.5 s/12 row is the fire-count reference.) Monotone pattern: PnL increases with `TI_TH` toward the no-gate value from below — every active gate setting lost money; low thresholds (gate open 13 % of updates) were worst (73982). Best 103822 fails the selection rule (only 3/5 folds above reference folds). **r2vol verdict: negative — aggressive-burst pull costs more spread capture than adverse-fill avoidance on this baseline.**

### 3.2 IFJ (current baseline)

Parity: `ifj_parity` (`{}`) = 173027 — exact.

Stage 1 (35 configs, `sweep/ifj_stage1_remote.jsonl`): pending / table filled below after sweep.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:35 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 21:38 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | r2vol gate implemented, stage0 + stage1 sweep (38 runs) | negative: best 103822 vs 103573, 3/5 folds |
| 2026-11-07 21:45 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Pivot 2: ported gate to IFJ, parity 173027 exact, IFJ stage1 sweep | see §3.2 |
