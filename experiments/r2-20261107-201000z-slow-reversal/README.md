# r2-20261107-201000z-slow-reversal — Slow 30 s reversal as inventory target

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
| ID / round | r2-20261107-201000z-slow-reversal / 2 |
| Team member / model / reasoning effort | Padias / cerit/qwen3.8-flash-next / medium; registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-slow-reversal` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-slow-reversal/strategy_r2vol.py` on the experiment branch |
| Decision | archive (mechanism); 103573 reference record confirmed |

Incremental mechanism on the R2 reference maker. One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

If a causal 30 s move-reversal signal sets a small inventory target that the maker skews toward, combined with the fast forecast, walk-forward PnL improves.

- Motivation from earlier evidence: Noncrash report: reversing a 30 s move gives +0.230 tick next-5 s mean return in R2 (vs +0.047 in R1); too small to cross, plausible as passive inventory bias.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

Implemented in `strategy_r2vol.py` (copy of the team baseline `strategies/hybrid_mm_hb5_r2vol.py`, remote walk-forward 97133; 103573 with EDGE2 1.0). The whole mechanism lives in the quoting path behind default-off class constants; `_features`/`FEATS` are byte-identical to the baseline so the remote runner's per-fold HB25 refit stays valid. Parity with `params {}` reproduced **97133** exactly (run `20261107T211300769543Z-9db47a4041d5`).

Causal slow move `M`, computed online and reset per fold:

- `REV_MODE = 1` (main form): episode move `M = mid_at_gate_release − mid_at_gate_on` using the existing VG volatility-gate state; the signal is active for `REV_HOLD_US` after the gate releases.
- `REV_MODE = 2`: plain trailing mid move over `REV_WIN_US` (15/30/60 s), always active.

Three usage forms (composable, all default 0 = off):

| Constant | Form |
| --- | --- |
| `REV_K`, `REV_TGT`, `REV_SK` | Target `T = clip(−REV_K·M, ±REV_TGT)` lots, applied only when `|M| ≥ REV_MIN` ticks; price skew `fair += REV_SK·(T − inv)/MAX_POS`. |
| `REV_CAP = 1` | Exposure lean instead of price move: while active, the cap on the side against the target shrinks to `MAX_POS − |T|`. |
| `REV_PU` | Forecast term: `pred += REV_PU·M` while active (drives PULL_TH / ENTRY / TAKE and the quoting side; inserted after the FAIR_K term so it does not shift fair directly). |

Frozen config: all REV constants off, `EDGE2 = 1.0` (the best walk-forward total measured in this experiment — see below).

## 3. Results

Protocol (after the 20:55/21:10 UTC pivot): every configuration evaluated on the remote CPU-node runner via `qminers-remote-sweep` (5 expanding folds on Round 2 train, forecast refit per fold, `--inflight 3`, 60 remote runs total, all recorded in [`sweep/`](sweep/)). Local `wf_sweep` runs were used only for crash-debugging (frozen-weight protocol, not comparable). Reference to beat: **103573** = baseline + EDGE2 1.0 (folds 29510 / 24763 / 13214 / 17586 / 18500); baseline-with-EAGE2-off parity reproduced exactly at 97133, and the EDGE2 1.0 reference run reproduced 103573 exactly (`20261107T211300696109Z-c74189d9415f`).

### Remote walk-forward, all 60 configurations (descending total)

