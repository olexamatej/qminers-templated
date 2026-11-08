# Round 4: recover passive execution opportunities

Attribution: gpt-6-astra, high reasoning effort. Baseline frozen from
`/tmp/qminers-clean-round4/strategies/round4_synthesis.py` at SHA-256
`fcb312dc01e724f0350e6ef0fb8eeca7a41b16a3238a3f97402e0095b864090d`.

All evaluation uses every row of the Round 4 public TRAIN, one continuous account,
5ms actions, penalty-free ±100 and hard cap1000. `evaluate.py` from clean/round4
uses `simulator.simulator`; this checkout has no compiled `_engine_native` extension.
No exchange or data changes, submissions, shared source edits, or fitted coefficients.

## Hypotheses

1. `closing.py`: the wide-spread edge floor can leave reducing inventory behind
   the touch. Offer only inventory-closing quantity at a fair-supported inside
   price. Reserve all existing same-side exposure, including cancellation pending.
   This is more selective than the previously rejected broad inventory skew.
2. `recovery.py`: the 5s volatility gate suppresses every passive quote even after
   the touch has stabilized. Resume only the forecast-side passive quote once the
   spread is1 and touch age>=200ms. Leave volatile takers, ride entries/exits and
   their state transitions unchanged. Before measurement, use forecast sign
   rather than0.6 because0.6 would overlap the existing0.5 taker threshold and
   exercise little additional inventory capacity. This revision is timestamped
   in `preregistration.json`; no variant outcomes had been observed.

## Verification

`check.py` is a temporary local behavior check, outside project CI. It verifies
closing size70 with30 lots already pending, no closing addition with100 pending,
forecast-aligned recovery on stable spread1, no recovery on unstable/wide/zero
forecast, and unchanged ASTs of rider/taker/unwind/private-event methods.
`check.log` contains the passing output. Actual complete replay is the principal
behavior evidence. `analyze.py` checks common timestamps, final PnL accounting and
5999.993427s elapsed end, and computes risk/distribution from saved1s curves.

`baseline-run` reproduces every saved synthesis result metric exactly: PnL
1,309,303.69; penalty13,699.31;7,999 fills;881,334 traded lots; final inventory100.
The drawdown computed from the1s curve is3,144. This is sampled, not intrasecond.

## Results

See `summary.json` and each `*-run/{result.json,metadata.json,pnl.csv}`.

All tested settings and sources are retained, including failures. Chronological
fifths and block statistics describe TRAIN behavior, not unseen-data evidence.

The rider's code is unchanged, but changing inventory before a ride can change
its fills and PnL. These are whole-policy comparisons; identical rider source
must not be interpreted as identical rider outcomes.

The wide-spread closing variant loses 80,217.98 (6.13%), with sampled drawdown
8,734 versus 3,144 despite a lower penalty. It increases fills from 7,999 to
9,891. This rejects the hypothesis that more rapid, fair-supported closing by
itself improves this parent policy. Four of five chronological fifths lose.

Directional recovery quotes lose 747 (0.057%), with unchanged penalty and sampled
drawdown. All five fifths lose, and only 37 extra fills occur. This is not a
material untapped source of PnL. No nearby timing search was run.

The third mechanism, `aligned_calibration.py`, changes one invocation so the
calibrator receives the actual calm trading score including CT_FV times FV.
No fitted coefficients or thresholds change. Its registration predates its run.

Calibration alignment gives the identical result JSON and entire PnL CSV byte for
byte: PnL1,309,303.69; zero measured policy difference. This checks observed
accounting, not an action-stream identity proof. Do not claim a contribution.

Decision: reject closing and recovery, retain calibration as an observed no-op.
All four full replay processes completed with exit0. All captured simulator/data
input hashes remained unchanged at completion. No additional search is warranted
from these outcomes. The existing synthesis remains the best model in this lane.
