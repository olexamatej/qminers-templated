# r2-20261107-201000z-inv-sizing — Inventory-aware quote sizing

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
| ID / round | r2-20261107-201000z-inv-sizing / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-inv-sizing` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-inv-sizing/strategy.py` (local hb5_r2ref line, history) and `strategy_r2vol.py` (frozen candidate on the team r2vol baseline) on the experiment branch |
| Decision | promote-candidate: `strategy_r2vol.py` frozen at SZ_RULE 1 / SIZE_EXTRA 100 / MIN_LOT 25 / EDGE2 1.0 — remote walk-forward **104233.0** vs team target 103573 (runner `20261107T210101079921Z-c9cd878c861a`) |

Incremental mechanism on the R2 reference maker. One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

If quote size on the inventory-increasing side is capped at the remaining room (MAX_POS - side*inv, with a minimum lot) instead of a fixed 200 lots that flips the position between cap edges, walk-forward PnL improves.

- Motivation from earlier evidence: Parent diagnosis: HB5 sits at |inv| >= 95 for 55-60% of the time and most passive fills flip the position edge to edge; inventory carry is negative in every block.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Implemented as class-constant overlays that default OFF (parity proven both locally and remotely: `params {}` reproduces the reference fold-for-fold). Two files, two evaluation lines:

**`strategy.py`** — copy of [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) plus:
- `SZ_RULE` in `_side`: reducing side (sign·inv < 0) quotes `|inv| + SIZE_EXTRA` lots so a full fill lands near zero instead of flipping to the opposite cap edge; increasing side quotes the remaining room `MAX_POS − side·inv` capped by ORDER_SIZE, **skipped entirely when room < MIN_LOT**. Both clamped by the existing exposure cap, so worst-case inventory never exceeds the band any more than before.
- `GUARD_MODIFY` in `_guard`: when a fill shrinks the same-side room, shrink the newest resting quote in place with `modify_order` (keeps queue priority of the kept remainder) when it alone covers the excess; cancel only when the whole order must go. A refused modify refreshes the tracked remaining size from the REJECTED event.

**`strategy_r2vol.py` (frozen candidate)** — same overlays ported onto the team baseline [hybrid_mm_hb5_r2vol.py](../../strategies/hybrid_mm_hb5_r2vol.py) (VG pull-all gate, MAX_POS 100, HB25 refit). `_features`/FEATS untouched as required by the remote fit adapter.

**Frozen constants** (strategy_r2vol.py): `SZ_RULE = 1`, `SIZE_EXTRA = 100`, `MIN_LOT = 25`, `EDGE2 = 1.0`, `GUARD_MODIFY = 0`. At MAX_POS 100, `SIZE_EXTRA = 100` makes the reducing-side formula equal the existing full-room clamp (verified byte-identical: `ex100ml0_e2` == `e2`), so the live change is exactly: *skip the inventory-increasing quote while remaining room < 25 lots*, plus the wider spread≥2 edge the combination selected with. Rationale: near the cap, the baseline re-quotes 1–24-lot increase-side orders at the touch; they sit behind ~1100-lot market queues, get hit exactly when the move continues through us, and contribute adverse fills without meaningful size. `GUARD_MODIFY` was an exact no-op on both tapes (the excess is never covered by one order) and is kept only for reference.

## 3. Results

### Local line (history, before the 20:55 UTC team pivot): `wf_sweep.py` on the HB8 runner plan, frozen weights, baseline 32702.87

Full records: [stage 1 sizing grid](sweep/stage1_sizing.jsonl) (12), [stage 2 MAX_POS × ORDER_SIZE × sizing](sweep/stage2_cap_size.jsonl) (21), [stage 3 neighbors](sweep/stage3_neighbors.jsonl) (4). 37 configs, within budget.

