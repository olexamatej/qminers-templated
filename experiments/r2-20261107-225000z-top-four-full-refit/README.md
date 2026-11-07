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
