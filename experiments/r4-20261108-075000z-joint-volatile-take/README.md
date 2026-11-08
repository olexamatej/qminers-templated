# Joint volatile-take prediction with matched signal activity

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Member Dominik Huml · gpt-6-astra · xhigh. 2026-11-08.
Whole public R4 is authorized training data in this conversation. No submission.

## Hypothesis and distinction from previous attempts

The T6 residual refit held the R3 and FV contributions fixed; it did not improve
total forecast IC. The design lane separately measured a joint model of the 25
core features plus R3 and FV outputs: 1 s second-half IC 0.494 vs 0.446 overall,
0.549 vs 0.514 in volatility. Its cited unsuccessful simulator comparisons were
FV-weight changes and a different C003 FV refit, not this joint predictor.

We test whether jointly weighting those correlated signals improves the ranking
of volatile IOC opportunities. Only the volatile take decision changes. Passive
quotes, calm takes, jump rider and position limits retain B's behavior.

## Pre-registration

- Base: frozen B (`sprint/r4/q/strat/B-t1000.py`, full R4 PnL 1,228,398.69).
- One prediction horizon: 500 ms, label mid(t+500 ms) - mid(t+5 ms).
- Fit OLS on native no-action T6 observations in [10,3000) s, only the causal
  volatility gate sqrt(sum of past 5 s mid changes squared / 5) > 1.5.
  All labels end before 3000 s. Second half is a development diagnostic, not an
  untouched test set: prior work already inspected it.
- Inputs: 25 existing features, r3_signal and fv_signal. No new tape-only fields.
- Multiply the new predictor by a positive scale chosen on fit observations to
  match baseline P(abs(total prediction) > VT_TH). Keep VT_TH itself unchanged.
- Screening gate: second-half volatile IC improvement >= 0.02 and positive
  improvement in both 1500 s second-half subsegments. Otherwise no simulation.
- If passed, exactly off / on / negative-direction placebo, plus baseline parity.
  Success needs paired 60 s PnL t >= 2, positive second-half PnL delta, at least
  4/5 positive 1200 s segments, and no economically material penalty increase.
  No grid after an inconclusive result. Record full TRAIN score and gap to 1.5M.

Verification: isolated decision change / double-counting R3 or FV and accidental
activity inflation / exact OFF parity, training/inference equality on recorded
features, matched training activity, negative-direction placebo, native full
simulations and paired block accounting / observed net PnL.

## Results

**Archive: information gate passed, economic gate failed.** The disabled control
matches every field of B's result exactly. All runs used the native engine and
the same entire public R4 CSV (SHA-256 `61c0b6d149e5e50806f1b09ba17fa69ac3e5d8d2cf884d6f11ce17b833af8a56`).

| Variant | R4 PnL | Delta vs B | Paired t, 60 s | First / second half delta | Penalty |
| --- | ---: | ---: | ---: | ---: | ---: |
| off | 1,228,398.69 | 0 | — | 0 / 0 | 13,648.31 |
| on | 1,239,941.69 | +11,543 | +0.498 | +21,334 / -9,791 | 13,648.31 |
| sign-reversed placebo | -719,115.56 | -1,947,514.25 | -8.688 | -987,255.98 / -960,258.27 | 12,999.56 |

On's five segment deltas: +4,787 / +10,737 / +7,560 / +2,170 / -13,711.
Without its two largest positive minute deltas, the gain is -352. Sampled
drawdown is 14,807 vs B's 15,031.56. Activity increased modestly in the actual
simulator (7,381 vs 7,288 filled order IDs), despite matched signal activity.
There is no evidence that +11,543 is a repeatable advantage. Do not recommend
this source over B or integrate it into the current candidate. No grid added.

The pre-simulation gate was real: volatile 500 ms IC 0.512945 -> 0.544881 in the
second half, with improvements +0.03730 and +0.02373 in its two subsegments.
Training activity was identical (0.736722), later activity 0.737061 vs 0.734004.
Nevertheless, higher unweighted forecast correlation did not demonstrate a
better inventory/execution policy. The placebo shows directional information
matters, not that this replacement is better than the parent.

One focused inference test passed across 1,200 synthetic chronological feature
updates, verifying the actual strategy's secondary prediction against the fitted
design matrix, original primary prediction equality, and R3/FV weights counted
once. Full OFF replay verified the real unchanged execution path. Test suite is
research-local and run explicitly, not part of project CI. No R3 replay was
needed after failure of the R4 economic gate.

Reproduce:

```bash
uv run python experiments/r4-20261108-075000z-joint-volatile-take/fit.py
uv run python -m unittest discover -s experiments/r4-20261108-075000z-joint-volatile-take -p 'test_*.py' -v
for v in off on placebo; do
  uv run exchange-simulator --backtest data/round4.csv --strategy experiments/r4-20261108-075000z-joint-volatile-take/$v.py --log-dir experiments/r4-20261108-075000z-joint-volatile-take/runs/$v --no-logs
done
uv run python experiments/r4-20261108-075000z-joint-volatile-take/measure.py
```

Raw results, one-second curves and metadata are under `runs/`; `fit.json` and
`measurement.json` retain exact coefficients, input/source hashes and metrics.
Re-running the fit requires the previously generated, untracked T6 sample file
`sprint/r4/q/t6/samples.npz` with the hash in `fit.json`. Frozen strategy replays,
the inference test and result accounting do not require that cache or another
session's source files.

User closeout: stop further experiments, retain rejected attempts and controls,
and safely publish only this session's changes. No follow-up variants were run.