| Name | Total | Folds (PnL) | Penalty | Params |
| --- | --- | --- | --- | --- |
| edge2_1_ref | 103573.0 | 29510 / 24763 / 13214 / 17586 / 18500 | 400 | EDGE2=1 |
| frozen_best | 103573.0 | 29510 / 24763 / 13214 / 17586 / 18500 | 400 | all off |
| cap_h5_t50 | 103446.0 | 29506 / 24765 / 13090 / 17570 / 18515 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=5s |
| cap_h15_t50_k1 | 103257.0 | 29507 / 24798 / 12862 / 17560 / 18530 | 400 | EDGE2=1, REV_MODE=1, REV_K=1, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=15s |
| m1_h3_sk15_min4 | 103146.0 | 29262 / 24757 / 13905 / 16653 / 18569 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=3s, REV_MIN=4 |
| cap_h15_t25 | 103014.0 | 29510 / 24790 / 12776 / 17546 / 18392 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=25, REV_SK=0, REV_CAP=1, REV_HOLD_US=15s |
| cap_h15_t50_min4 | 102954.0 | 29503 / 24813 / 12547 / 17521 / 18570 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=15s, REV_MIN=4 |
| cap_h15_t50 | 102798.0 | 29503 / 24815 / 12547 / 17521 / 18412 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=15s |
| cap_h15_t75 | 102765.0 | 29478 / 24825 / 12544 / 17506 / 18412 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=75, REV_SK=0, REV_CAP=1, REV_HOLD_US=15s |
| cap_h30_t25 | 102665.0 | 29535 / 24765 / 12720 / 17424 / 18221 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=25, REV_SK=0, REV_CAP=1, REV_HOLD_US=30s |
| m1_h2_sk15_min4 | 102583.0 | 29519 / 24757 / 13381 / 16661 / 18265 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=2s, REV_MIN=4 |
| m1_h2_sk40_min4 | 102583.0 | 29519 / 24757 / 13381 / 16661 / 18265 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=40, REV_HOLD_US=2s, REV_MIN=4 |
| cap_h15_t50_k10 | 102580.0 | 29487 / 24816 / 12444 / 17463 / 18370 | 400 | EDGE2=1, REV_MODE=1, REV_K=10, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=15s |
| pu_h5_p02 | 102504.0 | 29352 / 24416 / 13005 / 17220 / 18511 | 350 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_PU=-0.02, REV_HOLD_US=5s |
| cap_h15_t50_mom | 102497.0 | 29479 / 24671 / 12593 / 17492 / 18262 | 400 | EDGE2=1, REV_MODE=1, REV_K=-3, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=15s |
| cap_h30_t50_min4 | 102428.0 | 29543 / 24788 / 12479 / 17350 / 18268 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=30s, REV_MIN=4 |
| m1_h2_sk15_min0 | 102416.0 | 29519 / 24757 / 13381 / 16494 / 18265 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=2s |
| m1_h2_sk40_min0 | 102416.0 | 29519 / 24757 / 13381 / 16494 / 18265 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=40, REV_HOLD_US=2s |
| m1_h5_mom_kneg3_min4 | 102348.0 | 29393 / 24499 / 13577 / 16562 / 18317 | 400 | EDGE2=1, REV_MODE=1, REV_K=-3, REV_TGT=50, REV_SK=15, REV_HOLD_US=5s, REV_MIN=4 |
| cap_h30_t50 | 102246.0 | 29543 / 24790 / 12479 / 17350 / 18084 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=30s |
| m1_h5_sk15_min8 | 102216.0 | 29305 / 24557 / 13454 / 16380 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=5s, REV_MIN=8 |
| m1_h5_sk40_min8 | 102216.0 | 29305 / 24557 / 13454 / 16380 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=40, REV_HOLD_US=5s, REV_MIN=8 |
| m1_h5_sk15_min4 | 102199.0 | 29305 / 24557 / 13454 / 16363 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk40_min4 | 102199.0 | 29305 / 24557 / 13454 / 16363 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=40, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk25_min4 | 102199.0 | 29305 / 24557 / 13454 / 16363 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=25, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk40_min4_t25 | 102168.0 | 29336 / 24463 / 13486 / 16363 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=25, REV_SK=40, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk8_min4 | 102155.0 | 29305 / 24557 / 13410 / 16363 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=8, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk15_min4_k15 | 102119.0 | 29336 / 24557 / 13477 / 16363 / 18386 | 400 | EDGE2=1, REV_MODE=1, REV_K=1.5, REV_TGT=50, REV_SK=15, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk15_min4_k10 | 102071.0 | 29305 / 24557 / 13193 / 16496 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=10, REV_TGT=50, REV_SK=15, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk15_min4_t100 | 102048.0 | 29305 / 24563 / 13297 / 16363 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=100, REV_SK=15, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk40_min4_t100 | 102048.0 | 29305 / 24563 / 13297 / 16363 / 18520 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=100, REV_SK=40, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h5_sk15_min4_t25 | 102034.0 | 29336 / 24463 / 13486 / 16363 / 18386 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=25, REV_SK=15, REV_HOLD_US=5s, REV_MIN=4 |
| cap_h30_t100 | 102018.0 | 29493 / 24726 / 12398 / 17335 / 18066 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=100, REV_SK=0, REV_CAP=1, REV_HOLD_US=30s |
| m1_h5_sk15_min2 | 101941.0 | 29305 / 24557 / 13454 / 16363 / 18262 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=5s, REV_MIN=2 |
| m1_h5_sk40_min2 | 101941.0 | 29305 / 24557 / 13454 / 16363 / 18262 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=40, REV_HOLD_US=5s, REV_MIN=2 |
| pu_h5_p05 | 101892.0 | 29192 / 24363 / 12377 / 17177 / 18783 | 350 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_PU=-0.05, REV_HOLD_US=5s |
| pu_h5_p05_min4 | 101892.0 | 29192 / 24363 / 12377 / 17177 / 18783 | 350 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_PU=-0.05, REV_HOLD_US=5s, REV_MIN=4 |
| m1_h10_sk15_min4 | 101691.0 | 29382 / 24573 / 12893 / 16212 / 18631 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=10s, REV_MIN=4 |
| pu_h5_p10 | 101552.0 | 29192 / 24363 / 12260 / 16954 / 18783 | 350 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_PU=-0.1, REV_HOLD_US=5s |
| m1_h5_mom_kneg3 | 101388.0 | 29393 / 24186 / 13577 / 16173 / 18059 | 400 | EDGE2=1, REV_MODE=1, REV_K=-3, REV_TGT=50, REV_SK=15, REV_HOLD_US=5s |
| m1_k3_sk15_t50_h5 | 101239.0 | 29305 / 24244 / 13454 / 15974 / 18262 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=5s |
| m1_h10_sk15_min2 | 101231.0 | 29382 / 24573 / 12893 / 16212 / 18171 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=10s, REV_MIN=2 |
| cap_h60_t50 | 100785.0 | 29295 / 24631 / 11617 / 17333 / 17909 | 450 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=0, REV_CAP=1, REV_HOLD_US=60s |
| pu_h5_mom_p05 | 100371.0 | 28683 / 24563 / 11908 / 17202 / 18015 | 450 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_PU=0.05, REV_HOLD_US=5s |
| pu_h15_p05 | 99810.0 | 28968 / 24048 / 10921 / 17075 / 18798 | 350 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_PU=-0.05, REV_HOLD_US=15s |
| m1_k3_sk5_t50_h15 | 98849.0 | 29313 / 23605 / 12170 / 15790 / 17971 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=5, REV_HOLD_US=15s |
| m1_k3_sk40_t50_h15 | 98526.0 | 29268 / 23532 / 12069 / 15686 / 17971 | 450 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=40, REV_HOLD_US=15s |
| m1_k10_sk15_t50_h15 | 98456.0 | 29289 / 23460 / 11701 / 16110 / 17896 | 450 | EDGE2=1, REV_MODE=1, REV_K=10, REV_TGT=50, REV_SK=15, REV_HOLD_US=15s |
| m1_k3_sk15_t100_h15 | 98447.0 | 29161 / 23372 / 12195 / 15748 / 17971 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=100, REV_SK=15, REV_HOLD_US=15s |
| m1_k3_sk15_t50_h15 | 98310.0 | 29268 / 23383 / 11940 / 15748 / 17971 | 400 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=15s |
| m1_k3_sk15_t25_h15 | 98303.0 | 29197 / 23175 / 12390 / 15686 / 17855 | 450 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=25, REV_SK=15, REV_HOLD_US=15s |
| m1_k1_sk15_t50_h15 | 98178.0 | 29207 / 23241 / 12293 / 15700 / 17737 | 450 | EDGE2=1, REV_MODE=1, REV_K=1, REV_TGT=50, REV_SK=15, REV_HOLD_US=15s |
| cap_h15_t50_sk15 | 97757.0 | 29265 / 23439 / 11562 / 15570 / 17921 | 450 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_CAP=1, REV_HOLD_US=15s |
| parity_off | 97133.0 | 29014 / 25885 / 13601 / 13091 / 15542 | 250 | all off |
| m1_k3_sk15_t50_h60 | 83127.0 | 27093 / 20907 / 7413 / 13322 / 14392 | 300 | EDGE2=1, REV_MODE=1, REV_K=3, REV_TGT=50, REV_SK=15, REV_HOLD_US=60s |
| m2_w30_k3_sk5_t50 | 45438.7 | 17862 / 17075 / -2986 / 9574 / 3914 | 353 | EDGE2=1, REV_MODE=2, REV_K=3, REV_TGT=50, REV_SK=5, REV_WIN_US=30s |
| m2_w15_k3_sk15_t50 | 36514.7 | 13689 / 16119 / -2218 / 7872 / 1053 | 603 | EDGE2=1, REV_MODE=2, REV_K=3, REV_TGT=50, REV_SK=15, REV_WIN_US=15s |
| m2_w30_k3_sk15_t50 | 35896.7 | 10860 / 16194 / -1304 / 8892 / 1255 | 653 | EDGE2=1, REV_MODE=2, REV_K=3, REV_TGT=50, REV_SK=15, REV_WIN_US=30s |
| m2_w60_k3_sk15_t50 | 34852.7 | 14454 / 15569 / -3277 / 7643 / 464 | 453 | EDGE2=1, REV_MODE=2, REV_K=3, REV_TGT=50, REV_SK=15, REV_WIN_US=60s |
| m2_w30_k3_sk40_t50 | 34158.7 | 10954 / 15364 / -1725 / 8229 / 1337 | 553 | EDGE2=1, REV_MODE=2, REV_K=3, REV_TGT=50, REV_SK=40, REV_WIN_US=30s |

