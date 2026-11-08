# Round 4 conservative trading candidate

The recommended lower-risk tradeoff is
[`strategies/round4_conservative.py`](strategies/round4_conservative.py),
class `Round4Conservative`. Its inventory target is **90 lots** for ordinary
trading and jump entries, with `TAKE_TH = 0.75`. All forecast coefficients are
inherited unchanged; this campaign did not fit new coefficients or run Bayesian
optimization.

SHA-256: `d15ba011501fd2453fa350bd9127a87ec9145b05f7273a33fad0edaf6369cef3`.
The exported bytes match the measured and uploaded source.

## Measured trading tradeoffs

All figures below use the entire public Round 4 TRAIN tape, one continuous
account, the standard 5 ms latency, and the same exchange rules. Drawdown is
measured from saved **1 s samples**; intrasecond drawdown is not measured.

| Model | PnL | Sampled drawdown | Inventory penalty | Worst rolling 60 s PnL |
| --- | ---: | ---: | ---: | ---: |
| Submitted performance synthesis | 1,309,303.69 | 3,144 | 13,699.31 | -687 |
| New target 100 | 1,168,388.00 | 3,227 | 150.00 | -598 |
| Previous `c4a_smallride` | 1,147,332.66 | 9,978 | 352.34 | -7,670 |
| **Recommended target 90** | **1,063,500.00** | **2,577** | **150.00** | **-128** |
| New target 80 | 956,689.00 | 1,927 | 200.00 | +254 |

The 90-lot model gives up 7.3% of smallride PnL for 74.2% lower sampled drawdown
and 57.4% lower penalty. It is an interior exposure compromise, rather than the
highest-PnL trial or the minimum-drawdown endpoint. Its worst rolling 300 s PnL
is +10,911; all 20 descriptive 300 s blocks are positive. Those blocks are
attribution diagnostics, not independent evaluation samples.

The model is nondominated in PnL, sampled drawdown and inventory penalty among
136 comparison observations: historical source-matched local runs and this
campaign's standard-latency runs. The [observed frontier](results/conservative-pareto-round4.csv)
contains 14 distinct points after duplicate outcomes are collapsed.
The historical comparison is frozen at the saved-results snapshot at `45175dfe2`;
concurrent research outside that snapshot is not included.
`c4a_smallride` is now dominated by the new target-100 model on all three metrics.
Latency stress runs and official Arena scores are excluded from this comparison.
There is no claim of a global optimum or a generalization frontier.

**90 is a soft target.** The selected replay reached an event-level peak absolute
inventory of **200 lots**, spending **15 ms** beyond the penalty-free band of
100. Cancel-pending quotes can still fill. The exchange limit remains 1,000;
this export does not enforce a hard 90-lot ceiling.

## Sensitivity and execution stress

The central policy was chosen before these diagnostics. Its five-point cross
changes one parameter at a time, without refitting or selecting the largest PnL.

| Take threshold | OPF weight | PnL | Sampled drawdown | Penalty |
| ---: | ---: | ---: | ---: | ---: |
| 0.60 | 0.40 | 1,039,071.40 | 2,577 | 1,529.60 |
| **0.75** | **0.40** | **1,063,500.00** | **2,577** | **150.00** |
| 0.90 | 0.40 | 1,059,053.75 | 2,524 | 232.25 |
| 0.75 | 0.32 | 1,057,735.66 | 2,577 | 701.34 |
| 0.75 | 0.48 | 1,060,986.64 | 3,690 | 376.36 |

The weakest point retains **97.70%** of central PnL. Penalty is more sensitive:
it ranges from 150 to 1,529.60. A repeated central replay produced identical
metrics and curve. This supports local PnL stability on this tape, not stable
performance on unseen markets.

| Latency diagnostic | PnL | Sampled drawdown | Penalty | Peak absolute inventory |
| --- | ---: | ---: | ---: | ---: |
| Standard 5 ms | 1,063,500.00 | 2,577 | 150.00 | 200 |
| Hypothetical 10 ms | 1,015,031.00 | 5,566 | 1,400.00 | 270 |
| Hypothetical 20 ms | 939,743.28 | 11,804 | 8,886.72 | 270 |

Higher latency materially worsens trading risk, despite positive total PnL.
The competition replay and selected receipt retain the standard 5 ms setting.

## Selection and verification

Sixteen native full-TRAIN replays were completed: eight initial exposure,
component and pending-order-budget variants, then a repeat, four parameter
perturbations, two latency stresses, and a target-90 no-residual diagnostic.
All attempts are retained in the [research evidence](results/conservative-research-round4.json).

Removing OPF or the R3 residual did not improve the measured PnL/drawdown/penalty
tradeoff. The selected model retains inherited fitted signals, including the R4
OPF fit. Reduced position targets and a broad PnL plateau do not prove non-overfit.
The pending-order-budget variants achieved zero penalty but suffered sampled
drawdowns of 12,148 and 13,488; they were rejected for worse trading drawdowns.

Source/data identity, continuous full-tape completion, final curve alignment and
PnL accounting were checked. The eight initial native runs completed, then an
optional observer check incorrectly compared fill matches with unique filled
orders. Their saved metrics and curves were independently reconciled. The eight
second-stage runs used the corrected observer; inventory and cash were checked
against every private fill and the final simulator result. Event-level peak
inventory is retained only for those corrected runs.
All 24 project tests passed, and the dashboard loads the selected receipt and
curve without errors.

Every public Round 4 row is TRAIN. There is no holdout, split, cutoff,
walk-forward plan or R3 gate. Generalization remains unmeasured.

Reproduce the selected standard replay with:

```bash
uv run python evaluate.py strategies/round4_conservative.py data/round4_public.csv
```

The [selected receipt](results/conservative-round4.json) and
[curve](results/conservative-round4.curve.json) preserve the measured output.
The [Arena receipt](results/conservative-arena-round4.json) records PUBLIC
evaluation `c9636d88-b2f9-486a-993c-043897070526`, submitted at 10:23:57 UTC on
2026-11-08. Uploaded source identity was verified; its recorded status is
`RUNNING`, `isFinal = false`. No new `c4a_smallride` submission was sent.
