# r2-20261107-211600z-regime-switch — separate regular and volatile strategy states

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: LufyCZ · claude-opus-5-5 · xhigh. Zpětně doplněno v [attribution.json](../attribution.json): Manual segment-suite runs and remote-runner uploads (headers recorded in results/wf1_runner.jsonl) without local central runner records; attribution resolved by experiment_tools.attribution for this Claude Code session.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T222702563280Z-65e64325abae](../runs/20261107T222702563280Z-65e64325abae/outcome.json) | regime-ifj-hb08-cool0 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 177685 | 3542 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35537 | 4738.27 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 35223.0; F2: 52144.0; F3: 43914.0; F4: 22293.0; F5: 24111.0 |
| [20261107T222702704786Z-a9bf6aec8a61](../runs/20261107T222702704786Z-a9bf6aec8a61/outcome.json) | regime-mm-selected | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 125877 | 3344 | 350 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 25175.4 | 3356.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 26693.0; F2: 28846.0; F3: 32095.0; F4: 19782.0; F5: 18461.0 |
| [20261107T223714089655Z-108db0d0f2ff](../runs/20261107T223714089655Z-108db0d0f2ff/outcome.json) | regime-ifj-joint | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 178743 | 3428 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35748.6 | 4766.48 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 35054.0; F2: 53494.0; F3: 43952.0; F4: 22007.0; F5: 24236.0 |
| [20261107T224912601164Z-afa8e6e5fa87](../runs/20261107T224912601164Z-afa8e6e5fa87/outcome.json) | regime-ifj-joint2 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 179429 | 3536 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 35885.8 | 4784.77 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34908.0; F2: 53450.0; F3: 44394.0; F4: 22060.0; F5: 24617.0 |
| [20261107T225640657484Z-367d4d0d41f7](../runs/20261107T225640657484Z-367d4d0d41f7/outcome.json) | regime-ifj-joint3 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 180773 | 3612 | 200 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36154.6 | 4820.61 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 35353.0; F2: 53924.0; F3: 44341.0; F4: 22456.0; F5: 24699.0 |
| [20261107T230010082098Z-88acb8634ce0](../runs/20261107T230010082098Z-88acb8634ce0/outcome.json) | regime-ifj-joint4 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 180881 | 3452 | 281.36 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36176.1 | 4823.48 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34413.29; F2: 54617.0; F3: 45914.0; F4: 21985.35; F5: 23951.0 |
| [20261107T230203908382Z-64db484be6ea](../runs/20261107T230203908382Z-64db484be6ea/outcome.json) | regime-ifj-joint5 | LufyCZ · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 181306 | 3452 | 281.36 | expanding-walk-forward-v1 / fit=fixed / plan=unknown | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 36261.1 | 4834.82 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 34942.29; F2: 54325.0; F3: 46254.0; F4: 21833.35; F5: 23951.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r2-20261107-211600z-regime-switch / 2 |
| Team member / model / reasoning effort | LufyCZ / claude-opus-5-5 / xhigh |
| Branch | `experiments/r2-20261107-211600z-regime-switch` (worktree `.worktrees/qminers-templated/regime-switch`) |
| Created | 2026-11-07 21:16 UTC |
| Parents | [R2 PnL max](../r2-20261107-210000z-pnl-max/README.md) (current best R2 candidate), [HB5 volatility gate](../r2-20261107-202500z-hb5-vol-extension/README.md), [HB8 volatility gate](../../archive/round2/experiments/r2-20261107-204500z-hb8-vol-gate/README.md) (HB5 beat HB8 in all 53 pairings), [volatility-conditioned markouts](../../archive/round2/experiments/r2-20261107-185500z-vol-regime-params/README.md) |
| Baseline | [strategies/hybrid_mm_r2_pnlmax.py](../../strategies/hybrid_mm_r2_pnlmax.py) SHA-256 `944fe1eb6d7f70ae79b70aef619bf1c57c63676fa18e18178751c6f5bf63a3a4`, runner expanding WF 107900; remeasured locally on every segment suite and the full tape used here |
| Experimental code | [regime_mm.py](regime_mm.py) (pnlmax + volatile-state flags), [regime_ifj.py](regime_ifj.py) (IFJ + volatile-state flags + HB25 second model); frozen [final/regime_mm_selected.py](final/regime_mm_selected.py) SHA-256 `f7c6ff4f…3e84` |
| Decision | **promote as candidate** `r2-regime`: all registered criteria pass against pnlmax; [strategies/hybrid_mm_r2_regime.py](../../strategies/hybrid_mm_r2_regime.py) is byte-identical to the frozen file. It is **dominated by IFJ** (`strategies/insert_fair_mm.py`), which already contains a takes-centric volatile state; no robust IFJ improvement was found. No submission. |

Registration note: the main checkout was mid-merge by another session (unmerged `experiments/README.md`) at registration time, so this registration is committed first on the experiment branch and merged to `main` with `--no-ff` later, without touching that checkout.

## 1. Hypothesis

User request (2026-11-07 ~21:10 UTC): build a Round 2 strategy with separate model *states*: a regular state (best HB5/HB8 variant) and a volatile state for wild market movements, detect volatility as early as possible, switch to the volatile state, and return to the regular strategy once the market stabilises. Cut the R2 tape into fine and volatile pieces, give the regular strategy the fine pieces, and the volatile strategy the volatile pieces with fine padding so detection and transition are modelled.

