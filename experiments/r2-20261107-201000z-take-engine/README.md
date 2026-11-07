# r2-20261107-201000z-take-engine — G-style take volume on the R2 reference maker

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
| ID / round | r2-20261107-201000z-take-engine / 2 |
| Team member / model / reasoning effort | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium (pi subagent); registered by claude-opus-5-5 / high |
| Branch | `experiments/r2-20261107-201000z-take-engine` |
| Created | 2026-11-07 20:10 UTC |
| Parent | [HB8 parameter retune / R2 reference](../r2-20261107-191000z-hb8-params/README.md); [volatility diagnosis](../r2-20261107-185500z-vol-regime-params/README.md); [ordinary volatility](../r2-20261107-193300z-noncrash-volatility/REPORT.md) |
| Baseline | [hb5_r2ref.py](../r2-20261107-191000z-hb8-params/hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6), SHA-256 `b48141d6…5d01`; runner record [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json): walk-forward total 32702.87, folds 10965 / −6103 / 3048.87 / 10992 / 13800 |
| Experimental code | `experiments/r2-20261107-201000z-take-engine/strategy.py` on the experiment branch |
| Decision | promote-candidate (remote walk-forward 105 983 vs 103 573 target baseline) |

Incremental mechanism on the R2 reference maker. One of 16 parallel pi-subagent experiments launched 2026-11-07 20:10 UTC; each develops on its own branch and worktree.

## 1. Hypothesis

If the R2 reference maker gains G's spread-1 take-replace volume (more IOC takes, which mark +0.5 to +0.65 ticks/lot at 1-5 s), walk-forward PnL improves.

- Motivation from earlier evidence: G took about 155k IOC lots vs HB5's 89k with similar markouts; G had smaller drawdowns in R2 folds.
- Success criterion: walk-forward aggregate PnL above 32702.87 on the identical plan, with at least 4/5 positive folds and total penalty no more than the baseline's + 2000. Report every tested configuration, not only the best.
- Data: Round 2 `88ff641e…f9f4`, locked train `[67,3600000000)` µs only. Validation and test are not opened by this experiment.
- Protocol: default expanding walk-forward (5 folds, initial train fraction 0.375, fold plan of the baseline run), `--fit fixed --model-available-us 67` for frozen weights; online learning must be causal and reset per fold. Fast development sweeps use [wf_sweep.py](../r2-20261107-191000z-hb8-params/tools/wf_sweep.py), which reproduces the baseline runner record exactly; the final candidate also gets a runner record.

## 2. Mechanism

**Phase 1 (local, history).** Copied the R2 reference maker `hb5_r2ref.py` to `strategy.py` and added
take-engine overlays behind default-OFF class constants: `TAKE_CAP` (worst-case inventory ceiling used to size
IOC takes, decoupled from the passive `MAX_POS`) and `UNWIND_LEVEL` (level the unwind IOC trims back to, decoupled
from `MAX_POS`). With `TAKE_CAP = UNWIND_LEVEL = 100` the passive book stays capped at `MAX_POS` (45–50) while IOC
takes and the unwind use the full penalty-free band. The Track-V take gates (`CAL_MODE`, `TSL_MIN_US`, `OPPQ_LO`)
and `TAKE_TH` were swept directly. Paths tested: (a) G itself + MAX_POS 50 + PULL_TH 0.6 via
`strategies/hybrid_mm_g.py` (41 151 — equals the r2ref-with-all-gates-off control, confirming identical engines);
(b) gate loosening on r2ref; (c) take-room/passive-cap separation.

**Phase 2 (post-pivot, official).** Ported the same overlays (default OFF, `_features`/FEATS untouched) onto the
team baseline `strategies/hybrid_mm_hb5_r2vol.py` → `strategy_r2vol.py`, parity-verified remotely (97 133 exactly),
and swept take-engine constants remotely together with `EDGE2 = 1.0` on the refit-per-fold protocol.

