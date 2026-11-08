# r2-20261107-185500z-vol-regime-params — Round 2 loss diagnosis and HB5 parameter-only retune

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
| ID / round | r2-20261107-185500z-vol-regime-params / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-185500z-vol-regime-params` |
| Created | 2026-11-07 18:55 UTC |
| Parent | [Round 2 top three](../r2-20261107-183000z-top-three/README.md) (full-tape losses; its diagnostic follow-up was registered by gpt-6.1-sol at 18:48 UTC and is not superseded by this report) |
| Baseline | [HB5](../../strategies/hybrid_mm_hb5.py) SHA-256 `f2747b98…bd58`, unchanged constants and original Round 1 coefficients |
| Experimental code | HB5 source unchanged; only existing class constants are overridden per run |
| Decision | archive: parameter-only retune fails the pre-registered check; propose a volatility-gate mechanism follow-up |

## Diagnosis already observed (before this registration)

The user asked why HB5/V/G lose on Round 2 and whether a simple parameter adjustment suffices. An observation-only instrumented replay of unchanged HB5 and G over the full tape reproduced the recorded full runs exactly (HB5 −57925.74, G −10336.10; identical fills, volume, inventory, penalty). It sampled market-only touch, inventory, forecast and online calibration every 100 ms and recorded every fill.

- **Regime:** Round 2 1 s midpoint SD per 10-minute block is 1.3–6.0 ticks, versus 0.93 documented for Round 1 train. Mean spread is 1.1–1.5 ticks and mean touch queue is about 1100–1250 lots per side, similar to Round 1. Price range is about 9480–9945, including −363 ticks in [3600,4200) s.
- **Inventory:** HB5 sends 200-lot quotes under a 100-lot cap. Most passive fills flip the position from one band edge to the other. Mean |inventory| is about 77 in every block, and |inventory| ≥ 95 holds 55–60 % of the time.
- **Attribution (100 ms mid-marked):** inventory carry is negative in every 10-minute block, summing to about −383k for blocks 1–9. The residual spread/edge component is +28k to +48k per block, similar in scale to Round 1 profit rates. Most of the full-tape loss occurs in [3600,4200) (−90.6k) and [5400,6000) (−47.0k); train [0,3600) is +55.4k.
- **Fill markouts (HB5, quantity-weighted, market-only mid):** passive fills are +0.337 ticks/lot at 0.1 s, −0.129 at 1 s and −0.136 at 30 s. Takes are −0.285 at 0.1 s, +0.651 at 1 s and +0.984 at 30 s. The 30 s markouts (passive −163k, takes +106k) account for nearly all of the total.
- **Forecast still sorts fills:** passive fills with `side*pred > 0.1` make +0.156/lot at 1 s, neutral `|side*pred| ≤ 0.1` −0.205, and against `< −0.1` −0.613. The frozen Round 1 forecast's realized-on-predicted slope is 0.59 overall (tail slope 0.49), but nearly 0 in [3600,4200).

Interpretation (hypothesis, not proof): the quoting rule keeps both sides at the touch unless the forecast is strongly adverse. Round 2's larger moves make neutral and adverse passive fills cost more than the roughly half-tick entry edge.

## 1. Hypothesis

If HB5 quotes the touch only when the forecast supports the fill and/or caps inventory exposure, Round 2 PnL improves over HB5 using only existing constants. Candidate mechanisms are wider spread-1 edges, higher forecast skew, forecast pull, smaller size/cap, inventory skew, and take thresholds. The mechanism is avoiding neutral and adverse passive fills whose 1 s markout is negative at Round 2 volatility.

- Prediction target: unchanged HB5 forecast (1 s midpoint change), original Round 1 coefficients, no refit.
- Changes: only existing HB5 class constants; no code changes.
- **Success criterion ("simple adjustment is enough"):** the selected configuration (a) beats HB5 on train [67,3600e6) µs, (b) is positive on the check window [3600e6,6000e6) µs, (c) beats HB5 in at least 3 of the 4 check-window 10-minute blocks, and (d) is positive on the full continuous tape with penalty ≤ 5000. Failure of (b) or (d) means that parameter tuning is not enough; mechanism work is then needed.
- Data and exposure: Round 2 public CSV `88ff641e…f9f4`. The whole tape was already economically exposed (parent full replays and the diagnosis above, including per-block HB5 outcomes on the check window). Therefore, the check window is **not an untouched holdout**. It is only a window not used for parameter selection.

## Protocol

- **Selection data:** train [67, 3600000000) µs only, one continuous cold-start account per configuration, native engine, standard CLI settings (5 ms, depth 20, ±100 penalty-free, 1000 hard limit, 10000/s penalty). Report total, penalty, fills/volume and the six 10-minute block PnLs.
- **Sweep, stage 1 (one factor at a time around HB5):** EDGE_INC/EDGE_RED ∈ {(0.2,0.1) base, (0.4,0.3), (0.6,0.5), (0.8,0.7)}; EDGE2 ∈ {0.5 base, 1.0}; FAIR_K ∈ {0.5, 0.75 base, 1.0, 1.5}; MAX_POS ∈ {100 base, 50, 25}; ORDER_SIZE ∈ {200 base, 100, 50}; PULL_TH ∈ {0 base, 0.2, 0.4}; TAKE_TH ∈ {0 off, 0.6, 0.85 base, 1.2}; INV_SKEW ∈ {0 base, 0.003, 0.006}; STEP_TH ∈ {0 base, 0.3}. **Stage 2:** small factorial over the stage-1 improvers; total budget at most 80 train configurations. Every configuration and outcome is recorded.
- **Selection rule (fixed now):** maximum train PnL among configurations with at least 4 of 6 positive 10-minute train blocks and penalty ≤ HB5 train penalty + 2000. If tied within 2 %, choose the one with fewer changed constants.
- **Check:** only the selected configuration, the runner-up and HB5 run on [3600000000, 6000000000) µs (market-only prefix replay, cold strategy start) and on the full continuous tape. No further changes after the check; any later change is a new attempt recorded as such.
- Runner comparability: if a configuration passes, also run it through `experiment.py run` (default expanding walk-forward, `--fit auto`). This is comparable to the parent HB5 run `20261107T183344112005Z-a7af836057c5`.

## 2. Mechanism

Proposed, not yet verified: fair = mid + queue adjustment + FAIR_K·pred − INV_SKEW·inventory. The spread-1 bid is `floor(fair − edge)`, so a larger edge moves the quote one tick behind the touch unless the forecast is supportive. PULL_TH removes the side the forecast opposes. MAX_POS/ORDER_SIZE limit the flip size and carry. TAKE_TH controls IOC takes, which have positive 1 s markout here.

## 3. Results

### Pre-registered sweep and check, 2026-11-07 18:55–19:00 UTC

Measured with [tools/sweep.py](tools/sweep.py) on unchanged HB5 source (`f2747b98…bd58`), with class-constant overrides only. Native engine, standard CLI risk settings, one cold-start continuous account per configuration. Compact outputs: [stage 1](sweep/stage1_train.jsonl) (20 configurations), [stage 2](sweep/stage2_train.jsonl) (36), [check window](sweep/check_window.jsonl) and [full tape](sweep/check_full.jsonl). Configuration lists are kept beside them. In total, 56 train configurations were used, within the budget of 80.

**Stage 1 (train, HB5 base 55424, 4/6 positive blocks):** wider spread-1 edges are strongly worse: (0.4,0.3) 29679, (0.6,0.5) −6526, (0.8,0.7) −45554. INV_SKEW 0.003/0.006 also worsens PnL: 25811/−13281. TAKE_TH off gives 22989 and 1.2 gives 26238, so the 0.85 takes contribute about +32k. Improvers are PULL_TH 0.4 (67546) and 0.2 (65485), MAX_POS 50 (63752) and EDGE2 1.0 (59872). MAX_POS 25 gives 48488, but all 6 blocks are positive with zero penalty. FAIR_K, ORDER_SIZE and STEP_TH change PnL by ≤1.1k.

**Stage 2 (train factorial MAX_POS × PULL_TH × EDGE2, + STEP_TH probes):** the selection rule picks **PULL_TH 0.6 + EDGE2 1.0** (79853, 5/6 positive, penalty 683). The runner-up is **PULL_TH 0.4 + EDGE2 1.0** (77565, 5/6, penalty 560). MAX_POS 25–50 configurations have lower totals (38–66k) but smaller worst blocks; most have 6/6 positive blocks.

**Check [3600,6000) s and full tape (pre-registered three):**

| Configuration | Train | Check window | Check blocks (k) | Full tape | Full penalty |
| --- | ---: | ---: | --- | ---: | ---: |
| HB5 base | 55424 | −112850 | −89.9, +1.8, +21.6, −46.3 | −57926 | 938 |
| Selected PULL 0.6 / EDGE2 1.0 | 79853 | −68115 | −55.3, +4.6, +12.7, −30.2 | +11160 | 1565 |
| Runner-up PULL 0.4 / EDGE2 1.0 | 77565 | −55008 | −52.7, +5.4, +19.5, −27.1 | +20918 | 1065 |

**Criterion outcome:** (a) beats HB5 on train — pass. (b) positive on the check window — **fail** (−68115). (c) beats HB5 in ≥3/4 check blocks — pass (3/4). (d) positive full tape with penalty ≤5000 — pass (+11160, 1565). Because (b) fails, the pre-registered answer is that **this parameter-only retune is not enough**. It roughly halves the loss in the crash and the last block, but does not make them positive. The full-tape total is positive only because train profit outweighs the check loss.

### Post-hoc check-window surface (after the verdict; no selection value)

After recording the verdict above, all 36 stage-2 configurations were also run on the check window ([output](sweep/posthoc_stage2_check_window.jsonl)). This is post-hoc exposure. It serves only to answer whether *any* region of this parameter space survives, and no configuration is selected from it.

- None of the 36 is positive on [3600,6000) s. The best are MAX_POS 25 configurations, at −2.2k to −9.9k. MAX_POS 35 gives −5.7k to −17.9k, MAX_POS 50 −14.2k to −35.7k, and MAX_POS 100 −50.0k to −112.9k.
- All 36 lose in [3600,4200) and in [5400,6000); all 36 gain in [4200,5400). The crash-block loss scales roughly linearly with the inventory cap: −6k to −13k at 25, −20k to −36k at 50, and −50k to −90k at 100.
- Interpretation: in those two regimes, passive quoting has negative expectancy per lot under every tested setting. Parameters change the size of the loss, not its sign. Smaller caps trade away train profit (43k at MAX_POS 25 versus 80k for the selected configuration) for near-break-even crash behavior.

### Volatility-conditioned fill quality (diagnostic, unchanged HB5)

[tools/vol_markout.py](tools/vol_markout.py) on the exact-parity instrumented replay ([HB5](diagnostics/vol_markout_hb5.txt), [G](diagnostics/vol_markout_g.txt)). It uses a causal trailing 30 s RMS of 1 s midpoint changes, read from the last 100 ms sample strictly before each fill; markout is retrospective. Quantity-weighted 5 s passive markout, ticks per lot:

| Trailing 30 s vol (ticks) | < 1.5 | 1.5–2.5 | 2.5–3.5 | 3.5–5 | 5–8 | ≥ 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Train < 3600 s | +0.18 (429k lots) | +0.08 (53k) | −0.54 (39k) | −0.01 (46k) | −0.58 (72k) | −0.26 (25k) |
| Check ≥ 3600 s | +0.20 (242k) | −0.03 (25k) | −0.40 (17k) | −0.51 (41k) | −0.66 (160k) | −0.75 (50k) |

IOC takes remain positive in most cells, though high-volatility cells are thin. In the check window, about 270k passive lots occur at trailing volatility ≥ 2.5 with a markout of about −0.6/lot, which is roughly the size of the crash loss. The split is already visible in train alone. This makes a causal volatility gate on passive quoting/inventory a **mechanism hypothesis for a follow-up experiment**. It requires new code and is not a parameter of HB5. Its threshold would need to be chosen on train. The check window has now been seen for this split, so it would not be independent confirmation.

Separately, at the 1 s horizon the frozen Round 1 forecast has realized-on-predicted slope 0.10 and correlation 0.01 in [3600,4200) s, versus 0.55–1.03 in train blocks ([HB5 analysis](diagnostics/analyze_hb5.txt)). Takes are throttled by HB5's calibration, while passive skew still uses the forecast at full weight.

### Conclusion and decision

- **Why the top three lose:** they carry over a Round 1 maker that sits at ±100 inventory, flipping with 200-lot quotes. Round 2 has similar spread and depth but 3–6× the 1 s volatility, with a −363 tick crash and a whipsaw final block. Spread capture remains about +28k to +48k per 10 minutes. Mid-marked inventory carry is negative in every block (about −383k total), concentrated where trailing volatility is high and passive fills are adversely selected. G loses less because it takes more IOC volume (219k vs 107k lots), and takes stay profitable.
- **Is a parameter adjustment enough?** No, by the pre-registered criterion. The best train-selected change (PULL_TH 0.6, EDGE2 1.0) turns the full tape from −57.9k to +11.2k but still loses −68.1k on [3600,6000). No point on the 36-configuration surface is positive there. If only parameters can be changed, the robust direction is a smaller inventory cap (MAX_POS 25–35), at the cost of about half the calm-regime profit. That direction was identified post-hoc and is not validated.
- **What we do not know:** whether Round 2 private data resembles the public crash/whipsaw blocks; significance (single path, overlapping fills); and how a volatility gate interacts with queue priority. Wider edges were sharply worse, so stepping back from the touch is not free.
- **Decision: archive**; no promotion, no change to active.json, no submission. Reusable: [sweep.py](tools/sweep.py) (parallel windowed override sweeps), [diag_replay.py](tools/diag_replay.py) (exact-parity instrumentation) and [vol_markout.py](tools/vol_markout.py).
- **Next:** a new experiment ID for a causal volatility gate (e.g., cap or pull passive quoting when trailing 30 s RMS ≥ ~2.5 ticks, keep takes), designed on train with the existing HB5 as baseline. Optionally test R2-refit coefficients separately.

Reproduce the diagnostics: `uv run python experiments/r2-20261107-185500z-vol-regime-params/tools/diag_replay.py strategies/hybrid_mm_hb5.py data/snapshots/88ff641e…f9f4.csv /tmp/hb5.npz`, then `tools/analyze.py` / `tools/vol_markout.py` on the npz (about 30 s each; parity results in [diagnostics/](diagnostics/)). Sweeps: `uv run python …/tools/sweep.py strategies/hybrid_mm_hb5.py <csv> sweep/<stage>.json <out.jsonl> [--start-us N] [--end-us N]`. Simulator code is identical to main at `750c6b3`; the native backend is asserted in every sweep worker.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 18:50 / diagnosis | LufyCZ / claude-opus-5-5 / xhigh | Observation-only instrumented full replay of HB5 and G; exact parity with the parent full runs | Diagnosis above; scripts and compact outputs to be committed with the experiment |
| 2026-11-07 18:55 / registration | LufyCZ / claude-opus-5-5 / xhigh | Register parameter-only sweep, selection rule and check | not run |
| 2026-11-07 18:55–19:00 / stage 1+2 + check | LufyCZ / claude-opus-5-5 / xhigh | 56 train configurations; selected/runner-up/HB5 on check window and full tape | Selected PULL 0.6/EDGE2 1.0: train 79853, check −68115, full +11160; criterion (b) fails → parameters not enough |
| 2026-11-07 19:02 / post-hoc surface + volatility diagnostic | LufyCZ / claude-opus-5-5 / xhigh | All 36 stage-2 configurations on check (post-hoc); fill markout by causal trailing volatility | 0/36 positive on check; passive markout sign flips at trailing 30 s vol ≈ 2.5 ticks in both train and check; archive, propose a volatility-gate follow-up |