**If** the regular HB5-pnlmax core is kept for calm markets and the existing "pull all passive quotes, keep regular-forecast takes" gate is replaced by a dedicated volatile-state policy (its own forecast/rules fitted on volatile data, explicit handling of inventory carried into the burst) plus faster entry detection and hysteretic exit, **then** PnL on padded volatile segments rises above pnlmax without lowering fine-segment PnL materially, and the combined strategy beats pnlmax on the standard runner walk-forward and the full continuous tape, **because**:

1. the regular forecast decorrelates in bursts (realised-on-predicted slope ≈ 0.1 in the [3600,4200) s crash vs 0.55–1.03 in calm train blocks), yet pnlmax still takes IOC on it while gated;
2. passive fills at trailing volatility ≥ 2.5 ticks/√s mark out at about −0.4 to −0.75 ticks/lot, and the strategy typically holds |inventory| near 100 when the gate fires — the inventory at gate entry is unmanaged (IOC flattening of *all* excess lost in the parent sweep, but direction-aware handling was not tested);
3. burst dynamics (continuation vs overshoot reversal, flow persistence) may be predictable with a regime-specific model even though blind momentum/reversal did not cover crossing costs in ordinary intervals.

- Prediction target / horizon: the volatile-state forecast (if used) predicts the market midpoint change over a horizon ≤ 1 s from the +5 ms activation, using causal book/flow/mid-change features; horizon and features are recorded per variant.
- What changes vs baseline: (a) volatile-state policy, (b) detector (entry triggers, exit hysteresis). Ablations separate (a) from (b).
- **Success criteria (promote as candidate), all required:**
  - (a) Runner expanding WF (default 5 folds, 0.375, train only): beats pnlmax 107900 by ≥ 3 % and ≥ 2000, ≥ 3/5 paired fold wins, total penalty ≤ pnlmax + 2000.
  - (b) Full continuous R2 tape (one cold-start account, standard CLI settings): beats pnlmax by ≥ 5 %, penalty ≤ 5000.
  - (c) Segment suites: volatile-segment sum higher than pnlmax; fine-segment sum not lower than pnlmax by more than 2 % of its value.
  - Failure of (a) or (b) → archive with the mechanism evidence. A gain only on segments (c) is reported but not promoted.
- Robustness diagnostic (reported, not a gate): split volatile episodes chronologically into early/late halves; select volatile-state settings on one half and report the other, both directions.

## Data and protocol

- Dataset: Round 2 public CSV SHA-256 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, all 2193064 events, [67, 5999996014) µs.
- **Exposure / authorization:** on 2026-11-07 ~21:15 UTC the user explicitly chose **"Whole R2 tape"** for cutting fine/volatile segments, over the train-only option. This deviates from the repository default (train-only expanding WF for new research) at the user's request. The whole tape was already economically explored by parent experiments; no part of Round 2 is an untouched holdout, and nothing here is claimed as OOS. The runner WF remains the shared comparable benchmark, but volatile-state settings selected on whole-tape segments also saw the train folds, so WF numbers for them are in-sample with respect to that selection.
- **Market grid:** market-only replay (no user orders) recording every public callback: touch prices/queues, trades, signed aggressive flow.
- **Retrospective segmentation (labels only, never a strategy input):** an event is volatile when the centred 10 s realised RMS of midpoint changes exceeds L ticks/√s (initial L = 2.5, where passive markout flips sign in the parent study); merge episodes separated by < 30 s; drop episodes shorter than 3 s. Volatile segment = episode ± 60 s fine padding (overlapping segments merged). Fine segments = complement of padded volatile segments, minimum 60 s. Exact tables are stored with the code. L and padding sensitivities are reported, not selected on.
- **Segment runs:** each segment is one cold-start account (cash, inventory, strategy state zero) with market-only prefix replay to reconstruct the book (`ExchangeSimulator.run(start_us, end_us)`), native engine, 5 ms latency, depth 20, ±100 penalty-free, 1000 hard limit, 10000/s penalty. Segment PnL includes terminal markout valuation. The 60 s pre-padding warms features and lets inventory reach its typical calm-regime state before the burst.
- **Causal detector vs labels:** the strategy only sees its own causal state machine (e.g. trailing realised volatility, single-update jumps, sweep depth, aggressive-flow burst, spread/touch-depletion), with hysteretic exit. Any volatile-state forecast is fitted on rows where the *causal* detector is on.
- **Final evaluation:** (1) runner expanding WF of the frozen standalone combined file; (2) full continuous tape; (3) continuous [3600,6000) s window; pnlmax remeasured on (2)–(3) with identical settings.
- Budget: ≤ 400 local segment-suite evaluations, ≤ 40 runner WF uploads. All configurations and outcomes are recorded, including failures.
- No submission (user decision 2026-11-07 ~21:15 UTC: "Don't submit"). Promotion only updates `strategies/` and `active.json`.

## 2. Mechanism

Proposed, not yet verified at registration.

