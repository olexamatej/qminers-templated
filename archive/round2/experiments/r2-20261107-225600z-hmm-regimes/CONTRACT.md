# HMM experiment contract v1

This contract is frozen before fitting and scoring. User explicitly means a new Hidden Markov Model, with ten ablations and maximal practical parallelism. Do not create extra hypotheses or tune by scored PnL.

## Parent and inputs

- Exact baseline: IFJ jump-k2 + FAIR_K0.7, source SHA256 `03a46317e4158b23f84b2a0737db89d08252359d8e38191bdf4463c9ea6b0b0c`. Frozen `baseline.py` in this directory. Historical WF177456, full481670.05. Chosen for its continuous result, before new HMM measurement; do not silently replace it with a later WF winner.
- Dataset R2 `88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`, locked train `[67,3600000000)`us. Five expanding scoring folds/init0.375, fresh accounts as existing runner. HMM parameters fixed and available before first scored fold; this is not HB25 auto refit.
- Existing neutral prefix cache `/tmp/ifj-insert-information-diagnostic/prefix.npz`, SHA256 `23aaeb5a916f77ab46062097fe95005b8886b88ec61f684ad71856806257f6e3`: rec is `[timestamp_us,mid,spread,bq,aq,x0..x14]`, mids is `[timestamp_us,mid]`. All rows before1350s; recorder gap50000us, zero orders/fills. The original15 features are unchanged in this parent. Verify cache hash and AST `_features` correspondence. No raw market replay needed for fitting.
- Fit HMM emissions only sample rows with60s<=t and t<1350s. Calibration labels `mid_asof(t+500000)-mid(t)` must finish strictly before1350s and before last observed mid-change timestamp (conservative existing prefix convention). Never read scored folds for fit/model selection.

## Runtime and fit interface

Single-file strategy only math and public simulator imports. No runtime disk, introspection or private engine access. Same original execution/risk/size/latency. No new orders solely from HMM.

At the point immediately after original x15 calculation and baseline pred clipping, call HMM at most once per50000us, holding posterior between updates. Six raw emission features, exact order:

1. `log1p(abs(x[10]))` (100ms price change).
2. `log1p(abs(x[11]))` (1s price change).
3. `log1p(abs(x[12]))` (10s price change).
4. `log1p(spread)`.
5. `abs(x[8])` (100ms signed-flow magnitude).
6. `log1p(bq+aq)` (touch depth).

Normalize with prefix mean/std, floor std1e-6 and clip normalized observations to[-8,8]. Selected emission dimensions are model metadata. Full modelK3 diagonal Gaussian HMM, deterministic seed611,30EM iterations or absolute per-observation loglik gain<1e-6; variance floor1e-3 standardized units. Fixed uniform initial pi. Initial labels deterministic Kmeans/quantile initialization, fixed transition prior diagonal10/off1, stochastic row normalization. No restarts selected by economics. K1/K2 or emission ablations refit the same recipe.

Train calibration from FORWARD-filtered posteriors after fitting params, never smoothed/Viterbi states. For each state minimize weighted mean square `y-a-b*base_pred` plus0.01*(a^2+(b-1)^2). base_pred is original clipped baseline pred. If state effective mass<200 use(a,b)=(0,1). Otherwise clip a to[-0.5,0.5],b to[0,2]. no-intercept/no-gain ablations fit constrained a=0 or b=1 respectively. No fitted global time/fold features.

Inference computes stable forward probabilities from previous posterior times transition and Gaussian emission likelihood. IID ablation uses learned training occupancy as prior each update. Hard ablation keeps soft filtering state, chooses argmax weights for calibration/application. Uniform prior at cold start. All variants update filter from first valid callback but apply baseline unchanged for first60000000us after strategy start. Calibrated prediction is sum posterior*(a+b*base_pred), clipped to original PRED_CLIP. It is recalculated with current base_pred even when posterior is held.

`HMM_ON=0` is exact baseline behavior. HMM_PASSIVE/HMM_TAKES select channels; passive includes self.pred and quote/fill-guard behavior, take channel uses pt; original COEF_T must be None. Preserve baseline coefficients, call order and risk fields.

