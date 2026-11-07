# Baseline fill-markout audit

The original 100-unit market maker earns an entry-price advantage on the training tape despite adverse price movement after its fills. This supports testing whether a flow or depth filter improves execution; it does **not** justify assuming every negative post-fill move is an unprofitable trade. The knowledge base explicitly distinguishes post-fill movement, entry markout and realized PnL. [Knowledge-base definitions](https://github.com/olexamatej/my-quant/blob/43848fb251a95ba3eacdc36fd156c458d5538f06/wiki/concepts/adverse-selection.md)

Only the original `fit.csv` prefix was replayed: 0–2299.994079 seconds, before the original 2300-second training boundary. No validation or final-test rows were read. The measured strategy hash is `5641a49cdbfdc8cadaa349e5ef918fa595f93836f3e36637cdf81428a63c717b`. The artifact embeds its exact source, plus data and engine-source checksums, so later strategy changes do not erase the baseline. [Recorded measurement](markout_results.json)

The run reproduced the original training outcome: PnL **90,820**, **163,818** traded units, zero position penalties, and ending inventory −80. There were 4,151 partial/full fill callbacks across 2,491 filled order IDs. Each observation below is weighted by the actual filled quantity, not by order ID or callback count. [Recorded measurement](markout_results.json), [fill accounting](../simulator/simulator.py#L1179)

| Horizon | Entry markout, ticks/unit | Signed post-fill movement, ticks/unit | Eligible fill callbacks | Eligible volume | Censored callbacks / volume |
| --- | ---: | ---: | ---: | ---: | ---: |
| 100 ms | +0.4917 | −0.1227 | 4,151 | 163,818 | 0 / 0 |
| 500 ms | +0.5092 | −0.1053 | 4,148 | 163,698 | 3 / 120 |
| 1 second | +0.5184 | −0.0961 | 4,148 | 163,698 | 3 / 120 |
| 5 seconds | +0.5472 | −0.0668 | 4,136 | 163,238 | 15 / 580 |

These are measurements from [markout_results.json](markout_results.json), produced by [measure_markouts.py](measure_markouts.py). Both buy and sell fills have positive average entry markouts and negative average post-fill movements at all four horizons. At 100 ms, 2.49% of filled volume has negative entry markout, while 25.34% has negative signed post-fill movement. The initial execution advantage therefore matters to interpretation.

For side sign `d=+1` on buys and `d=−1` on sells, the calculations are:

```text
entry_markout(h) = d × (market_midpoint_at_horizon − fill_price)
post_fill_move(h) = d × (market_midpoint_at_horizon − prefill_observed_market_midpoint)
```

The midpoint uses the best visible **market-owned** bid and ask; user quotes are excluded. A missing or crossed two-sided market book is unavailable, rather than assigned an invented midpoint. The fill reference is the last public observation before the private fill callback. The engine delivers private fills during matching and its next public snapshot after the market event, so using that next snapshot as the fill's prior midpoint would look ahead. The oldest fill reference here was 30.186 ms old. Consequently the signed-movement measure can include movement during the fill-causing event; it is not a continuous contemporaneous pre-trade midpoint measurement. [Public/private event ordering](../simulator/simulator.py#L773), [fill notification](../simulator/simulator.py#L1186), [measurement implementation](measure_markouts.py)

At horizon `t+h`, the calculation uses the last public observation at or before that timestamp, never the first later observation. Fills whose horizon extends beyond the last training market event are excluded for that horizon and counted explicitly. An unavailable future midpoint is also excluded and counted separately; none occurred among uncensored fills in this run. [Measurement implementation and sell-sign/censoring checks](measure_markouts.py)

To repeat the original baseline after the production strategy changes:

```bash
.venv/bin/python - <<'PY'
import json
from pathlib import Path
report = json.loads(Path('research/markout_results.json').read_text())
Path('/tmp/qminers-markout-baseline.py').write_text(report['strategy_source'])
PY
.venv/bin/python research/measure_markouts.py --self-check
.venv/bin/python research/measure_markouts.py --strategy /tmp/qminers-markout-baseline.py --output /tmp/qminers-markout-repeat.json
```

The self-check verifies buy/sell signs, quantity weighting, missing future quotes and horizon censoring. Actual fill quantities reconcile exactly to the simulator's traded-volume result. No production strategy or simulator code was changed for this audit.

The results are training diagnostics on one previously studied tape, not independent evidence of edge. Entry markout is not realized round-trip profit: it does not charge an executable closing spread or hypothetical fees, and the replay cannot model other participants responding to the strategy. [Knowledge-base evaluation guidance](https://github.com/olexamatej/my-quant/blob/43848fb251a95ba3eacdc36fd156c458d5538f06/wiki/analyses/actual-edge.md), [replay limitations](https://github.com/olexamatej/my-quant/blob/43848fb251a95ba3eacdc36fd156c458d5538f06/wiki/concepts/realistic-backtesting.md)