- Regular state: pnlmax unchanged (HB25 forecast, queue-aware spread-1 quoting, forecast IOC takes with calibration, ENTRY).
- Volatile state candidates (each behind a flag; all off reproduces pnlmax): regime-specific forecast for IOC takes/quotes; momentum IOC in the burst direction; deep passive quotes for overshoot reversal; direction-aware handling of inventory carried into the burst (reduce only the side that the burst moves against); no-take or reduced-take variants.
- Detector candidates: trailing realised volatility (current 10 s / 1.5), jump size, multi-level sweep, aggressive-flow burst; exit after volatility falls below a lower threshold for a minimum calm time.

## 3. Results

Measured 2026-11-07 21:17–22:35 UTC. All segment and full-tape runs use the native engine with standard CLI risk settings. Exact parity of the Python reference engine was checked on the crash segment v29 (identical PnL 50522.0, 313 fills and cash; [python_parity_v29.jsonl](results/python_parity_v29.jsonl)). The terminal markout valuation is included in every PnL. In segment rows before 22:30 the penalty column was mis-keyed (`penalty` instead of `breach_penalty`; fixed in [segrun.py](tools/segrun.py)). Their PnL already includes the penalty, and the canonical penalties are in the CLI table below.

### Segmentation (labels only)

[tools/market_record.py](tools/market_record.py) records every market-only callback (2193064 rows). [tools/segments.py](tools/segments.py) labels 29 volatile episodes, 17 of them starting in train, at L = 2.5 ticks/√s; the centred 10 s RV covers 17.6 % of the tape. **Deviation from registration, made before any strategy measurement:** the registered ±60 s pad would label 4051 s (68 %) of the tape volatile. The pad was therefore set to ±30 s, giving 26 volatile segments (2756 s including pads) and 19 fine segments (3059 s): [segments_L2.5_p30.json](seg/segments_L2.5_p30.json). The 60 s table is kept as [segments_L2.5_p60.json](seg/segments_L2.5_p60.json). About half the episodes are single 10 s windows around one large re-quote jump, often with no trade: one side of the book is cancelled, the spread opens to 50+ ticks, then the book re-forms. The rest are sustained bursts (2016, 3616, 3814, 4254, 5615 s).

### Baseline diagnosis (pnlmax, full tape, mid-marked 100 ms attribution, [tools/attrib.py](tools/attrib.py))

| Part | Gate | Seconds | Carry | Passive edge | Take edge | Total |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| fine | off | 3102 | 20.0k | 182.7k | −65.4k | 137.3k |
| pad | off | 1435 | 5.8k | 82.2k | −29.0k | 59.0k |
| core | off (detection lag) | 111 | −1.7k | 0.8k | −1.0k | −1.9k |
| core | on | 913 | 34.9k | 0 | 3.0k | 37.8k |

The gate keeps pnlmax out of bursts; without it the core loses −196k. Inventory at gate entry is mostly against the move (sign(inv)·move mean −13 ticks, positive in 34 % of spans). Core profit comes from regular-forecast IOC takes flipping inventory while gated.

### Market analysis in the gated state (causal trailing RV > 1.5)

- Simple rules (grid sampled; early = before 3000 s, late = after):
  - 10 s momentum (|move| ≥ 28) continues +2.6 / +1.5 ticks at 5 s and +6.3 / +3.4 at 10 s.
  - 2 s moves revert −0.5 / −1.0 at 1 s.
- A 13-feature volatile-regime OLS does not transfer: R² < 0 and negative tradable edge, early → late and late → early.
- The regular HB25 forecast is strong in the gated state ([fit_gated.py](tools/fit_gated.py), [fit_gated.json](results/fit_gated.json)). Out-of-sample take edge net of half-spread is +1.0 to +2.0 ticks/lot at 1 s, vs +0.1 to +0.6 in calm markets. A gated-only refit is essentially a rescaled forecast. The edge exists only at spread 1 and only when 5 s RV > 1.5.

### Segment grids (pnlmax core, [regime_mm.py](regime_mm.py); every config on all 45 segments plus the full tape)

| Stage (configs) | Finding | Best volatile / fine / full |
| --- | --- | --- |
| baseline | pnlmax; gate off | 97.9k / 138.0k / 235.6k; gate off −120.3k / 139.1k / 13.5k |
| 1 (22) | Momentum target (IOC or passive) hurts almost everywhere. Disabling regular takes while gated loses ~50–60k. Detector variants are slightly negative. | passive th40 101.2k / 138.0k / 240.1k |
| 2 (18) | **`VT_TSL_US=0`** (volatile-state takes allowed right after a mid change; calm keeps 100 ms) | 241.2k / 137.2k / **384.5k** |
| 3 (24) | Shorter volatile cooldown helps (50 ms). Global TSL 0 costs −23k on fine, so the effect is volatile-specific. VG_TH 1.0 costs −25k on fine (false positives). Hold, exit hysteresis, spread trigger and reduce-only quoting are worse. | 253.6k / 137.5k / 398.2k |
| 4 (18) | Factorial over cooldown × threshold × window × entry; a 5 s window is better | 269.6k / 137.1k / 404.6k |
| 5 (15) | No calibration in the volatile state; the jump trigger is redundant with the 5 s RV gate | **277.4k / 137.0k / 416.0k** |
| 6 (9) | Take slip −15k. Gated-row forecast (`COEF2`) +4.7k, in-sample, not adopted. Whole-tape coefficient refit 418.5k, in-sample, not adopted. | — |