### Findings

- **Parity and references are exact.** Default constants = 97133 (organizer-visible baseline), `EDGE2 = 1.0` = 103573 — the reframed target is reproducible and its run record is here too.
- **Mode 2 (plain trailing reversal, always active) is catastrophic:** 34–45k vs 103.6k, one negative fold at every setting. An always-on −30 s reversal fights the fast forecast and the pull-all gate through the whole tape; the +0.23 tick/5 s post-move reversion edge is real only as a *conditional* bias, not as a standing target.
- **Mode 1 (post-gate-release reversal), price-skew form: inert-to-harmful.** All 15 hold/skew/threshold combinations landed 101.2–103.1k, i.e. 0.5–2.3 % below the EDGE2 1.0 reference. `REV_SK` had almost no effect (SK 8/15/25/40 gave bit-identical folds — floor/ceil of the quote price quantizes away a ≤0.4 tick fair shift at these edges), so the differences came from the `REV_MIN` filter mostly cancelling the mechanism (`REV_MIN = 8` → 102.2k, still below ref even at near-off).
- **Cap-lean form bites, but still loses.** Best was `REV_CAP 1, REV_K 3, TGT 50, HOLD 5 s` = **103446** (−127, −0.12 % vs ref, run `20261107T212329620426Z-5086ce0229ac`); longer holds and larger targets lose progressively more (HOLD 60 s → 100.8k). The loss concentrates in fold 3 (13214 → 12.4–13.1k), the crash-adjacent fold, i.e. restricting the wrong side right after a volatility episode costs more adverse-selection relief than the reversal capture pays.
- **Momentum probes (`REV_K < 0`) matched reversal, never beat it** (best 102.5k) — no sign that the post-release bias direction is wrong; the magnitude of any post-release drift is simply too small to lean against the fast model.
- **Forecast-term form (`REV_PU`) also loses at every tested gain** (best 102.5k at `PU = −0.02`; ±0.05/0.10 worse) — routing the slow signal through PULL/TAKE mostly perturbs rare IOC decisions and slightly de-pulls the wrong side.