Trainer `fit_models.py --cache PATH --out DIR` writes `models.json`, `fit-evidence.json` and frozen source/cache hashes. Models JSON top-level mapping by variant name. Every model has these required keys: `n_states`, `dims` (indices into6rawfeatures), `center` and `scale` (6values), `means` and `vars` (KxD), `transition` (KxK), `prior` (K), `occupancy`(K), `calibration_a`(K), `calibration_b`(K), `iid` bool, `hard` bool, `passive` bool, `takes` bool. Arrays finite, probabilities normalized, vars positive. No NumPy objects in JSON.

Generator `build.py --models PATH --out DIR` writes13 standalone files and manifest: baseline, disabled, full, then a01..a10. Runtime helper source is committed, generation deterministic, original baseline hash must match. If trainer not ready, runtime can test using a synthetic model but cannot upload synthetic fitted weights.

Models JSON contains eleven keys: full and the ten exact ablation names below. Baseline and disabled do not require separate fitted models. Generator also accepts `--baseline PATH` (default same-directory baseline.py). Manifest is an object `{"schema_version":1,"baseline_name":"baseline","parent_source_sha256":"...","models_sha256":"...","variants":[{"name":"baseline","file":"baseline.py","sha256":"..."},...]}` with13 rows. Each source file is named `<name>.py`. No capability URLs in manifest. Runtime/main files can be generated from trained JSON only after technical checks.

## Exactly ten ablations against full HMM

| Name | Intervention |
| --- | --- |
| a01_one_state | K1, global affine calibration; no regimes |
| a02_iid | Full emissions, no temporal state memory; occupancy prior every update, refit calibration with IID posteriors |
| a03_hard | Full HMM filter, argmax calibration weights instead of soft; refit hard calibration |
| a04_no_intercept | Full HMM, constrained a=0 calibration |
| a05_no_gain | Full HMM, constrained b=1 calibration |
| a06_passive_only | Full fit, HMM only passive/self.pred, pt original |
| a07_takes_only | Full fit, HMM only pt, passive/self.pred original |
| a08_no_price | Remove dimensions0,1,2; retain3,4,5 and refitK3 |
| a09_no_flow_depth | Remove dimensions4,5; retain0,1,2,3 and refitK3 |
| a10_two_states | K2 instead of3; same recipe |

## Measurement and verification

13remote evaluations total,65 scored folds: fresh baseline, disabled, full,10ablations. All uploaded to the user-authorized runner through existing `experiment.py` boundary. No competition submission. Use available slots up to13 while respecting server32limit/HTTP409, retry bounded with jitter, one upload per frozen variant, record every failure without replacing successful jobs. Poll only own economic jobs (this is not delegate polling). Capability URL supplied externally, never in Git/artifacts/errors.

Remote collector `run_remote.py --sources DIR --out DIR` reads RUNNER_URL from environment, member/model/effort explicit flags, stores client receipt per job under central `experiments/runs/` (reuse existing remote_batch convention) and writes compact results. Must include exact source SHA, request settings, protocol/data/fold intervals, all five PnL/penalty/fills/volume/DD values and aggregate. Full-tape column unavailable unless genuinely measured for exact source; do not sum/extrapolate folds into full. Remote full mode still unavailable; do not implement it. No long local economic backtests.

Disabled must match baseline orders, private fills and PnL exactly. Verify posterior normalization/finite extremes, label purge, suffix invariance of fit inputs, offline/runtime filter agreement and passive/taker separation. Synthetic tests execute actual changed runtime; no mirrored implementation-only checks. Keep reusable checks in project runner. Engine unchanged; native/reference synthetic parity proportionate.

Report every ablation versus full and baseline, including negatives, per-fold deltas, penalty and sampledDD. Full is allowed to lose. Contribution gate total>=baseline*1.02,>=4/5pairedwins,no fold loss>1000,penalty<=baseline+250,DD<=1.10baseline. Goal30k only if actually measured delta>=30000 on matched protocol. Deterministic repeats are reproducibility, not independent statistical confirmation. Public tape is exposed development data.

## Parallel ownership

- Trainer agent owns `training.py`, `fit_models.py`, `fit/`, and trainer unit tests.
- Runtime agent owns `hmm_runtime.txt`, `build.py`, and runtime numerical/causal tests.
- Runner agent owns `run_remote.py`, result summarizer and mocked HTTP/receipt tests. No uploads before parent runs integration verification.
- Parent owns registration, baseline bytes, this contract, integration and real upload authorization. Workers use their provided isolated checkout, commit only owned files, no child agents and no top-level threads. Return commit, branch, exact tests and artifact paths. Respect configured Git identity.