Configs, outputs and every attempt (including failures): [results/](results/) `cfg_stage*.json` and `stage*_p30.jsonl`.

**Mechanism evidence** (full-tape take fills, mid markout per lot, [tools/diag_run.py](tools/diag_run.py)). With `VT_TSL_US=0`, volatile-state takes within 20 ms of a mid change total 2009 fills / 106588 lots. Their markout is +0.19 at 0.1 s, +1.43 at 1 s and +1.68 at 5 s (≈ +179k at 5 s). The same fast takes in calm markets are −0.31 at 5 s. There is no look-ahead path: decisions use the book after the row, the IOC lands 5 ms later at the old touch price, and it fills only at that price or better.

**Early/late robustness** ([tools/split_check.py](tools/split_check.py)):
- All of the early top 15 belong to the fast-take family. The early-selected config ranks 10/106 on late episodes.
- Per segment, the `VT_TSL_US=0` gain is +44k early and +99k late. It concentrates in long bursts (v29 crash +39k, v41 final whipsaw +29k, v14 +17k, v28 +16k).
- Fine details (window, threshold) are not stable across halves.

### IFJ core (user pointer at 22:20 UTC: best full tape 480k = r2-20261107-205200z-insert-fair-jump-mm)

IFJ jumpk2 ([parents/ifj_jumpk2.py](parents/ifj_jumpk2.py), `d38d11fc…df8d`) on the same suite gives volatile 337.6k / fine 133.7k / full 480099. That reproduces its report exactly and is 60k better than regime_mm on volatile segments. IFJ already runs a takes-centric volatile state: a 2 s gate pulls passive quotes, the take margin drops from 0.4 to 0.1, the cooldown is 50 ms and there is no wait after mid changes. IFJ wins most short jump segments by 3–9k; neither model is systematically better on any class of episode.

- [regime_ifj.py](regime_ifj.py) volatile-state knobs, 22 configs ([ifj1_p30.jsonl](results/ifj1_p30.jsonl)): only `VT_COOL_US=0` gains, +2.5k (482.6k). Detector, threshold, slip, hold, hysteresis, wild sub-state and reduce-only quoting are all ≤ parent.
- Gated-only refit of IFJ's own features ([ifj_vfit.py](tools/ifj_vfit.py)): higher OOS correlation (0.092 → 0.119 E→L, 0.154 → 0.184 L→E), but at matched signal counts no better 5 s edge. Not adopted.
- HB25 as a second volatile-state model (extra trigger when IFJ is silent), 14 configs ([ifj2_p30.jsonl](results/ifj2_p30.jsonl)): volatile ±3k, fine −3 to −4k. Early/late ordering of the IFJ variants is noise (early-selected ranks 17/36 late).

### Runner walk-forward (train only, default 5 expanding folds, 0.375, [wf1_runner.jsonl](results/wf1_runner.jsonl))

| Upload | WF PnL | Folds | Paired wins | Penalty | Run |
| --- | ---: | --- | ---: | ---: | --- |
| pnlmax (parity copy) | 107900 | 30078, 25812, 14460, 18655, 18895 | — | 350 | `20261107T222703469750Z-959cacf12ed5` |
| + `VT_TSL_US=0` only | 115261 | 27319, 26566, 22803, 19678, 18895 | 3/5 | 350 | `…222702637000Z-2bd3cc05e3a3` |
| **regime_mm selected** | **125877** (+16.7 %) | 26693, 28846, 32095, 19782, 18461 | 3/5 | 350 | `…222702704786Z-a9bf6aec8a61` |
| regime_mm, 3 s gate (post-selection observation) | 129613 | 27109, 29185, 35047, 20006, 18266 | 3/5 | 350 | `…222702513811Z-6fb3e01a887c` |
| IFJ jumpk2 (parity copy) | 175644 | 33510, 52170, 41886, 23237, 24841 | — | 200 | `…222702566144Z-c7e3c6da33da` |
| regime_ifj `VT_COOL_US=0` | 176149 | 33588, 52621, 42423, 22676, 24841 | 3/5 | 200 | `…222702542749Z-7f94d45383ff` |
| regime_ifj HB25 0.8 + cool 0 | 177685 | 35223, 52144, 43914, 22293, 24111 | 2/5 | 200 | `…222702563280Z-65e64325abae` |

The parity copies reproduce the recorded pnlmax (107900) and IFJ jumpk2 (175644) exactly. The selected regime_mm configuration (stage-5/6 full-tape maximum) was fixed before the WF uploads. The WF folds contain fewer large bursts than the full tape, so the volatile-state gain is +18k here vs +180k on the full tape.

### Frozen files, standard CLI (`exchange-simulator --no-logs`), full tape and continuous [3600, 6000) s

