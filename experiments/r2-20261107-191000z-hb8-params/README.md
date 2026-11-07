# r2-20261107-191000z-hb8-params — HB8 on Round 2 and parameter-only retune

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T192013103481Z-de135a3e1941](../runs/20261107T192013103481Z-de135a3e1941/outcome.json) | r2-20261107-191000z-hb8-params-hb5 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 14498.9 | 42910 | 545.13 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2899.77 | 386.637 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16207.0; F2: -27092.0; F3: -10118.13; F4: 13082.0; F5: 22420.0 |
| [20261107T192013108087Z-c881f451ec1c](../runs/20261107T192013108087Z-c881f451ec1c/outcome.json) | r2-20261107-191000z-hb8-params-hb8 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T192013120517Z-973f08064920](../runs/20261107T192013120517Z-973f08064920/outcome.json) | r2-20261107-191000z-hb8-params-copy-default | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T192144199805Z-95c8f217a5bc](../runs/20261107T192144199805Z-95c8f217a5bc/outcome.json) | r2-20261107-191000z-hb8-params-copy-default | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T192144202591Z-2d6b10190eb7](../runs/20261107T192144202591Z-2d6b10190eb7/outcome.json) | r2-20261107-191000z-hb8-params-hb8 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 9324.23 | 41813 | 437.77 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 1864.85 | 248.646 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 11353.0; F2: -25763.0; F3: -8962.77; F4: 11867.0; F5: 20830.0 |
| [20261107T192144207392Z-3c0143622ce0](../runs/20261107T192144207392Z-3c0143622ce0/outcome.json) | r2-20261107-191000z-hb8-params-hb5 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 14498.9 | 42910 | 545.13 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 2899.77 | 386.637 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 16207.0; F2: -27092.0; F3: -10118.13; F4: 13082.0; F5: 22420.0 |
| [20261107T194336960078Z-25078afbe8b0](../runs/20261107T194336960078Z-25078afbe8b0/outcome.json) | r2-20261107-191000z-hb8-params-selected-mp50-pull06 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 28264.1 | 12657 | 532.9 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 5652.82 | 753.709 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 7260.0; F2: -3096.0; F3: 732.1; F4: 10167.0; F5: 13201.0 |
| [20261107T194336961708Z-30d6c3867be7](../runs/20261107T194336961708Z-30d6c3867be7/outcome.json) | r2-20261107-191000z-hb8-params-hb5-r2ref | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 32702.9 | 15795 | 395.13 | expanding-walk-forward-v1 / fit=fixed / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 6540.57 | 872.077 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 10965.0; F2: -6103.0; F3: 3048.87; F4: 10992.0; F5: 13800.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-191000z-hb8-params / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-191000z-hb8-params` |
| Created | 2026-11-07 19:10 UTC |
| Parent | [HB5 parameter retune](../r2-20261107-185500z-vol-regime-params/README.md) (same approach, now on HB8); [HB8 import](../../research/hb8_import_20261107/README.cs.md) |
| Baseline | [HB8](../../strategies/hybrid_mm_hb8.py) SHA-256 `e1cfb6f5…c250c257`, unchanged; HB5 `f2747b98…bd58` as reference |
| Experimental code | `strategy.py` here: byte-identical HB8 class body except an explicit keyword constructor for swept constants; defaults equal HB8 values |
| Decision | archive: parameters alone fail the check for HB8 too; new reference baseline for the volatility gate is [hb5_r2ref.py](hb5_r2ref.py) (HB5 + MAX_POS 50 + PULL_TH 0.6) |

## 1. Hypothesis

The user requested the same parameter-only approach on HB8 before work on the volatility gate. HB8 is HB5 plus causal expert selection (R) and a richer forecast (U); its quoting/risk core is the same as HB5's. The R2 loss mechanism found for HB5 (adverse passive fills at high volatility, ±100 inventory flips) is therefore expected to persist. HB8's online expert gate may lessen it.

**If** existing HB8 constants are retuned, mainly forecast pull, spread≥2 edge and inventory cap, **then** HB8 becomes a Round 2 baseline that is positive on train walk-forward and on the later part of the tape. The mechanism is avoiding neutral/adverse passive fills and limiting carry.

- Forecast: unchanged HB8 literal weights. They were fitted on Round 1 / older tapes, which predate the whole Round 2 tape. No refit; walk-forward uses `--fit fixed --model-available-us 67` (R2 tape start). This is a researcher declaration, not a coefficient-OOS claim.
- Changes: only existing constants, via constructor arguments: MAX_POS, ORDER_SIZE, EDGE_INC, EDGE_RED, EDGE2, Z_FAIR_K, Z_TAKE_TH, PULL_TH, INV_SKEW, STEP_TH.
- **Success criterion ("new baseline"):** the selected configuration (a) beats unchanged HB8 on the train walk-forward aggregate with ≥4/5 positive folds, (b) is positive on [3600,6000) s, (c) beats HB8 in ≥3 of the 4 check 10-minute blocks, and (d) is positive on the full continuous tape with penalty ≤5000. If (b) or (d) fails, parameters are not enough for HB8 either. In that case, the best walk-forward configuration still serves as the reference for the volatility-gate experiment, labelled as such.
- Data/exposure: Round 2 `88ff641e…f9f4`. The whole tape is already economically exposed (parent experiments), so the check window is not an untouched holdout. The user explicitly requested the same check as the HB5 attempt.

## Protocol

- **Selection (required repository benchmark):** `experiment.py run --config <candidate> --fit fixed --model-available-us 67`. This uses default expanding walk-forward: 5 folds, initial fraction 0.375, scored [1350,3600) s in 450 s folds, with account/strategy reset per fold and native engine. Baselines HB8 and HB5 run unchanged on the identical plan. Parity check: the constructor copy with `params={}` must equal unchanged HB8 fold for fold. If it does not, the copy is broken and its results are not interpreted.
- **Sweep, stage 1 (one factor around HB8):** EDGE_INC/EDGE_RED ∈ {(0.4,0.3), (0.6,0.5)}; EDGE2 1.0; Z_FAIR_K ∈ {0.5, 1.0}; MAX_POS ∈ {50, 25}; ORDER_SIZE 100; PULL_TH ∈ {0.2, 0.4, 0.6}; Z_TAKE_TH ∈ {0.6, 1.2, off}; INV_SKEW 0.003; STEP_TH 0.3. **Stage 2:** factorial over the stage-1 improvers; total budget ≤80 configurations, all recorded.
- **Selection rule (fixed now):** maximum aggregate walk-forward PnL among configurations with ≥4/5 positive folds and total penalty ≤ HB8 penalty + 2000. Within 2 %, choose the configuration with fewer changed constants.
- **Check (user-requested, as in the parent):** selected, runner-up, HB8 and HB5 as one cold-start continuous account on [3600000000,6000000000) µs, with market-only prefix book replay, and on the full tape. Use the parent's `tools/sweep.py` with standard CLI risk settings. No changes after the check.

## 2. Mechanism

Proposed, not verified. This is the same as the parent: PULL_TH removes the side the forecast opposes; EDGE2 widens spread≥2 quotes; MAX_POS limits the flip size and carry. In HB8 the passive skew and take threshold use Z_FAIR_K/Z_TAKE_TH instead of FAIR_K/TAKE_TH.

## 3. Results

### Selection, recorded before the check (2026-11-07 19:40 UTC)

Baselines on the required runner walk-forward (`--fit fixed --model-available-us 67`, plan `4f4e3444…`) total HB8 **9324** (folds 11353, −25763, −8963, 11867, 20830; penalty 438) and HB5 **14499** (16207, −27092, −10118, 13082, 22420; penalty 545). Both are 3/5 positive folds. Under frozen weights, HB8 is below HB5 on Round 2 train. The params-`{}` copy equals HB8 exactly. The selection rule picks **MAX_POS 50 + PULL_TH 0.6**: 28264, 4/5 positive, penalty 533. It is within 2 % of the top eligible configuration, MAX_POS 50 + PULL_TH 0.6 + EDGE2 1.0 (28701, 4/5, penalty 238), and changes fewer constants. That configuration is the runner-up.

### Evaluation harness and its parity (deviation from registration)

A full runner run rebuilds the native engine in its captured source (≈25 s and ≥12 MB scratch). HB8 runs took 77–83 s each. At 19:15 UTC the root filesystem was full, and the first three baseline runs failed in that build with `No space left on device`; those records were lost with the worktree. At about 19:18 an external process deleted every directory under `.worktrees/qminers-templated/`, including this worktree and its uncommitted registrations and run records. Everything was regenerated deterministically, with the same strategy-copy SHA-256 `a3760651…`, and from then on was committed after every step.

The sweep therefore used [tools/wf_sweep.py](tools/wf_sweep.py). It reads the exact fold windows from a runner `request.json` and replays every fold with the runner's engine settings, fresh strategy and account, and seed, using the already-built native engine. **Parity:** for HB8 (constructor copy, `params={}`) and HB5 it reproduced the runner records exactly on every compared field of all five folds ([hb8](sweep/parity_hb8copy.jsonl), [hb5](sweep/parity_hb5.jsonl); plan `4f4e3444…`). The `--setattr` mode also reproduces HB5's 14499. The two selected/reference configurations were then rerun through the runner and match the harness totals (28264, 32703). Baselines have two identical runner sets (19:20:13 and 19:21:44 UTC); the second launch was an unintended duplicate, and both are kept.

### Sweep (train walk-forward, 56 configurations, budget 80)

[Stage 1](sweep/stage1_wf.jsonl) (16 one-factor) relative to HB8 9324: PULL_TH 0.6 gives 26119, 0.4 22907, 0.2 15997; MAX_POS 50 24120; MAX_POS 25 22182 (the only 4/5); STEP_TH 0.3 15051; EDGE2 1.0 13327; Z_TAKE_TH 0.6 10865. Worse than base: Z_FAIR_K 0.5/1.0 (7514/7464), ORDER_SIZE 100 (6939), Z_TAKE_TH 1.2 (611), takes off (−1839), INV_SKEW 0.003 (−5795), edges (0.4,0.3) −9322 and (0.6,0.5) −28516. This is the same pattern as HB5: wider edges and inventory skew hurt, while pull and a smaller cap help.

[Stage 2](sweep/stage2_wf.jsonl) (40: MAX_POS {100,50,35,25} × PULL_TH {0,0.4,0.6,0.8} × EDGE2 {0.5,1.0}, plus STEP_TH/Z_TAKE_TH probes): MAX_POS 50 with PULL 0.6–0.8 leads at 27.8–28.8k. MAX_POS 25 with PULL 0.6/0.8 is the only 5/5-positive region (22.8k/23.2k, zero penalty). MAX_POS 100 configurations keep a −10k to −14k fold 2. Neither STEP_TH nor Z_TAKE_TH 0.6 improved on the best combination.

### Check, user-requested ([window](sweep/check_window.jsonl), [full](sweep/check_full.jsonl))

| Configuration | WF train | Check [3600,6000) | Check blocks (k) | Full tape | Full penalty |
| --- | ---: | ---: | --- | ---: | ---: |
| HB8 unchanged | 9324 | −123859 | −97.8, +0.3, +16.5, −42.9 | −84707 | 1067 |
| HB5 unchanged (reference) | 14499 | −112850 | −89.9, +1.8, +21.6, −46.3 | −57926 | 938 |
| **Selected HB8 MAX_POS 50 + PULL 0.6** | 28264 | −27358 | −33.3, +6.0, +10.1, −10.1 | +23364 | 533 |
| Runner-up HB8 + EDGE2 1.0 | 28701 | −25248 | −28.5, +5.9, +8.8, −11.4 | +21971 | 338 |

**Criterion outcome (selected):** (a) pass: 28264 vs 9324, 4/5 folds. (b) **fail**: check −27358. (c) pass: beats HB8 in 3/4 blocks; it loses [4800,5400) 10.1k vs 16.5k. (d) pass: +23364, penalty 533. **Parameters alone are not enough for HB8 either.** They cut the crash-window loss by about 78 % (−123.9k → −27.4k), but [3600,4200) and [5400,6000) remain negative.

### Reference: same overrides on HB5 (post-selection, no selection value)

Measured to decide which core the next experiment should use ([walk-forward](sweep/ref_hb5_wf.jsonl), [full](sweep/ref_hb5_full.jsonl); runner record for the frozen file below). HB5 + MAX_POS 50 + PULL_TH 0.6 gives walk-forward **32703** (4/5, penalty 395) against 28264 for HB8 with the same overrides. Its full tape is **+36799** against +23364. Its check window was −28974 in the parent's post-hoc surface, essentially equal to HB8's −27358. Adding EDGE2 1.0 gives 35524 / +42094 (check −21347 in the parent post-hoc surface), but this extra constant was not selected by the rule. HB8's R/U forecast machinery adds nothing measurable on Round 2 at these settings and is about 4× slower (full tape ≈110 s vs ≈30 s).

### Conclusion and decision

- **HB8 does not rescue Round 2.** Unchanged, it is worse than HB5 (walk-forward 9324 vs 14499; full −84.7k vs −57.9k). Its crash-window loss is the same mechanism: passive adverse selection under jump volatility with a ±100 band.
- **Parameter-only result:** pull plus a smaller cap (MAX_POS 50, PULL_TH 0.6) is the selected robust direction for both cores. Full tape becomes positive, and the remaining loss is concentrated in [3600,4200) and [5400,6000). A parallel descriptive study by gpt-6.1-sol ([non-crash volatility](../r2-20261107-193300z-noncrash-volatility/README.md)) finds ordinary 1 s volatility only +20 % over Round 1, with large moves carrying 81 % of squared returns. This matches the regime-dependent loss.
- **New reference baseline for the volatility gate:** [hb5_r2ref.py](hb5_r2ref.py), SHA-256 `b48141d6…5d01`. It is HB5 with MAX_POS 50 and PULL_TH 0.6. Runner walk-forward record `20261107T194336961708Z-30d6c3867be7`: 32703; folds 10965, −6103, 3049, 10992, 13800; penalty 395. Its overrides were selected on HB8, not HB5. Limits: it was transplanted after seeing the HB5 surface, it still loses on the check window, and the whole Round 2 tape is exposed. It is not promoted, not added to active.json and not submitted.
- **Decision: archive** this retune as evidence; no promotion or submission. The next experiment, a causal volatility gate, should use `hb5_r2ref.py` as the baseline on the identical walk-forward plan.

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 19:10 / registration | LufyCZ / claude-opus-5-5 / xhigh | Register HB8 parameter-only retune under required walk-forward | not run |
| 2026-11-07 19:11–19:18 / first baselines | LufyCZ / claude-opus-5-5 / xhigh | Three runner baselines | Failed: disk full during native build; worktree then deleted externally, records lost; regenerated |
| 2026-11-07 19:20–19:24 / baselines + harness parity | LufyCZ / claude-opus-5-5 / xhigh | HB8, HB5, params-{} copy on runner walk-forward (two identical sets); harness parity | HB8 9324, HB5 14499, copy = HB8; harness exact on all fields |
| 2026-11-07 19:34–19:40 / sweep | LufyCZ / claude-opus-5-5 / xhigh | 16 + 40 walk-forward configurations | Selected MAX_POS 50 + PULL_TH 0.6 (28264, 4/5) |
| 2026-11-07 19:40–19:44 / check + references | LufyCZ / claude-opus-5-5 / xhigh | Check window/full tape; HB5 with the same overrides; runner records for selection and hb5_r2ref | Check −27358 → criterion (b) fails; HB5 reference 32703 WF / +36799 full; archive, hb5_r2ref is the volatility-gate baseline |
