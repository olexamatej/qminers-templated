# Four latest leading IFJ policies: full-history refit

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member: Dominik Huml. AI: `gpt-6.1-sol`, reasoning effort `high`.
Registered before measurement, 2026-11-07 22:50 UTC, on local main.

## 1. Hypothesis and authorized scope

The user explicitly requested retraining the four best latest models on the entire
history without any split, as quickly as possible, and asked to check newer main.
Fresh `git fetch origin main` confirmed commit
`d50735606bfafaca11ec7d223a358909db067e67`. Its completed R2 runner records rank
the four distinct frozen policies in `selection.json` at 181165, 179431, 177456,
and 175644. Repeated measurements of the same policy do not occupy extra places.
The full ranking snapshot is `main-ranking.json`.

Hypothesis: refitting their shared 15-feature, 0.5-second OLS forecast on the whole
available R2 history can change full-tape execution PnL. Direction is unknown;
more fit data does not guarantee improvement. No hyperparameter search.
Technical success requires four standalone retrained files, finite full-rank fits,
unchanged policy code, and four complete native continuous-account replays.

Use all 2193064 R2 events, CSV SHA-256
`88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`,
time range [67,5999996014) us. This tape has already been explored. The user's
instruction supersedes the ordinary train-only walk-forward default for this run.
The first 60 seconds warm features and the last 0.5 seconds cannot supply complete
labels; these are fitting requirements, not train/test splits. Replay covers the
whole tape with one account per policy. Resulting PnL is in-sample development
evidence, with no unseen performance claim and no submission.

## 2. Mechanism and verification plan

Reuse the original IFJ strategy's recording and OLS recipe: record its own features
every 50 ms on a market-only replay, fit raw units plus intercept to
mid(t+0.5s)-mid(t). No scaling, regularization, or target demeaning. Compute one
shared fit after verifying the four feature implementations and constants match.
Disable quoting, takes, sniper and jump takes during extraction; reject any
attempted order. Replace only COEF/INTERCEPT literals in each frozen file.

Native engine, 5 ms latency, depth 20, penalty-free inventory +/-100, potential
position limit 1000, penalty 10000/s, no fees. Four independent replay processes;
BLAS threads limited to one. No strategy policy development branch is needed:
the policies are frozen combinations from main, with only generated learned
literal replacements, following the parent stack's frozen-artifact workflow.

Feature-verification L0/L1: source/data hashes; identical feature contract;
original 1350s fit recipe reproduction from recorded rows; endpoint containment;
finite full-rank OLS and residual orthogonality; AST equality after removing
learned literals; exported instance equals fit; completed processes; full event
count and final curve/result agreement. Retain commands, source snapshots,
environment, original simulator results, metadata, curves and failures.

## 3. Actual results

Not run at registration. Historical original-weight full totals for these policies
are respectively 464028.05, 468065.05, 481670.05 and 480099.05; these are earlier
measurements, not a new paired control. Preserve retrained files regardless of PnL.

| UTC / attempt | Member / AI / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07 22:50 / registration | Dominik Huml / gpt-6.1-sol / high | Fresh main inventory; freeze top four distinct policies and full-history recipe | not run |

### Recorder discrepancy before final fit

The initial technical prefix-parity check failed: 24314 rows, maximum coefficient difference 0.04856136 from historical frozen weights. Historical fit_v1 coefficients agree with their frozen literals to six decimals; the current source recorder does not reproduce them. Cause is unresolved, so historical recipe parity is not claimed. No model was exported or traded in this failed attempt. The no-action whole-tape recording is retained unchanged. Continue the explicitly requested retraining using the actual current policy features and original 0.5s raw OLS target; verify the actual extraction independently and disclose this gap. This does not select a different economic target or policy after PnL. Conservative complete-label support ends at the last observed mid change.

### Completed full-history refit and replay

All four exported files in [models/](models/) completed full continuous native replays, 2193064/2193064 events each, one account each, no split. The shared fit uses 111989 complete 0.5s labels from the whole tape after the 60s feature warmup, with 16/16 OLS rank and no parameter tuning. Four replays ran concurrently, each taking 30.58–33.52 seconds.

| Retrained model | Full net PnL | Penalty already deducted | Fills / lots | Final inventory | Runtime s | Historical original-weight full PnL |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [jk2-fk07-cf](models/jk2-fk07-cf.py) | 374988.90 | 1480.10 | 12422 / 1424664 | -24 | 32.04 | 468065.05 |
| [jk2-fk07-cf-rv](models/jk2-fk07-cf-rv.py) | 373879.90 | 1280.10 | 11810 / 1363998 | -24 | 33.52 | 464028.05 |
| [jk2-fk07](models/jk2-fk07.py) | 371790.90 | 1480.10 | 12511 / 1436838 | -24 | 30.88 | 481670.05 |
| [jk2](models/jk2.py) | 363655.73 | 1654.27 | 13360 / 1529186 | -24 | 30.58 | 480099.05 |

The highest retrained result is jk2-fk07-cf, 374988.90. Every retrained total is below its historical original-weight replay. Those old controls were not rerun in this attempt, so this is an explicitly historical comparison, not a newly paired control or causal estimate of why PnL changed. All scores fit and replay the same explored public history; none is unseen validation. Retain all four generated models, but do not promote them or change active.json. No submission.

Verification: [verification.json](verification.json) passes all four actual exports and completed replay receipts. Independent SciPy QR refit agrees with NumPy SVD coefficients to 8.83e-16; final PnL samples and cash/inventory/penalty accounting agree with original results; metadata risk settings match; source AST differs only in COEF and INTERCEPT; exported literals equal the fit. Current extraction matches all 25459 feature rows and 4892 mid-change rows of a separately recorded prior 1350s diagnostic exactly. This confirms current-source extraction correspondence, not the provenance of the older historical literals; historical prefix parity remains unresolved and explicitly false.

Project checks: `python -m unittest discover -s tests -p test_experiment_catalog.py`: 12/12 passed. `python experiment.py catalog --check`: no stale entries after refresh. Commands, source/data hashes, failures, fit, original result/metadata/PnL curves and progress receipts are retained here; the large recording is ignored at `logs/r2-20261107-225000z-top-four-full-refit/recording.npz` with its SHA-256 in fit.json. `retrain.py` is a one-attempt driver that preserves existing output directories; do not rerun it into completed runs. Recheck finished artifacts with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python experiments/r2-20261107-225000z-top-four-full-refit/verify.py`.

| UTC / attempt | Member / AI / effort | Action | Outcome |
| --- | --- | --- | --- |
| 2026-11-07 22:54 / full-history | Dominik Huml / gpt-6.1-sol / high | One shared fit; four continuous native replays; independent export/receipt checks | 4/4 complete; retain retrained files, no promotion; historical prefix mismatch disclosed |