| Strategy | Full tape | Penalty | Fills / volume | [3600, 6000) |
| --- | ---: | ---: | --- | ---: |
| pnlmax | 235585.52 | 893.48 | 9008 / 985376 | 78691.94 |
| **regime_mm selected** (`f7c6ff4f…3e84`) | **416001.52** | 1093.48 | 10233 / 1154892 | **203271.94** |
| IFJ jumpk2 | 480099.05 | 916.95 | 12764 / 1328908 | 226476.19 |
| regime_ifj HB25 0.8 + cool 0 (`12798fd0…9e99`, not promoted) | 481846.05 | 816.95 | 13006 / 1360624 | 230420.19 |

Wall time was 60–97 s per full tape with eight concurrent runs, and about 55 MB RSS. Static scan of both frozen files: imports only `math`, `simulator.models` and `simulator.strategy`; no prohibited names or dunders except `__init__`; one class; 41.5 / 38.0 KB.

### Criteria and decision

- regime_mm vs pnlmax:
  - (a) WF +16.7 % (+17977), 3/5 paired wins, 5/5 positive, equal penalty: **pass**.
  - (b) Full tape +76.6 %, penalty 1093: **pass**.
  - (c) Volatile segments 97.9k → 277.4k; fine 138.0k → 137.0k (−0.75 %, within 2 %): **pass**.
  - Promoted as candidate `r2-regime` ([strategies/hybrid_mm_r2_regime.py](../../strategies/hybrid_mm_r2_regime.py), byte-identical).
- regime_ifj variants: +0.1 to +1.2 % WF with 2–3/5 wins and +0.4 % full tape, and the early/late ordering is noise. **Not promoted.** The frozen HB25 + cool-0 file is kept in [final/](final/) for reproduction only.
- Supported:
  - Volatile periods need a separate, aggressive takes-only policy rather than defensive pulling alone. The value is in forecast IOC takes right after mid changes, with short cooldown and no calibration throttle, at spread 1 only.
  - Momentum targets, passive quoting while volatile, take slip and separately fitted volatile forecasts did not help.
  - IFJ independently arrived at nearly the same volatile policy, which is why the regime switch adds little on top of it.
- Not established:
  - Private-tape behaviour, and significance on one public path.
  - Whether the 1.5 ticks/√s threshold transfers to a market with a different volatility scale.
  - Volatile-state settings were chosen on whole-tape segments, which include the train folds and the [3600, 6000) window (user-authorized), so neither the WF nor the check-window numbers are out-of-sample for them.
- Budget: 146 segment-suite configurations (≤ 400) and 11 runner uploads (≤ 40).

## Progress

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 21:16 / registration | LufyCZ / claude-opus-5-5 / xhigh | Read parents; user answered data scope (whole tape) and submission (none); register hypothesis, segmentation, criteria | not run |
| 2026-11-07 21:17–21:27 / segmentation + baseline | LufyCZ / claude-opus-5-5 / xhigh | Market-only recording, labels (pad 60 → 30 s before any strategy run), pnlmax ± gate on 45 segments + full, instrumented attribution | pnlmax volatile 97.9k / fine 138.0k / full 235.6k; gated core profit is take-driven carry |
| 2026-11-07 21:27–21:40 / stages 1–2 | LufyCZ / claude-opus-5-5 / xhigh | Momentum volatile policy (IOC/passive), detector variants; volatile take parameters | Momentum fails; `VT_TSL_US=0` → full 384.5k |
| 2026-11-07 21:40–22:04 / stages 3–6 + parity | LufyCZ / claude-opus-5-5 / xhigh | Cooldown/threshold/window/calibration/slip/second forecast; Python reference parity on v29 | Selected regime_mm full 416.0k; parity exact |
| 2026-11-07 22:12–22:26 / IFJ core | LufyCZ / claude-opus-5-5 / xhigh | IFJ jumpk2 on the suite; regime_ifj volatile knobs (22); IFJ gated refit offline; HB25 second-model trigger (14) | IFJ 480.1k; no robust improvement (best +2.5k, noise) |
| 2026-11-07 22:27–22:35 / runner WF + frozen CLI checks | LufyCZ / claude-opus-5-5 / xhigh | 11 uploads; frozen files on CLI full tape and [3600,6000); static compliance scan | regime_mm WF 125877 vs 107900, full 416001.52; all criteria pass; promote `r2-regime` candidate; IFJ variants not promoted |

## Follow-up: joint IFJ volatile-state grid (user request 22:35 UTC, "10 minutes, as good as possible while not overfitting")

Registered at 22:37 before results ([cfg_joint.json](results/cfg_joint.json), [joint_select.py](tools/joint_select.py)). The 36-config factorial is volatile cooldown {0, 25 ms} × gated take margin `TAKE_TH_G` {0.05, 0.10, 0.15} × gate `VG_TH` {1.4, 1.5, 1.6} × HB25 trigger {off, 0.8 within 100 ms}, plus parity. Each config ran as a continuous full tape split at 3000 s into early and late halves ([joint_full.jsonl](results/joint_full.jsonl)) and as a runner expanding WF ([joint_runner.jsonl](results/joint_runner.jsonl)). **Rule:** a config must beat parity on early, late and WF; among those, take the max of the minimum gain.

Four of 36 configs are eligible, all at `VG_TH` 1.5. Entry levels 1.4 and 1.6 lose in most cells.

