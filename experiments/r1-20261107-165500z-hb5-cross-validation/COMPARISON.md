# HB5 cross-validation comparison

All 15 requested validation runs completed on the actual Round 1 CSV; one subsequent final replay completed. This is exposed-data robustness evidence, not a previously unseen holdout or a private competition result.

Attribution: olexamatej / gpt-6.1-sol / medium. Batch: `20261107T165947217769Z`. [Per-fold CSV](runs/20261107T165947217769Z/folds.csv), [JSON](runs/20261107T165947217769Z/folds.json), [aggregate CSV](runs/20261107T165947217769Z/aggregate.csv), [aggregate JSON](runs/20261107T165947217769Z/aggregate.json), [curves](runs/20261107T165947217769Z/curves.html), [mask/settings audit](runs/20261107T165947217769Z/audit.json).

| Validation method | Mean PnL | Worst PnL | Max DD (1s) | Mean local score | Stability (CV) | Mean PnL/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Purged K-Fold | 110931.83 | 107372.13 | 638.00 | 110931.83 | 2.60% | 57.777 |
| Expanding | 70389.28 | 67912.00 | 561.00 | 70389.28 | 2.87% | 58.658 |
| Rolling | 69321.60 | 67160.37 | 639.00 | 69321.60 | 3.04% | 57.768 |

Mean local score is the engine’s penalty-adjusted PnL objective. **Official private competition score is unavailable**. Purged folds last 1920 s; forward folds last 1200 s. Use PnL/s to compare durations, while retaining the coverage difference: Purged K-Fold validates [0,9600), whereas both forward methods validate only [3600,9600). Their means therefore also reflect different market periods. Stability is sample standard deviation / absolute mean PnL/s (lower means less variation). Max DD is the largest sampled peak-to-trough loss among the five runs, with a zero initial equity point; one-second sampling can miss intra-second drawdowns.

| Method | Fold | Validation [s) | Training rows | PnL | PnL/s | DD (1s) | Fills | Volume | Mean abs inv | Max abs inv | Penalty |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Purged K-Fold | 1 | 0–1920 | 2800484 | 107372.13 | 55.923 | 578.00 | 3498 | 355528 | 76.77 | 157 | 281.87 |
| Purged K-Fold | 2 | 1920–3840 | 2775827 | 111014.73 | 57.820 | 500.00 | 3602 | 366904 | 75.76 | 164 | 307.27 |
| Purged K-Fold | 3 | 3840–5760 | 2778260 | 113635.00 | 59.185 | 438.00 | 3565 | 373654 | 76.86 | 142 | 50.00 |
| Purged K-Fold | 4 | 5760–7680 | 2777800 | 108767.37 | 56.650 | 638.00 | 3665 | 374596 | 75.24 | 179 | 157.63 |
| Purged K-Fold | 5 | 7680–9600 | 2800000 | 113869.90 | 59.307 | 486.00 | 3584 | 368266 | 76.70 | 130 | 212.10 |
| Expanding | 1 | 3600–4800 | 1301396 | 71149.73 | 59.291 | 438.00 | 2236 | 232936 | 76.59 | 140 | 157.27 |
| Expanding | 2 | 4800–6000 | 1742410 | 72669.82 | 60.558 | 369.00 | 2318 | 239848 | 75.93 | 200 | 141.18 |
| Expanding | 3 | 6000–7200 | 2183032 | 68655.97 | 57.213 | 561.00 | 2265 | 235410 | 75.46 | 179 | 168.03 |
| Expanding | 4 | 7200–8400 | 2623886 | 67912.00 | 56.593 | 447.00 | 2289 | 236706 | 76.73 | 105 | 50.00 |
| Expanding | 5 | 8400–9600 | 3065000 | 71558.90 | 59.632 | 500.00 | 2244 | 226998 | 76.30 | 130 | 162.10 |
| Rolling | 1 | 3600–4800 | 1301396 | 71149.73 | 59.291 | 438.00 | 2236 | 232936 | 76.59 | 140 | 157.27 |
| Rolling | 2 | 4800–6000 | 1301411 | 71613.00 | 59.678 | 400.00 | 2305 | 240240 | 75.81 | 100 | 0.00 |
| Rolling | 3 | 6000–7200 | 1299986 | 67160.37 | 55.967 | 639.00 | 2211 | 229106 | 75.76 | 179 | 157.63 |
| Rolling | 4 | 7200–8400 | 1299775 | 67210.00 | 56.008 | 472.00 | 2287 | 232110 | 76.51 | 100 | 0.00 |
| Rolling | 5 | 8400–9600 | 1299038 | 69474.90 | 57.896 | 595.00 | 2218 | 223600 | 77.02 | 130 | 162.10 |