### Decision

**archive.** The slow-reversal mechanism adds nothing on top of the volatility-gated HB5 in any of the three forms (fair skew, cap lean, forecast term), across 59 remote configurations; the best variant is within noise (−0.12 %) below the plain EDGE2 1.0 reference and below it on 3 of 5 folds. No REV variant is promoted; the constants stay in the file (default off) for reuse. The experiment's durable contributions are the two exact reference records: 97133 (parity) and **103573 confirmed twice** on the remote runner — frozen config `EDGE2 = 1.0`, REV off, official record run `20261107T213319979821Z-8f5c4eef6248` (folds 29510 / 24763 / 13214 / 17586 / 18500, penalty 400).

### History (pre-pivot local protocol, for reference only)

Original plan was incremental on `hb5_r2ref.py` (local `wf_sweep`, fixed Round 1 weights, baseline 32702.87). Superseded 21:10 UTC before any formal local sweep ran; local crash-debug parity of the r2vol copy was 96355 (frozen weights, not comparable to the remote 97133).


## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 21:20 | Padias / cerit/qwen3.8-flash-next / medium | Port to hybrid_mm_hb5_r2vol.py + REV_* constants (default off); local crash-debug parity 96355 (frozen-weight protocol) | ok |
| 2026-11-07 21:35 | Padias / cerit/qwen3.8-flash-next / medium | 60 remote configs across 4 stages + frozen record | archive; frozen best 103573 run 20261107T213319979821Z-8f5c4eef6248 |