| Config | dEarly | dLate | dWF | Full tape | WF (folds) | Penalty |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| IFJ parity | — | — | — | 480099 | 175644 | 917 |
| **selected: cool 0, `TAKE_TH_G` 0.15, `VG_TH` 1.5, HB25 0.8/100 ms** | +932 | +4116 | +3099 | **485147** | **178743** (35054, 53494, 43952, 22007, 24236) | 817 |
| cool 0, 0.15, 1.5, no HB25 | +1880 | +633 | +1135 | 482612 | 176779 | 917 |
| cool 25 ms, 0.10, 1.5, no HB25 | +754 | +855 | +601 | 481708 | 176245 | 917 |
| cool 0, 0.10, 1.5, no HB25 | +365 | +2175 | +505 | 482639 | 176149 | 917 |

Frozen [final/regime_ifj_joint.py](final/regime_ifj_joint.py), SHA-256 `80123c78…c9da`, is byte-identical to the runner upload (run `20261107T223714089655Z-108db0d0f2ff`); standard CLI full tape 485147.05, penalty 816.95. The gain over IFJ is small (+1.1 % full tape, +1.8 % WF) but positive on all three checks. The early/late halves both belong to the whole public tape, which earlier experiments explored, so this is a robustness filter, not an out-of-sample test. Not added to `active.json` in this follow-up.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:37–22:42 / joint IFJ grid | LufyCZ / claude-opus-5-5 / xhigh | 37 configs × (full tape split early/late + runner WF); pre-declared min-gain rule; freeze and CLI check | Selected 485147 full / 178743 WF vs 480099 / 175644; 4/36 eligible |

### Arena submission (user-requested, 2026-11-07 22:51 UTC)

On the user's explicit request ("run a submission with the Selected one"), [final/regime_ifj_joint.py](final/regime_ifj_joint.py) (SHA-256 `80123c78a02edd419ea54ac8f56a12fae1ae91990617984d51311229084ec9da`, verified immediately before upload) was submitted with `submit_strategy.py`. The token came from the gitignored `.env` and was never printed. The arena returned `evaluationId` **`5f90fefc-fffb-4686-bb78-b3a47a86c2c9`** at 22:51:12 UTC. The evaluation outcome and the Round 2 final selection (the latest successful submission becomes the default) must be checked on the dashboard. The number of Round 2 submissions already used is not recorded in this repository.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:51 / arena submission | LufyCZ / claude-opus-5-5 / xhigh | User-requested upload of regime_ifj_joint.py (80123c78…) | evaluationId 5f90fefc-fffb-4686-bb78-b3a47a86c2c9; outcome pending on dashboard |

### Rounds 2–3 (user request 22:47 UTC: 10 more minutes, runner fine-tuning)

Same pre-declared rule; parity and the round-1 winner were re-measured inside each grid, with identical results.
- **Round 2** (36 configs; [cfg_joint2.json](results/cfg_joint2.json)): `TAKE_TH_G` {0.125, 0.15, 0.175, 0.2} × HB25 trigger {0.6, 0.8, 1.0} × time since mid change {50, 100, 200 ms}; cooldown 0, `VG_TH` 1.5. 29/36 are eligible, a broad plateau. The best min-gain is `TAKE_TH_G` 0.2, HB 1.0, 50 ms (+3089, vs +932 for round 1).
- **Round 3** (18 configs past the grid edge; [cfg_joint3.json](results/cfg_joint3.json)): `TAKE_TH_G` 0.25–0.3 loses −5.7 to −7.4k on the late half, and HB 1.2/1.5 is worse. The round-2 winner stays best, so 0.2 is the upper edge of the good region. A more conservative plateau-centre neighbour is `TAKE_TH_G` 0.175 (min gain +2755, full 486256, WF 178807).

| Config | dEarly | dLate | dWF | Full tape | WF (folds) | Penalty |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| IFJ parity | — | — | — | 480099 | 175644 | 917 |
| round 1 (0.15, HB 0.8/100 ms) | +932 | +4116 | +3099 | 485147 | 178743 | 817 |
| **round 2 selected (0.2, HB 1.0/50 ms)** | +3089 | +4092 | +3785 | **487280** | **179429** (34908, 53450, 44394, 22060, 24617) | 817 |

Frozen [final/regime_ifj_joint2.py](final/regime_ifj_joint2.py), SHA-256 `f367bb37…cd83`, is byte-identical to runner upload `20261107T224912601164Z-afa8e6e5fa87`; standard CLI full tape 487280.05, penalty 816.95. Gain over IFJ: +1.5 % full tape, +2.2 % WF. Positive on early, late and WF, but all checks use the explored public tape. Not added to `active.json`; no submission.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:48–22:55 / rounds 2–3 | LufyCZ / claude-opus-5-5 / xhigh | 36 + 18 configs on runner WF and full tape split early/late; same min-gain rule; freeze and CLI check | Selected 487280 full / 179429 WF; round-3 edge extension worse |

### Round 4 (user request 22:56 UTC: 5 more minutes)

18 knobs that had not been tried on top of the round-2 winner, plus parity ([cfg_joint4.json](results/cfg_joint4.json), [joint4_full.jsonl](results/joint4_full.jsonl), [joint4_runner.jsonl](results/joint4_runner.jsonl)). Same rule; a pick must also exceed the round-2 min-gain (+3089). The selection is a "wild" sub-state: above trailing vol 3, the take margin returns to 0.1 (0.2 otherwise while gated). It is consistent with its neighbour, vol 5 / 0.1 (min gain +3602). HB 0.9 and calm `TAKE_TH` 0.45 are also above round 2. Gate window 1.5 s and max spread 1 are worse.

