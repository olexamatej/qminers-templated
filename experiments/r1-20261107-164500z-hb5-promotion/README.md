# HB5 promotion

## Hypothesis
Combine take-replace gating and causal online calibration with the ENTRY rule to improve Round 1 PnL. Existing research is preserved in the source campaign.

## Mechanism and artifact
Promoted byte-identical from `r1-20261107-144000z-push-1m/candidates/hb5.py` in the research checkout to `strategies/hybrid_mm_hb5.py`. No parameter changes.

## Observed results and decision
Existing native-engine receipts: full PnL 696155.20; reset validation 141106.90; old tape 272607.00. Penalties are included. Validation is exposed development data, not a fresh holdout. Old-tape HB2 was 276670, so cross-market superiority is not demonstrated. Promote at the user's explicit request; no competition submission. No new backtest or tests were run for this promotion, as requested.

Source SHA-256: `f2747b98c75305e9d73efcecb9fdb62bce862259ee73be3e5bfa43cc7609bd58`.