Aggregate mean, median, sample standard deviation, minimum and maximum for PnL, PnL/s, drawdown, local score, inventory exposure, fills, fill rate and volume are preserved in the aggregate artifacts. Fills are distinct filled order IDs; fill rate divides that count by all submitted passive/take/unwind orders. Maximum inventory is observed on every private update, and mean absolute inventory integrates the exact durations between inventory changes through terminal drain. Curves are one-second samples. Maker revenue, realized spread and post-fill markouts were not collected and remain null.

| Window [s) | Mid change (ticks) | Mid range (ticks) | 1s mid volatility | Mean spread | Events |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0–1920 | 25.5 | 60.5 | 0.959 | 1.071 | 704821 |
| 1920–3840 | 28.0 | 57.0 | 0.933 | 1.071 | 707571 |
| 3600–4800 | 16.0 | 45.0 | 0.899 | 1.066 | 441033 |
| 3840–5760 | 22.0 | 49.0 | 0.910 | 1.065 | 704404 |
| 4800–6000 | 5.0 | 25.0 | 0.897 | 1.070 | 440596 |
| 5760–7680 | -21.0 | 63.0 | 0.917 | 1.072 | 705506 |
| 6000–7200 | -29.0 | 56.0 | 0.910 | 1.069 | 440846 |
| 7200–8400 | -1.0 | 41.0 | 0.927 | 1.078 | 441079 |
| 7680–9600 | -51.0 | 66.5 | 0.895 | 1.072 | 706100 |
| 8400–9600 | -48.0 | 63.0 | 0.896 | 1.069 | 441091 |

These regime summaries were computed only after validation, for description, without retuning. Time-window performance and these observed price/flow differences do not establish a causal regime effect.

**Interpretation and final selection.** Both forward protocols estimate deployable chronological behavior more faithfully than Purged K-Fold, which trains on future periods. Neither is certified as most statistically reliable from five overlapping folds of one exposed tape. Expanding and rolling share the same validation windows; their differences therefore come from the forecast training sample, while trading constants and cold-start state are fixed. The predeclared mean-PnL/s rule selected **Expanding**. A larger historical dataset or recent history is favored only to the extent of the measured paired difference here, not as a general conclusion. Training windows overlap and fold scores are correlated; the displayed standard deviations are descriptive, not confidence intervals.

Paired expanding minus rolling PnL differences by fold: +0.00, +1056.82, +1495.60, +702.00, +2084.00. Mean difference +1067.68 per 1200-second window (+0.890/s); expanding wins 4, rolling wins 0, ties 1. The first fold has identical training data and reproduces exactly.
Strongest forward window: [4800,6000) s, average across methods 60.118/s, mid change +5.0 ticks, one-second mid volatility 0.897 ticks.
Weakest forward window: [7200,8400) s, average across methods 56.301/s, mid change -1.0 ticks, one-second mid volatility 0.927 ticks.
Purged K-Fold: PnL range 107372.13–113869.90; sample SD 2885.42; normalized SD 1.503/s.
Expanding: PnL range 67912.00–72669.82; sample SD 2017.95; normalized SD 1.682/s.
Rolling: PnL range 67160.37–71613.00; sample SD 2106.29; normalized SD 1.755/s.

Observed risk: maximum absolute inventory across development runs was 200 lots; penalty-free inventory is only ±100. Penalties are already deducted from the reported objective. Positive PnL does not imply strict compliance with the penalty-free band.

The preregistered all-fold-positive criterion passed. Positive reset-window results support local interval robustness only. The policy and feature family were historically developed on this tape; train-only coefficient fitting does not undo that prior model-selection exposure.

**Final replay:** method Expanding, training [[0, 9600000000]] µs, validation [9600,12000) s. PnL **135233.00**, **56.347/s**, sampled DD 502.00, penalty 50.00, fills 4367, volume 447730, max absolute inventory 103. Selection was saved before opening this interval; no settings changed afterwards. See [frozen selection](runs/20261107T165947217769Z/selection.json) and [final fit/configuration](runs/20261107T165947217769Z/final/holdout-1/fit.json). Earlier team/HB5 full-tape exposure means this is a reserved final replay for this task, not independent holdout evidence.

**Reproduction:** build native (`uv run --extra native python build_native.py`), verify native module, then run `OPENBLAS_NUM_THREADS=1 .venv/bin/python experiments/r1-20261107-165500z-hb5-cross-validation/run.py --data <registered CSV>`. This regenerates features from [0,9600), writes a new append-only batch, and runs all 15 validations. Inspect its saved selection, then invoke the same command with `--holdout <batch>` exactly once. Original manifests and final-opening records are preserved; custom-window runs use the documented manual research format. Each attempt stores original result, metadata, source snapshot, fitted coefficients, command, Git/environment/data identities and outcome. The immutable commit identifies all remaining simulator and harness source. Cache arrays are local bulk artifacts and must be regenerated for reproduction. Plot HTML uses Plotly CDN; underlying curves remain in CSV.

**Decision:** archive as a reproducible robustness study; no core policy changes, promotion, synthetic data, or competition submission.
