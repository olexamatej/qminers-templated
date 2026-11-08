# IFJm67xx — full Round2 comparison

Attribution: **olexamatej / gpt-6.1-sol / medium**, detected from repository session metadata. Original IFJ author is LufyCZ / claude-opus-5-5 / xhigh; derivative work does not replace original authorship.

User requested three independent IFJ iterations, remote research uploads, first-prefix and full-tape training, then clarified that the headline must be the **entire tape from beginning to end** and authorized push to main. Full results below are one continuous account on all2,193,064 Round2 events, not the sum of reset folds.

Frozen baseline: commit4667b124, SHA256425774f352041bdccbbad56e4ed122b02700483b8223ec4b03dc8d35bb097823. Risk: +/-100 penalty-free band, hard1000, penalty10000/s, send/cancel5ms, public depth20, terminal opposite-market sweep. Original baseline is unchanged.

## Entire dataset, original fixed IFJ forecast

| Strategy | Full net PnL | Delta IFJ | PnL/lot | Sampled DD | Penalty | Volume | Maker1s mark/lot | IOC1s mark/lot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| baseline | 470,459.05 | 0.00 | 0.3553 | 10,428.00 | 916.95 | 1324224 | 0.10 | 0.76 |
| IFJm6701 | 470,590.05 | 131.00 | 0.3620 | 10,428.00 | 766.95 | 1299794 | 0.10 | 0.77 |
| IFJm6702 | 470,060.05 | -399.00 | 0.3555 | 10,428.00 | 916.95 | 1322364 | 0.10 | 0.76 |
| IFJm6703 | 475,082.87 | 4,623.82 | 0.3577 | 10,428.00 | 1,175.13 | 1328242 | 0.10 | 0.76 |

## Mechanism → actual outcome

- **IFJm6701 inventory:** q_target=100*tanh(2*pred), fair shift=-0.0005*(inventory-q_target), no reserved capacity in selected version. Target affects passive prices only; IOC never chases the target. Stronger skews and reserve20/40/60 all hurt train WF. Full gain131 consists of150 lower penalty and19 lower pre-penalty trading/valuation result. This does not demonstrate better inventory alpha.
- **IFJm6702 toxicity:** selected side gate estimates capture+0.6*side*forecast plus signed short flow/OFI/cancel/velocity, strength0.5, minimum expected edge0.1 tick. Keep original volatility gate and IOC policy. The ten-input online normalized SGD alternative also included queue ahead fraction and quote age, used only mature fill+1s labels and rule fallback before50 labels. It reduced profitable volume and lost PnL; all attempts retained. Best rule: WF+80, full-399. No meaningful contribution demonstrated.
- **IFJm6703 momentum:** retain original forecast; add0.1*clip(fresh50ms insert center -100ms center,+/-2) ticks. Requires fresh inserts on both sides. Hard fast/500ms disagreement filters were harmful and are off in selected version. Full+4623.82 (+0.98%), with258.18 more penalty; full sampled DD unchanged. A small development improvement, below the preregistered promotion criterion.

No track is stacked on another. Main baseline remains IFJ; selected derivatives are experimental artifacts under experiments/, not promoted to active strategies.

## Training on the whole tape (explicitly in-sample)

After policy freeze, refit original15 forecast inputs using OLS on all available Round2 complete examples; target is mid(t+505ms)-mid(t+5ms), label endpoints strictly before the fit boundary. Same receipt includes first1350s fit (24,313 samples) and full fit (111,989 samples). Features are market-only, history starts at tape beginning, no extra embargo, no label crosses fit end. The full-fit replay includes fit data and cannot establish out-of-sample performance.

| Model with full-tape coefficients | Full continuous PnL | Full penalty | Sampled DD |
| --- | ---: | ---: | ---: |
| IFJ_baseline full-fit | 366,202.32 | 1,242.68 | 9,804.00 |
| IFJm6701 full-fit | 363,884.30 | 1,231.70 | 9,804.00 |
| IFJm6702 full-fit | 366,687.13 | 1,155.87 | 9,804.00 |
| IFJm6703 full-fit | 370,971.52 | 1,361.48 | 9,804.00 |