| Config | dEarly | dLate | dWF | Full tape | WF (folds) | Penalty |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| round 2 (re-measured) | +3089 | +4092 | +3785 | 487280 | 179429 | 817 |
| **round 4 selected (+ wild vol > 3 → margin 0.1)** | +4126 | +6294 | +5129 | **490519** | **180773** (35353, 53924, 44341, 22456, 24699) | 817 |

Frozen [final/regime_ifj_joint3.py](final/regime_ifj_joint3.py), SHA-256 `0e235ca3…9552`, is byte-identical to runner upload `20261107T225640657484Z-367d4d0d41f7`; standard CLI full tape 490519.05, penalty 816.95. Gain over IFJ: +2.2 % full tape, +2.9 % WF. Same caveat: every check uses the explored public tape. Not in `active.json`; no submission by this session.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 22:56–22:59 / round 4 | LufyCZ / claude-opus-5-5 / xhigh | 19 configs on runner WF and full tape split early/late; freeze and CLI check | Selected 490519 full / 180773 WF |

### Arena submission of the round-4 selection (user-requested, 2026-11-07 23:00 UTC)

On the user's explicit request ("push it up and submit"), main was pushed to origin (fast-forward to `c89c13a9`). [final/regime_ifj_joint3.py](final/regime_ifj_joint3.py) (SHA-256 `0e235ca390a9158c265edf6cb92f148d47d8cf064093aba2a378fc5764059552`, verified immediately before upload) was then submitted with `submit_strategy.py`, using the token from the main checkout's gitignored `.env`, never printed. The arena returned evaluationId **`2eaaba8e-d42b-426c-938e-363dd5b80ed8`** at 23:00:40 UTC. Per dashboard rules, the latest successful submission becomes the default Round 2 final. The evaluation outcome and final selection must be checked on the dashboard; local success does not prove server sandbox acceptance. This follows the earlier round-1 submission `5f90fefc-fffb-4686-bb78-b3a47a86c2c9`.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 23:00 / push + arena submission | LufyCZ / claude-opus-5-5 / xhigh | Push main; upload regime_ifj_joint3.py (0e235ca3…) | evaluationId 2eaaba8e-d42b-426c-938e-363dd5b80ed8; outcome pending on dashboard |

### Rounds 5–6 (user request 22:59 UTC: 5 more minutes)

Same rule; picks must exceed the previous min-gain.
- **Round 5** (18 configs; [cfg_joint5.json](results/cfg_joint5.json)): refined the wild sub-state and combined it with the other eligible round-4 knobs. A stricter calm-state take margin (`TAKE_TH` 0.45 → 0.5, IFJ 0.4) helps on top of the volatile changes.
- **Round 6** edge check ([cfg_joint6.json](results/cfg_joint6.json)): calm 0.55/0.6 loses −2.8k/−4.1k on the late half, so 0.5 is the upper edge. Calm 0.5 + HB25 0.9 is selected by a narrow margin over calm 0.5 alone (min-gain +5425 vs +5237).

| Config | dEarly | dLate | dWF | Full tape | WF (folds) | Penalty |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| round 4 (re-measured) | +4126 | +6294 | +5129 | 490519 | 180773 | 817 |
| calm 0.5 (frozen [final/regime_ifj_joint4.py](final/regime_ifj_joint4.py), `f4c292d5…f933`, CLI 492391.83) | +5313 | +6980 | +5237 | 492392 | 180881 | 618 |
| **selected: calm 0.5 + HB25 0.9** | +5425 | +7594 | +5662 | **493118** | **181306** | 618 |

Frozen [final/regime_ifj_joint5.py](final/regime_ifj_joint5.py) is byte-identical to its runner upload (see [joint6_runner.jsonl](results/joint6_runner.jsonl)). Final settings vs IFJ jumpk2: `TAKE_TH` 0.5 (0.4), `TAKE_TH_G` 0.2 (0.1), `VT_COOL_US` 0 (50 ms), HB25 trigger 0.9 within 50 ms while gated, wild sub-state vol > 3 → margin 0.1. Gain over IFJ: +2.7 % full tape, +3.2 % WF. Every check uses the explored public tape. Not in `active.json`; no submission.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 23:00–23:04 / rounds 5–6 | LufyCZ / claude-opus-5-5 / xhigh | 18 + 4 configs on runner WF and full tape split early/late; freeze and CLI check | Selected 493118 full / 181306 WF |

### Arena submission of the round-5/6 selection (user-requested, 2026-11-07 23:05 UTC)

On the user's explicit request ("push it up and submit"), main was pushed to origin (fast-forward `c56823e4..c14dd8db`). [final/regime_ifj_joint5.py](final/regime_ifj_joint5.py) (SHA-256 `0ab937dde5557f2e2b65fb78608fcbda6aee7e6fbc9841266aaed54bece3b08e`, verified immediately before upload) was then submitted with `submit_strategy.py`, using the token from the main checkout's gitignored `.env`; the token was never printed. The arena returned `evaluationId` **`ce96df62-972f-4322-91f0-43b252baa001`** at 23:05 UTC.

