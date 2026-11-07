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
| Decision | **archive** — gated IFJ reached 173238 (+211) but only 3/5 folds strictly above the reference folds (2 tie exactly), failing the registered ≥ 4/5 criterion; +211 (0.1 %) is within fold noise. Gated settings kept documented as a tested option. r2vol history: negative. Not a submission decision. |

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

### 3.2 IFJ (current baseline) — archive: best 173238 (+211) fails the registered ≥ 4/5 strictly-above-folds criterion (3/5)

Parity: `ifj_parity` (`{}` on the default-off port) = 173027 exact, folds byte-identical — the TI code path is inert when off.

47 remote configs (stage 1: 35, `ifj_stage1_remote.jsonl`; stage 2: 11 near-zero-cost corner, `ifj_stage2_remote.jsonl`; stage 3: 10 th16-neighborhood, `ifj_stage3_remote.jsonl`). Reference folds 31808 / 52505 / 40641 / 23242 / 24831, total 173027, penalty 250.

| Config (mode / win / imb / th / hold, slow 30 s) | Total | Δ | Folds ≥ ref | Penalty |
| --- | --- | --- | --- | --- |
| **2 / 0.5 s / 0.8 / 16 / 0 (best, archived)** | **173238** | **+211** | **3/5 strictly (2 ties)** | 250 |
| 2 / 0.5 s / 0.8 / 14 / 0 | 173238 | +211 | 3/5 strictly (2 ties) | 250 |
| 2 / 0.5 s / 0.7 / 16 / 0 | 173169 | +142 | 4/5 | 250 |
| 2 / 0.5 s / 0.7 / 14 / 0 | 173147 | +120 | 3/5 | 250 |
| 2 / 0.5 s / 0.8 / 12 / 0 | 173097 | +70 | 4/5 | 250 |
| 2 / 0.5 s / 0.6 / 16 / 0 | 173083 | +56 | 4/5 | 250 |
| 2 / 0.5 s / 0.7 / 16 / 0, slow 10 s | 173083 | +56 | 3/5 strictly (2 ties) | 250 |
| 2 / 0.5 s / 0.7 / 12 / 0 | 173075 | +48 | 3/5 | 250 |
| 1 / 0.5 s / – / 12 / 0 | 172423 | −604 | 2/5 | 250 |
| 2 / 0.5 s / 0.7 / 5 / 0 | 172603 | −424 | 0/5 | 250 |
| 1 / 0.2 s / – / 3 / 0 | 143891 | −29136 | 0/5 | — |

Structure of the result: PnL rises monotonically with `TI_TH` toward parity from below at low thresholds (an open gate taxes spread capture), but at `TI_TH` 14–16 with one-sided pull (mode 2, `TI_IMB` 0.8) a **rare** burst veto (34 activations / 0.6 % of validation updates with th 16; 57 / 0.8 % at th 12) flips above parity. The winning region is a plateau: th ∈ {14, 16} × imb ∈ {0.7, 0.8} × slow ∈ {20 s, 30 s} all sit at or above +56, and th14/imb0.8 and th16/imb0.8 select the identical event set (equal totals). Both pull-all (mode 1) and long holds (`TI_HOLD_US` ≥ 0.5 s) are consistently negative — the value is in the fast, one-sided veto, not in general risk-off.

Honesty notes: +211 is +0.12 % of parity — within fold noise. The runner is deterministic, so the fold differences are tape-specific facts, not sampling error in the run itself, but the registered selection criterion counts folds **strictly** above the reference: th 16 / imb 0.8 wins 3/5 (folds 2 and 5 tie exactly at 52505 and 24831), so it fails the ≥ 4/5 rule. The identical totals of the top configs (th 14 and 16 at imb 0.8) confirm the gate fires on a tiny event set (34 activations across 5 folds) — the delta is a handful of fills. Stage-2/3 were run only in the near-off corner the stage-1 gradient pointed to; no validation/test data was opened.

**Decision: archive.** `strategy_ifj.py` defaults ship with `TI_MODE 0` (byte-equivalent IFJ, remote 173027, parity run `20261107T220240800515Z-4c960f6687ae` recorded in `sweep/ifj_archive_parity_remote.jsonl`). The tested gated option — `TI_MODE 2, TI_WIN_US 500_000, TI_SLOW_US 30_000_000, TI_TH 16.0, TI_IMB 0.8, TI_HOLD_US 0`, fold run `20261107T215444784913Z-1efc578960b1`, total 173238 — stays available via runner parameter override but is not promoted.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:35 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 21:38 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | r2vol gate implemented, stage0 + stage1 sweep (38 runs) | negative: best 103822 vs 103573, 3/5 folds |
| 2026-11-07 21:45 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Pivot 2: ported gate to IFJ, parity 173027 exact, IFJ stage1 sweep (35) | all ≤ parity, gradient toward rare-veto corner |
| 2026-11-07 22:55 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | IFJ stage2 (11) + stage3 (10) near-off corner | mode 2, win 0.5 s, imb 0.8, th 16: 173238 (+211), penalty 250 — but 3/5 folds strictly above ⇒ below criterion |
| 2026-11-07 23:05 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Team-lead correction: strict fold comparison ⇒ **archive**; defaults reverted to TI_MODE 0 (parity 173027) | archived |