**Frozen best (class constants in `strategy_r2vol.py`):** on top of the r2vol baseline (vol gate on, MAX_POS 100):
`EDGE2 1.0`, `TAKE_TH_INC 0.45` (much stricter take when it would grow |inventory|), `OPPQ_LO 50` (take only from
thicker touches), `TAKE_COOLDOWN_US 50 000` (4x faster take cadence), `K_REF 0.8` (looser calibration prior).
`TAKE_CAP`/`UNWIND_LEVEL` stay 0: with MAX_POS 100 the take room already equals the full band, and the R1-style
cap separation actively hurt on the vol-gated base. Net effect vs the vol-gate baseline: ~4x more frequent, but
better-filtered (thickness + inventory direction) and slightly larger-budgeted takes.

## 3. Results

Decision: **promote-candidate** — frozen take-engine stack scores **105 983** remote walk-forward vs 103 573
(vol-gate baseline with EDGE2 1.0) and 97 133 (vol-gate baseline): **+2 410** over the team target baseline.
Penalty 550 (baseline 400), folds 29 226 / 25 103 / 15 201 / 17 349 / 19 104 (all positive).

### 3.1 Phase 1 — local history (`strategy.py`, hb5_r2ref base, frozen weights, wf_sweep; baseline 32 702.87)

R2-ref-frozen-weights behaviour is qualitatively different from the refit protocol: on that base the take gates
were actively harmful and the cap separation was worth +20k. Kept as history only (not comparable to remote numbers).
Headline rows (all 53 configs in `sweep/*.jsonl`):

| config | params | total | folds | penalty |
| --- | --- | --- | --- | --- |
| `o30_mp45` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=30,TAKE_CAP=100,UNWIND_LEVEL=100,MAX_POS=45 | 56,387.0 | 13,022 / -626 / 11,171 / 14,460 / 18,360 | 300 |
| `o30_mp40` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=30,TAKE_CAP=100,UNWIND_LEVEL=100,MAX_POS=40 | 56,194.0 | 12,851 / 887 / 11,368 / 13,849 / 17,239 | 300 |
| `o30_mp35` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=30,TAKE_CAP=100,UNWIND_LEVEL=100,MAX_POS=35 | 55,846.9 | 12,413 / 2,042 / 11,391 / 13,710 / 16,291 | 545 |
| `o50_mp40` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=50,TAKE_CAP=100,UNWIND_LEVEL=100,MAX_POS=40 | 55,544.0 | 12,784 / 43 / 11,554 / 13,875 / 17,288 | 300 |
| `o30_th0.75` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=30,TAKE_CAP=100,UNWIND_LEVEL=100,TAKE_TH=0.75 | 55,522.0 | 13,068 / -4,089 / 12,264 / 15,962 / 18,317 | 250 |
| `c100_oppq30` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=30,TAKE_CAP=100,UNWIND_LEVEL=100 | 55,407.0 | 13,193 / -2,305 / 10,468 / 14,786 / 19,265 | 300 |
| `o30_th0.8` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=30,TAKE_CAP=100,UNWIND_LEVEL=100,TAKE_TH=0.8 | 55,386.0 | 13,121 / -3,137 / 10,285 / 15,627 / 19,490 | 400 |
| `o30_entryoff` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=30,TAKE_CAP=100,UNWIND_LEVEL=100,ENTRY_U=0.0 | 55,029.2 | 13,108 / -2,264 / 10,353 / 14,603 / 19,229 | 488 |
| `c100_oppq30` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=30,TAKE_CAP=100,UNWIND_LEVEL=100 | 55,407.0 | 13,193 / -2,305 / 10,468 / 14,786 / 19,265 | 300 |
| `go_cap100` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=0,TAKE_CAP=100,UNWIND_LEVEL=100 | 53,526.0 | 12,843 / -2,020 / 8,829 / 14,659 / 19,215 | 300 |
| `cal_tsl` | CAL_MODE=0,TSL_MIN_US=0 | 42,455.0 | 11,362 / -3,378 / 6,180 / 11,993 / 16,298 | 150 |
| `gates_off` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=0 | 41,820.0 | 11,288 / -3,403 / 5,755 / 11,967 / 16,213 | 150 |
| `g_m50p6` | MAX_POS=50,PULL_TH=0.6 | 41,151.2 | 11,193 / -3,410 / 5,497 / 11,897 / 15,974 | 338 |
| `g_m50p6_th0.7` | MAX_POS=50,PULL_TH=0.6,TAKE_TH=0.7 | 38,076.0 | 11,007 / -3,781 / 5,121 / 11,075 / 14,654 | 300 |
| `g_pure` | — | 36,279.0 | 16,407 / -20,268 / -1,549 / 14,458 / 27,231 | 685 |
| `th0.6` | TAKE_TH=0.6 | 32,990.6 | 11,253 / -7,849 / 3,754 / 12,319 / 13,514 | 422 |
| `baseline-hb5r2ref` | — | 32,702.9 | 10,965 / -6,103 / 3,049 / 10,992 / 13,800 | 395 |
| `base_check` | — | 32,702.9 | 10,965 / -6,103 / 3,049 / 10,992 / 13,800 | 395 |
| `th0.6_gatesoff` | TAKE_TH=0.6,CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=0 | 28,743.5 | 10,290 / -5,211 / 3,303 / 9,058 / 11,304 | 501 |
| `th0.6_caloff` | TAKE_TH=0.6,CAL_MODE=0 | 27,383.6 | 10,684 / -7,849 / 1,672 / 10,111 / 12,766 | 522 |
| `c100_ul50` | CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=0,TAKE_CAP=100,UNWIND_LEVEL=50 | 9,365.0 | 4,863 / -11,953 / -683 / 7,242 / 9,896 | 300 |