Pre-upload static scan: imports only `math`, `simulator.models` and `simulator.strategy`; no prohibited names or dunders except `__init__`; one class (`InsertFairMM`); 37832 bytes; the no-argument constructor loads with the selected constants. Local success does not prove server sandbox acceptance. Per the dashboard rules, the latest successful submission becomes the default Round 2 final. **The evaluation outcome and final selection must be checked on the dashboard.**

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 23:05 / push + arena submission | LufyCZ / claude-opus-5-5 / xhigh | Push main; upload regime_ifj_joint5.py (0ab937dd…) | evaluationId ce96df62-972f-4322-91f0-43b252baa001; outcome pending on dashboard |

### Round 7 (user request 23:04 UTC: 5 more minutes)

18 single-knob changes to IFJ's untouched calm-quoting parameters on top of the round-6 selection, plus parity ([cfg_joint7.json](results/cfg_joint7.json)). Same rule; picks must exceed the previous min-gain (+5425). Three different knobs that all make passive quoting more cautious improve by nearly the same amount: `PULL_TH` 0.6 → 0.5 (+6660), `FAIR_K` 0.6 → 0.7 (+6655) and `EDGE1` 0.15 → 0.2 (+6655, identical to `FAIR_K` 0.7). The jump-onset `IMPJ_K` 3 and `MIN_TOPUP` 10 help less. A lower fair skew or calm edge, `EDGE_RED` 0.05 and `TAKE_TH_RED` are worse. Combinations of the cautious-quoting knobs are untested.

| Config | dEarly | dLate | dWF | Full tape | WF (folds) | Penalty |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
| round 6 (re-measured) | +5425 | +7594 | +5662 | 493118 | 181306 | 618 |
| **selected: + `PULL_TH` 0.5** | +7657 | +7547 | +6660 | **495303** | **182304** | 568 |

Frozen [final/regime_ifj_joint6.py](final/regime_ifj_joint6.py) is byte-identical to its runner upload (see [joint7_runner.jsonl](results/joint7_runner.jsonl)). Gain over IFJ: +3.2 % full tape, +3.8 % WF. Every check uses the explored public tape. Not in `active.json`; no submission.

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 23:04–23:08 / round 7 | LufyCZ / claude-opus-5-5 / xhigh | 19 configs on runner WF and full tape split early/late; freeze and CLI check | Selected 495303 full / 182304 WF |

### Dashboard publication, 2026-11-07

On the user's request, Padi142 / gpt-6.1-sol / high imported the seven frozen selections' existing HTTP evaluation responses into the dashboard registry: [import manifest](dashboard-import.json). Their original attribution remains **LufyCZ / claude-opus-5-5 / xhigh**. [Whole-tape audit records](whole-dataset-results.json) attach the already recorded continuous PnL separately from five-fold PnL, including the latest `regime-ifj-joint5` at **181305.64 WF / 493117.83 full tape** and the original `regime-mm-selected` at **125877 / 416001.52**.

The full-tape JSONL records identify a base source plus class-constant overrides. For each selection the import verified that base SHA-256 and materialized its recorded overrides with `tools/runner_client.py`; the resulting bytes matched both the frozen file and the recorded runner upload hash. No new evaluation or submission was made. HTTP receipts remain partial evidence without complete worker source bundles or fold curves; all full-tape results include already-explored public data.

### Arena submission of the round-7 selection (user-requested, 2026-11-07 23:09 UTC)

On the user's explicit request ("push up and submit"), local main was merged with origin/main (`--no-ff`; the README conflict with the dashboard-publication note was resolved by keeping both sections) and pushed (`8541f5e4..0b18141f`). Pre-upload checks on [final/regime_ifj_joint6.py](final/regime_ifj_joint6.py):
- SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`, byte-identical to runner upload `20261107T230449575556Z-a7e76b9dd630`; CLI full tape 495302.83.
- Static scan: imports only `math`, `simulator.models` and `simulator.strategy`; no prohibited names or dunders except `__init__`; one class (`InsertFairMM`); 37832 bytes.
- The no-argument constructor loads with the selected constants.

Authenticated `GET /api/rounds/current` at 23:09:14 reported submissions open (deadline 23:15:00 UTC), no evaluation in progress and 9/15 public submissions used. The file was then submitted with `submit_strategy.py`, with the token taken from the gitignored `.env` and never printed. The arena returned `evaluationId` **`48e3a0ce-3e9e-4fae-9919-71066459e741`** at 23:09:14 UTC. Local success does not prove server sandbox acceptance. Per the dashboard rules, the latest successful submission becomes the default Round 2 final. **The evaluation outcome and final selection must be checked on the dashboard.**

| UTC / attempt | Member / model / effort | Action | Result |
| --- | --- | --- | --- |
| 2026-11-07 23:09 / push + arena submission | LufyCZ / claude-opus-5-5 / xhigh | Merge origin/main, push; upload regime_ifj_joint6.py (1d9c33c2…) | evaluationId 48e3a0ce-3e9e-4fae-9919-71066459e741; outcome pending on dashboard |