Full-tape refitting worsens trading in this experiment. This particular OLS forecast target/fit does not justify replacing original coefficients. Higher aggregate forecast correlation is not equivalent to better executable PnL. No training or parameter changes after this confirmation.

## Forward benchmark (separate from the full tape)

| Strategy | Train WF PnL | Paired wins vs IFJ | Penalty | Worst fold | Sampled max fold DD |
| --- | ---: | ---: | ---: | ---: | ---: |
| baseline | 173,027.00 | — | 250.00 | 23,242.00 | 3,311.00 |
| IFJm6701 | 172,803.00 | 2/5 | 200.00 | 23,458.00 | 3,311.00 |
| IFJm6702 | 173,107.00 | 2/5 | 250.00 | 23,242.00 | 3,311.00 |
| IFJm6703 | 174,526.00 | 3/5 | 250.00 | 22,901.00 | 3,199.00 |

Five expanding account-reset windows1350–1800/1800–2250/2250–2700/2700–3150/3150–3600s, initial fraction.375, market-only prefix book reconstruction. Original forecast fixed from first1350s, no per-fold refit claim. Momentum also tested execution-aligned first-prefix coefficients and a matched refit control (168071 WF). Selection budget:36 initial+12 focused follow-ups, then4 exact repeats+4 full-fit research uploads=56 remote jobs. All56 completed; baseline/disabled controls match173027, and selected-source repeats reproduce all fold metrics exactly.

Primary criterion was>=2% aggregate improvement,>=4/5 paired wins,5/5 positive, penalty<=baseline+250, DD<=1.15baseline. **No selected derivative passes.** Full outcomes remain development evidence; all public R2 was already exposed and there are no untouched data in this repository. No organizer competition submission was made.

## Evidence and diagnostics

- [Frozen manifests](manifest.json), [focused wave](manifest-wave2.json), [final repeats/full-fit](manifest-final.json), [all search outcomes](ranking.json), [source selection](selection.json).
- [Client-received HTTP receipts](remote/): raw response/job/run IDs and exact uploaded source hashes. Secret URL and poll path are excluded. API exposes default WF only; full continuous results are local native replays, not mislabeled remote results.
- [Native central comparison](comparison.json), [exact score plan](plan.json), [full/forward diagnostics](diagnostics/), [machine-readable summary](summary.json), [fit receipts](fits/).
- Each diagnostic records source/data identity, fills/volume, penalty, inventory occupancy, sampled drawdown, calm/gated+spread markouts and EOF exclusions. All20 diagnostic fold replays reproduce central PnL and volume, verifying the wrapper does not change trading.
- Markouts use first public callback>=fill+1s and last observed public regime/spread. EOF-unmatured lots are excluded. Markouts are not sleeve PnL or independent counterfactuals. No-room counts refer to callbacks, not unique missed opportunities.
- Synthetic disabled controls match ordered actions, private events and results; reserved capacity leaves IOC band intact; online labels cannot update before maturity or twice; standalone imports/size/class checks pass. Integration evaluator/catalog/legacy execution/toxicity tests are preserved under checks/.
- One local central attempt failed before folds because the isolated checkout lacked its ignored data snapshot link; failure is retained, link corrected, fresh immutable run succeeded. HTTP attempts had no failures.

## Reproduce

From repository root, build native backend with `uv run --extra native python build_native.py`. Restore registered data cache as documented in experiments/WORKFLOW.cs.md. Frozen original candidate bundles capture pre-integration evaluator code; after code changes register a new candidate rather than modifying old records. Run `uv run python research/ifjm67xx_20261107/tools/register_replay.py 6703` (or6701/6702), then `uv run python experiment.py run --config <printed-path>`, without --split. This creates a fresh default forward record. Exact old inputs remain in runs/source snapshots.

Full continuous replay: `PYTHONPATH=. uv run python research/ifjm67xx_20261107/tools/diagnose.py experiments/r2-20261107-215000z-ifjm6703-momentum/final/IFJm6703.py /tmp/IFJm6703-full.json`. Same command accepts each final/full-fit source. Full-tape training: record market-only features using parent record.py, then tools/fit_forecast.py; fit receipts preserve labels, cutoffs, input archive hash and coefficients.
