# Round 4 local Pareto candidate

The selected local candidate is [`strategies/round4_synthesis.py`](strategies/round4_synthesis.py),
class `Round4Synthesis`, with `TAKE_TH = 0.80`.
Its SHA-256 is `fcb312dc01e724f0350e6ef0fb8eeca7a41b16a3238a3f97402e0095b864090d`.
The committed export is byte-identical to the source used in the measured replay.

This is an observed Pareto result on the full public TRAIN dataset.
Generalization remains unmeasured. The Arena leader and its official score are
recorded separately in `LEADER.md`.

The later [conservative trading follow-up](CONSERVATIVE.md) adds lower-exposure
candidates and a wider observed frontier. The selected performance model here
retains its original measurement scope; it no longer has the lowest drawdown
across all subsequent research.

## Arena submission

The selected source was submitted as PUBLIC evaluation
`e1e83eff-cfc4-4021-b4b2-ab8aea66f3d5` on 2026-11-08 at 09:49:58 UTC.
Its uploaded bytes were downloaded and verified against the source hash above.
At 09:53:41 UTC, the evaluation was `RUNNING`, with `isFinal = false` and no
reported score. The [submission receipt](results/synthesis-arena-round4.json)
records that snapshot separately from the local TRAIN replay.

## What Pareto means here

The comparison maximizes PnL and minimizes inventory penalty and maximum drawdown
from the saved 1 s PnL curve. A point is dominated when another measured point is
at least as good on all three metrics and strictly better on one.

The comparison covers saved runs at `e7c195fc7` and this campaign's 52 full-TRAIN
experiments. The selected candidate has both the highest PnL and the lowest
sampled drawdown in that measured set. Other points remain on the frontier
because they incur less inventory penalty.

| Point | Full-TRAIN PnL | Maximum drawdown, 1 s samples | Inventory penalty |
| --- | ---: | ---: | ---: |
| Selected, `TAKE_TH = 0.80` | 1,309,303.69 | 3,144.00 | 13,699.31 |
| Nearby center, `TAKE_TH = 0.75` | 1,307,703.69 | 3,227.00 | 13,749.31 |
| Remote Apex reference | 1,289,984.59 | 7,007.00 | 13,958.41 |
| Lower-penalty candidate, `RIDE_TARGET = 100` | 1,147,332.66 | 9,978.00 | 352.34 |

The selected candidate improves Apex PnL by 19,319.10, or 1.50%, and dominates
Apex on these three metrics. The lower-penalty candidate exchanges PnL for less
inventory breach exposure. Its sampled drawdown is higher than the selected candidate's.
Intrasecond drawdowns are not available from the saved curve.

The [observed frontier](results/synthesis-pareto-round4.csv) includes diagnostic
ablations such as disabled exit protection. Those diagnostic points are not
recommended strategy exports. The selection does not establish a global optimum
or a Pareto frontier for generalization.

## Evidence for local stability

Five measured settings form a cross around `W_NEW = 0.40`, `TAKE_TH = 0.75`.
`W_BASE` is always `1 - W_NEW`.

| OPF weight, `W_NEW` | Take threshold | Full-TRAIN PnL |
| ---: | ---: | ---: |
| 0.37 | 0.75 | 1,306,803.69 |
| 0.40 | 0.70 | 1,302,359.44 |
| 0.40 | 0.75 | 1,307,703.69 |
| 0.40 | 0.80 | 1,309,303.69 |
| 0.43 | 0.75 | 1,308,377.33 |

The weakest setting retains 99.47% of selected PnL and still beats Apex by
12,374.85. The selected threshold is the upper endpoint of the tested region.
This is a five-point sensitivity check, not a grid centered on `0.80`.

The selected candidate beats Apex in four of five descriptive time blocks.
After removing its best 60 s incremental block, the remaining gain is 7,902.10.
These are attribution checks on one continuous TRAIN account. They are not
independent evaluation samples.

## What the model combines

The model keeps the OPF forecast, the original two-window FV signal, the R3
residual, and a 1,000-lot jump rider. The rider checks which side closed the spread,
filters thick touches, accounts for pending IOC exposure, and uses guarded exits.
The execution settings combine a 20 ms rider timeout, a 5 ms volatile take
cooldown, and the measured quote and take settings from the tuned FVR model.

Single-component ablations used the preliminary `c4a_all` combination as their
reference, with PnL 1,272,871.23. Their effects do not add linearly and are not
measurements of removing each component from the final export.

| Component removed | Change in preliminary combination PnL |
| --- | ---: |
| Large jump position, target 1,000 reduced to 100 | -125,538.57 |
| OPF forecast | -69,130.63 |
| FV signal | -63,283.76 |
| Guarded exits | -22,838.84 |
| R3 residual | -8,582.92 |

The final combination excludes residual chase and volatility exit hysteresis.
They reduced combination PnL by 56 and 1,005 respectively. The original
`FAIR_K = 0.50` also beat `0.30` in the constructive FVR ablation.

The optimization lane ran 24 complete replays: eight concept initializations
and 16 Gaussian-process expected-improvement proposals in two adaptive batches.
Observations from different strategy structures stayed separate. The best
optimization trial scored 1,305,395.26 and did not beat the constructive combination.

## Scope and verification

Every replay uses all 2,398,520 public Round 4 events in one continuous account.
There is no holdout, time cutoff, walk-forward evaluation, or R3 selection gate.
Local sensitivity, sampled drawdown, and gain concentration are proxies for
robustness. They do not establish performance on unseen data.

The native simulator keeps 5 ms latency, the penalty-free inventory band of 100,
the hard exposure limit of 1,000, and the penalty of 10,000 per second outside
the band. The receipts check source identity, completion, the last curve point,
and the PnL accounting identity. The 24 project tests pass, and the dashboard
loads all 52 experiment receipts and the selected curve without errors.

The replay command is:

```bash
uv run python evaluate.py strategies/round4_synthesis.py data/round4_public.csv
```

The [selected receipt](results/synthesis-round4.json) and
[PnL curve](results/synthesis-round4.curve.json) record the measured export.
The [experiment evidence](results/synthesis-research-round4.json) contains the
trial parameters, source hashes, ablations, and selection limits.
The [top 20 table](results/synthesis-top20-round4.csv) records the source versions
used to identify concepts. Generated trial sources remain in the ignored local
`hc/v` directory. The selected standalone source is committed.