Stage 1 (MAX_POS 50, ORDER_SIZE 200): pure edge-to-zero sizing **hurts** — EXTRA 0 → 28.68–28.95k, EXTRA 25 → 31.49–31.73k, vs 32.70k off; parity probes (EXTRA 50/100 → identical to baseline) confirm the rule is a clean superset. `guardmod_only` = 32702.87 (no-op).

Stage 2 (totals; pos = positive folds): **nothing beat 32702.87 at any cap.**

| Config | Total | Pos | Penalty |
| --- | ---: | ---: | ---: |
| mp35_os{200,100}_off | 29970.87 | 4/5 | 245 |
| mp35_os50_off | 28706.87 | 4/5 | 245 |
| mp35_ex25ml25 / ex50ml25 | 29031.87 / 29037.87 | 4/5 | 245 |
| mp75_os200_off | 30349.87 | 4/5 | 495 |
| mp75_os100_off / os50_off | 29877.87 / 27277.87 | 4/5 | 445/395 |
| mp75_ex0ml25 / ex25ml25(=os100=gm) / ex50ml25 | 25107.87 / 27313.87 / 28204.87 | 3–4/5 | 395–495 |
| mp100_os200_off | 26772.87 | 3/5 | 495 |
| mp100_os100_off / os50_off | 26568.87 / 22621.87 | 3/5 | 395 |
| mp100_ex0ml25 / ex25ml25(=os100=gm) / ex50ml25 | 21522.87 / 22916.87 / 23822.87 | 3/5 | 395–495 |

Larger caps earn more in calm folds (mp100 fold5 20682) but lose far more in the crash fold (−21458 vs −6103 at cap 50); sizing does not fix it because the strategy instantly re-quotes the new adverse direction. ORDER_SIZE ≥ 100 never binds (room ≤ 85–200 under the caps tried); ORDER_SIZE 50 is worse.

Stage 3 (one authorized follow-up, MAX_POS 50): **MIN_LOT is a real lever and interacts with EDGE2** — `ex50ml35` 34269.87, `ex50ml50` 34782.87, `ex50ml25 + EDGE2 1.0` **35428.87** (+2726 vs baseline, 4/5, penalty 345). `ex75ml25` = 32850.87 (EXTRA saturates).

### Remote line (pivot target: beat 103573 = r2vol + EDGE2 1.0): remote CPU-node runner, per-fold HB25 refit

Full records with run ids: [stage 4](sweep/stage4_r2vol_remote.jsonl) (15), [stage 5](sweep/stage5_ml_remote.jsonl) (2), [frozen best solo record](remote/frozen-best.json). Parity: `parity_off` = **97133.0** (folds 29014 / 25885 / 13601 / 13091 / 15542 — exact), `e2` = 103573.0 (exact), `ex100ml0_e2` = `e2` byte-identical (reducing-side parity probe).

| Config (all on strategy_r2vol.py) | Total | Pos | Penalty | Folds |
| --- | ---: | ---: | ---: | --- |
| parity_off | 97133.00 | 5/5 | 250 | 29014 / 25885 / 13601 / 13091 / 15542 |
| ex0ml0 (no EDGE2) | 89725.00 | 5/5 | 250 | 28549 / 25622 / 12373 / 11427 / 11754 |
| ex50ml25 (no EDGE2) | 95546.00 | 5/5 | 250 | 28657 / 25738 / 13281 / 13296 / 14574 |
| e2 (= target) | 103573.00 | 5/5 | 400 | 29510 / 24763 / 13214 / 17586 / 18500 |
| ex0ml0_e2 | 100359.00 | 5/5 | 400 | 29063 / 24394 / 11960 / 16640 / 18302 |
| ex0ml25_e2 | 101440.00 | 5/5 | 400 | 29370 / 24387 / 11885 / 17655 / 18143 |
| ex0ml50_e2 | 99405.00 | 5/5 | 400 | 28466 / 24484 / 11487 / 17260 / 17708 |
| ex25ml25_e2 | 103982.00 | 5/5 | 400 | 29714 / 24506 / 13043 / 18303 / 18416 |
| ex25ml50_e2 | 101818.00 | 5/5 | 400 | 28807 / 24654 / 12502 / 17748 / 18107 |
| ex50ml25_e2 | 104142.00 | 5/5 | 400 | 29740 / 24631 / 13048 / 18289 / 18434 |
| ex50ml50_e2 | 101967.00 | 5/5 | 400 | 28815 / 24769 / 12470 / 17788 / 18125 |
| ex100ml0_e2 (≡ e2, parity) | 103573.00 | 5/5 | 400 | = e2 |
| **ex100ml15_e2** | 104165.00 | 5/5 | 400 | 29468 / 24774 / 13186 / 18228 / 18509 |
| **ex100ml25_e2 (frozen best)** | **104233.00** | **5/5** | **400** | **29740 / 24775 / 13069 / 18249 / 18400** |
| ex100ml35_e2 | 103335.00 | 5/5 | 400 | 29089 / 24792 / 13058 / 18083 / 18313 |
| ex100ml50_e2 | 102055.00 | 5/5 | 400 | 28853 / 24913 / 12491 / 17730 / 18068 |
| ex50ml25_gm_e2 (GUARD_MODIFY=1) | 104142.00 | 5/5 | 400 | = ex50ml25_e2 (exact no-op) |

