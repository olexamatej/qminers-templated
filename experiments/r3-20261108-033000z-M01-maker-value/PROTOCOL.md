# M01 preregistered action-value gate

Attribution: olexamatej / gpt-6.1-sol / high, detected from current session.
Parent: exact corrected C003 frozen in baseline.py. Train tape only, end exclusive 3600 s.
No validation/test or Arena submissions.

Stage 1 uses market-only native callbacks and the parent's fixed historical forecast
and FV weights (available by first OOS boundary, 1350 s). No future-fold refits.
Parent inventory is flat, no live parent orders or IOC execution: this intentionally
screens opening opportunities independently of account-path effects. Sample eligible
parent maker recommendations at most once per side per 100 ms; only target at or
better than same-side touch and spread >=2 (both actions initially passive).
Each pair is two independent 100-lot shadow LIMITs at touch and touch+side tick.
Activation t+5ms; life 250ms from activation; cancel effective t+260ms. Events at
activation see the pre-row book; events at cancel-effective time cannot fill.
Value is sum(filled lots * side * (market midpoint at/before decision+1s - fill price)).
No fill =0. Invalid midpoint or truncated endpoints are censored, never zero labels.
Keep partial fills, including cancel-flight fills. Activation crossing uses actual
opposite-side prices. Include IOC intents with zero original execution.

Shadow FIFO tracks same-side orders ahead, their IDs, quantities, explicit cancels
and better-price arrivals. Original tape path is fixed: shadow orders do not change
other actors' future orders or the parent feature stream. Visible depth is only 20
ticks; probes outside this supported region are censored. Incoming residuals are
inferred from original post-event book, so these are approximations, not independent
full impacted replays. Inputs are public only; raw event intent is used ONLY as label
machinery, never as model features. Keep original order-by-order snapshots at activation.

Six inputs: side*original forecast, side*FV, spread, log1p(queue ahead at touch),
log1p(touch volume), tanh(side*signed1s flow/1000). At flat, new touch queue ahead
and touch volume coincide; retain both declared inputs and note collinearity.
Intercept plus standardized six-input ridge, lambda=32; fit two targets: Touch value
and Improve-Touch difference. Predict Improve=Touch+difference, Wait=0. No grid.
Clip no labels. Five expanding folds: [1350,1800) ... [3150,3600), initial .375.
Fit ONLY rows whose full label endpoint < fold start. OOS labels must end < fold end.
Store prefix means/scales, coefficients, label endpoints and all OOS predictions.

Positive stage-1 gate requires incremental proxy value vs best constant action chosen
on each prefix >0, conservative paired block t>=2 (max SE over 30/60/150s blocks),
>=3/5 positive folds, and lower OOS squared error for Improve-Touch than prefix mean.
Compare reversal Improve/Touch at identical Wait decisions. Report fill coverage,
zero labels and concentration; never call proxy value strategy PnL.
Only after this gate passes implement opening-only selector in _side, keeping close
budget reserved against all outstanding same-side lots incl pending cancels, and
preserve parent closing policy, existing queues and IOC policy. Economic budget:
parent, M00 OFF, M01 selector, M02 reverse only; same five folds, fitted on prefixes.
Success >=2% PnL, paired t>=2, >=3/5 wins, penalty and max sampled fold DD <=baseline,
concentration inspected. Failed predictive gate stops economics without broadening.