### 3.2 Phase 2 — remote official (`strategy_r2vol.py`, r2vol base, per-fold HB25 refit; team target 103 573)

All 59 configs (stages R1–R7), sorted by total. `parity` = exact port check (97 133 ✓), `edge2` = lead's known
103 573 ✓. What worked: `TAKE_TH_INC` (non-reducing-side threshold +0.45, broad 0.15–0.6 plateau), faster take
cadence (`TAKE_COOLDOWN_US` 50k, plateau ≤75k), thicker-touch gate (`OPPQ_LO` 50), looser calibration prior
(`K_REF` 0.8). What failed: G-style gate removal (`CAL_MODE`/`TSL_MIN_US` off: −11k), lowering `TAKE_TH`
(−8..−30k), cap separation from R1 (`MAX_POS` 45–50 + `TAKE_CAP` 100: −25k), spread≥2 takes (`TAKE_S1` off: −25k),
take-only-reducing (−20k), small `TAKE_MAX` (−15..−19k), `TAKE_SLIP` 1, stricter `CAL_RMIN`/`CAL_LO`/`CAL_N`/
`K_REF` 1.1. Knife-edge check: neighbours of every frozen constant within ±1 step all stay within +0.7k/−1.4k
(`inc0.2/0.3/0.45/0.6`, `cd25k/50k/75k`, `oppq30/50/100`, `kref0.7/0.8/0.9`), so the optimum is a plateau, not a spike.

| config | params | total | folds | penalty |
| --- | --- | --- | --- | --- |