Best vs target: **+660** (104233 vs 103573); penalty 400 ≤ target's 400. MIN_LOT profile at EDGE2 1.0, EXTRA 100: 0 → 103573, 15 → 104165, 25 → **104233**, 35 → 103335, 50 → 102055 — a broad 15–25 plateau, not knife-edge; SIZE_EXTRA direction saturates at 100 (25 → 50 → 100 improves monotonically, i.e. full-size reducing quotes win on this tape).

**What worked / failed.** Edge-to-zero reducing-side sizing failed on both tapes (it shrinks resting size at the touch and forfeits profitable passive flow); on the r2vol tape it is worse the more it cuts (EXTRA 0 < 25 < 50 < 100≈off). The **increase-side MIN_LOT skip is the surviving mechanism**, worth +660 on the remote r2vol line and +2.1k alone locally, but it **needs the EDGE2 1.0 wide-quote context** (without EDGE2 it is −1.6k…−7.4k). Attribution caution: MIN_LOT×EDGE2 interaction measured only at (0,0.5) and (25,1.0)/(50,1.0) local + the remote grid. GUARD_MODIFY: exact no-op everywhere (mechanism never triggers; deleted from the winning path but retained behind the flag). Remote refit protocol changes levels (97133 vs local-line numbers) but parity/equivalence probes make the remote comparisons internally sound.

**Decision: promote-candidate** — `strategy_r2vol.py` frozen (SZ_RULE 1, SIZE_EXTRA 100, MIN_LOT 25, EDGE2 1.0), official remote record `20261107T210101079921Z-c9cd878c861a` (job `8c081dd475274945a8216f0c0e10156a`), total 104233.0, penalty 400, 2770 fills, sampled drawdown 4741. Validation/test not opened. The local `experiment.py run` record was skipped per the team-lead pivot (20:55 UTC); the local-line candidate files (`strategy.py` frozen at SZ_RULE 1 / EXTRA 50 / MIN_LOT 25 / EDGE2 1.0, 35428.87 on the old plan) are kept as history.

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 ~20:15–20:35 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Local stages 1–2 (33 configs) on hb5_r2ref | sizing hurts at cap 50; nothing beats 32702.87 at caps 35–100 |
| 2026-11-07 ~20:45 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Local stage 3 neighbors (4) | MIN_LOT lever + EDGE2 combo → 35428.87 local plan |
| 2026-11-07 20:55–21:00 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Pivot: remote stages 4–5 (17) on r2vol | parity 97133 exact; best ex100ml25_e2 = 104233.0 |
| 2026-11-07 21:01 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Frozen-best solo remote record | 104233.0, run 20261107T210101079921Z-c9cd878c861a; promote-candidate |