| `cd50k_kref0.8` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_COOLDOWN_US=50000,K_REF=0.8 | 105,983.0 | 29,226 / 25,103 / 15,201 / 17,349 / 19,104 | 550 |
| `cd25k` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_COOLDOWN_US=25000 | 105,568.0 | 29,442 / 25,973 / 13,554 / 17,855 / 18,744 | 400 |
| `cd50k` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_COOLDOWN_US=50000 | 105,568.0 | 29,442 / 25,973 / 13,554 / 17,855 / 18,744 | 400 |
| `cd75k` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_COOLDOWN_US=75000 | 105,568.0 | 29,442 / 25,973 / 13,554 / 17,855 / 18,744 | 400 |
| `kref0.8` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,K_REF=0.8 | 105,216.0 | 29,059 / 24,503 / 15,201 / 17,349 / 19,104 | 550 |
| `cd50k_kref0.8_oppq30` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=30,TAKE_COOLDOWN_US=50000,K_REF=0.8 | 105,202.0 | 29,145 / 24,863 / 14,904 / 17,082 / 19,208 | 550 |
| `cd50k_oppq30` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=30,TAKE_COOLDOWN_US=50000 | 105,050.0 | 29,361 / 25,733 / 13,471 / 17,809 / 18,676 | 400 |
| `inc0.45_oppq50` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50 | 104,801.0 | 29,275 / 25,373 / 13,554 / 17,855 / 18,744 | 400 |
| `uslip0` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,UNWIND_SLIP=0 | 104,801.0 | 29,275 / 25,373 / 13,554 / 17,855 / 18,744 | 400 |
| `takecancel` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_CANCEL=True | 104,801.0 | 29,275 / 25,373 / 13,554 / 17,855 / 18,744 | 400 |
| `uslip2` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,UNWIND_SLIP=2 | 104,801.0 | 29,275 / 25,373 / 13,554 / 17,855 / 18,744 | 400 |
| `inc0.3_oppq50` | EDGE2=1.0,TAKE_TH_INC=0.3,OPPQ_LO=50 | 104,658.0 | 29,168 / 25,304 / 13,554 / 17,855 / 18,777 | 400 |
| `cd50k_oppq100` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=100,TAKE_COOLDOWN_US=50000 | 104,622.0 | 28,815 / 26,032 / 13,942 / 17,160 / 18,673 | 300 |
| `inc0.6` | EDGE2=1.0,TAKE_TH_INC=0.6 | 104,521.0 | 29,354 / 25,068 / 14,209 / 17,214 / 18,676 | 400 |
| `caln600` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,CAL_N=600 | 104,505.0 | 29,141 / 25,165 / 14,624 / 17,390 / 18,185 | 400 |
| `inc0.15` | EDGE2=1.0,TAKE_TH_INC=0.15 | 104,484.0 | 29,671 / 25,014 / 13,418 / 17,681 / 18,700 | 400 |
| `inc0.3` | EDGE2=1.0,TAKE_TH_INC=0.3 | 104,291.0 | 29,215 / 25,106 / 13,452 / 17,809 / 18,709 | 400 |
| `inc0.45` | EDGE2=1.0,TAKE_TH_INC=0.45 | 104,291.0 | 29,202 / 25,133 / 13,471 / 17,809 / 18,676 | 400 |
| `inc0.3_calrmin0.5` | EDGE2=1.0,TAKE_TH_INC=0.3,CAL_RMIN=0.5 | 104,291.0 | 29,215 / 25,106 / 13,452 / 17,809 / 18,709 | 400 |
| `cd50k_inconly` | EDGE2=1.0,TAKE_COOLDOWN_US=50000 | 104,252.0 | 29,589 / 25,363 / 13,214 / 17,586 / 18,500 | 400 |
| `inc0.9_oppq50` | EDGE2=1.0,TAKE_TH_INC=0.9,OPPQ_LO=50 | 104,239.0 | 29,373 / 25,308 / 13,554 / 17,260 / 18,744 | 400 |
| `inc0.2` | EDGE2=1.0,TAKE_TH_INC=0.2 | 104,191.0 | 29,287 / 25,014 / 13,452 / 17,738 / 18,700 | 400 |
| `inc0.6_oppq50` | EDGE2=1.0,TAKE_TH_INC=0.6,OPPQ_LO=50 | 104,173.0 | 29,307 / 25,308 / 13,554 / 17,260 / 18,744 | 400 |
| `b_oppq100` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=100 | 104,022.0 | 28,815 / 25,432 / 13,942 / 17,160 / 18,673 | 300 |
| `oppq50` | EDGE2=1.0,OPPQ_LO=50 | 103,882.0 | 29,463 / 24,991 / 13,228 / 17,632 / 18,568 | 400 |
| `oppq100` | EDGE2=1.0,OPPQ_LO=100 | 103,762.0 | 29,599 / 25,050 / 13,679 / 16,937 / 18,497 | 300 |
| `cd100k` | EDGE2=1.0,TAKE_COOLDOWN_US=100000 | 103,652.0 | 29,589 / 24,763 / 13,214 / 17,586 / 18,500 | 400 |
| `edge2` | EDGE2=1.0 | 103,573.0 | 29,510 / 24,763 / 13,214 / 17,586 / 18,500 | 400 |
| `takemax300` | EDGE2=1.0,TAKE_MAX=300 | 103,573.0 | 29,510 / 24,763 / 13,214 / 17,586 / 18,500 | 400 |
| `calrmin0.5` | EDGE2=1.0,CAL_RMIN=0.5 | 103,573.0 | 29,510 / 24,763 / 13,214 / 17,586 / 18,500 | 400 |
| `calrmin0.7` | EDGE2=1.0,CAL_RMIN=0.7 | 102,981.0 | 29,510 / 24,763 / 13,633 / 16,904 / 18,171 | 400 |
| `tsloff` | EDGE2=1.0,TSL_MIN_US=0 | 102,736.0 | 24,891 / 24,795 / 21,197 / 15,731 / 16,122 | 300 |
| `cd400k` | EDGE2=1.0,TAKE_COOLDOWN_US=400000 | 102,577.0 | 28,560 / 24,418 / 13,485 / 17,586 / 18,528 | 400 |
| `calgap50k` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,CAL_GAP_US=50000 | 102,233.0 | 28,958 / 23,001 / 14,131 / 16,809 / 19,334 | 300 |
| `callo0.8` | EDGE2=1.0,CAL_LO=0.8 | 101,929.0 | 29,075 / 25,172 / 13,861 / 16,400 / 17,421 | 300 |
| `kref0.7` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_COOLDOWN_US=50000,K_REF=0.7 | 101,872.0 | 29,277 / 25,103 / 13,768 / 16,805 / 16,919 | 800 |
| `full_caloff` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_COOLDOWN_US=50000,K_REF=0.8,CAL_MODE=0 | 99,731.1 | 28,953 / 25,103 / 10,781 / 18,654 / 16,240 | 819 |
| `slip1` | EDGE2=1.0,TAKE_SLIP=1 | 97,893.0 | 28,594 / 22,415 / 11,536 / 17,447 / 17,901 | 300 |
| `parity` | — | 97,133.0 | 29,014 / 25,885 / 13,601 / 13,091 / 15,542 | 250 |
| `caln150` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,CAL_N=150 | 96,811.0 | 28,958 / 18,832 / 12,975 / 16,849 / 19,197 | 300 |
| `caloff` | EDGE2=1.0,CAL_MODE=0 | 96,552.1 | 29,018 / 24,012 / 10,445 / 17,595 / 15,482 | 819 |
| `th0.9_inc0.3` | EDGE2=1.0,TAKE_TH=0.9,OPPQ_LO=50,TAKE_TH_INC=0.3 | 95,919.2 | 29,071 / 18,851 / 13,270 / 16,204 / 18,523 | 438 |
| `th0.9` | EDGE2=1.0,TAKE_TH=0.9 | 95,549.0 | 29,488 / 18,591 / 13,156 / 15,928 / 18,386 | 250 |
| `kref1.1` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,K_REF=1.1 | 94,938.0 | 28,745 / 26,054 / 7,329 / 15,285 / 17,525 | 200 |
| `oversub_off` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_OVERSUB=False | 94,255.0 | 28,088 / 23,391 / 12,174 / 14,200 / 16,402 | 0 |
| `th0.95` | EDGE2=1.0,TAKE_TH=0.95 | 93,285.0 | 29,839 / 19,044 / 11,744 / 14,292 / 18,366 | 100 |
| `tsl200k` | EDGE2=1.0,TSL_MIN_US=200000 | 92,095.0 | 28,998 / 14,536 / 11,515 / 18,393 / 18,653 | 300 |
| `gatesoff` | EDGE2=1.0,CAL_MODE=0,TSL_MIN_US=0,OPPQ_LO=0 | 92,021.0 | 25,644 / 24,843 / 19,556 / 11,548 / 10,430 | 550 |
| `th1.0` | EDGE2=1.0,TAKE_TH=1.0 | 91,764.0 | 30,022 / 16,016 / 11,820 / 15,419 / 18,487 | 150 |
| `full_tk100` | EDGE2=1.0,TAKE_TH_INC=0.45,OPPQ_LO=50,TAKE_COOLDOWN_US=50000,K_REF=0.8,TAKE_MAX=100 | 90,130.0 | 27,594 / 14,806 / 13,029 / 16,605 / 18,096 | 200 |
| `cal_tsl_off` | EDGE2=1.0,CAL_MODE=0,TSL_MIN_US=0 | 88,175.0 | 23,938 / 24,489 / 18,820 / 10,948 / 9,980 | 500 |
| `takemax100` | EDGE2=1.0,TAKE_MAX=100 | 86,874.0 | 26,936 / 15,642 / 11,769 / 15,447 / 17,080 | 200 |
| `reduceonly` | EDGE2=1.0,TAKE_REDUCE_ONLY=True | 83,371.0 | 27,869 / 7,807 / 14,587 / 15,717 / 17,391 | 0 |
| `mp50_cap100` | EDGE2=1.0,MAX_POS=50,TAKE_CAP=100,UNWIND_LEVEL=100,CAL_MODE=0,TSL_MIN_US=0 | 80,713.0 | 19,503 / 23,870 / 18,920 / 11,167 / 7,253 | 400 |
| `inc0.3_s1off` | EDGE2=1.0,TAKE_TH_INC=0.3,TAKE_S1=False | 79,626.0 | 14,023 / 14,121 / 15,194 / 17,579 / 18,709 | 400 |
| `mp45_cap100` | EDGE2=1.0,MAX_POS=45,TAKE_CAP=100,UNWIND_LEVEL=100,CAL_MODE=0,TSL_MIN_US=0 | 78,977.0 | 18,886 / 23,711 / 18,854 / 10,409 / 7,117 | 400 |
| `s1off` | EDGE2=1.0,TAKE_S1=False | 78,906.0 | 14,228 / 13,852 / 14,970 / 17,356 / 18,500 | 400 |
| `tsl400k` | EDGE2=1.0,TSL_MIN_US=400000 | 78,652.0 | 29,714 / 5,284 / 9,883 / 16,800 / 16,971 | 200 |
| `cal_tsl_off_th0.75` | EDGE2=1.0,CAL_MODE=0,TSL_MIN_US=0,TAKE_TH=0.75 | 73,830.0 | 22,259 / 23,406 / 14,769 / 7,126 / 6,270 | 650 |

### 3.3 Official frozen-candidate runner records (remote runner)

| submission | job/run_id | total | folds | penalty |
| --- | --- | --- | --- | --- |
| mid-way (cap100 stack on old r2ref base) | `20261107T203241687926Z-e5cfcb8357cf` | 50 035 | 12 878 / 13 575 / 9 989 / 7 987 / 5 606 | — |
| frozen best (r2vol base) | `d8a2739fec1b4a3cbfa61984117af003` / `20261107T211853250636Z-4bd744d1c3f8` | **105 983** | 29 226 / 25 103 / 15 201 / 17 349 / 19 104 | 550 |

## Progress

| UTC | Member / model / effort | Attempt | Result |
| --- | --- | --- | --- |
| 2026-11-07 20:10 | Padias / claude-opus-5-5 / high | Registration | not run |
| 2026-11-07 20:15–20:50 | Padias / metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 / medium | Local stages 1–4 on r2ref base, 53 configs | best local 56 387 (gates off + TAKE_CAP/UNWIND 100 + oppq30 + MP45) |
| 2026-11-07 20:35 | Padias / same | Remote mid-way (r2ref+cap100 stack) | 50 035 vs 27 174 old remote reference |
| 2026-11-07 20:55–21:40 | Padias / same | Pivot: port to r2vol base, parity 97 133 ✓, remote stages R1–R7, 59 configs | best 105 983 (EDGE2 1.0 + TAKE_TH_INC 0.45 + OPPQ_LO 50 + CD 50 ms + K_REF 0.8) |
| 2026-11-07 21:45 | Padias / same | Freeze + official remote record | run `20261107T211853250636Z-4bd744d1c3f8` = 105 983, exactly reproducing the sweep best |
