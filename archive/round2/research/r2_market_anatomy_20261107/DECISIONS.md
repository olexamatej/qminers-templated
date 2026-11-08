# Measurement decisions

- Registered scope before measurement in main commit `27d3cd23`; extractor before measurement in `bfc0d848`.
- Attempt 01 completed but is **not headline evidence**: a 60s continuous-two-sided-book filter retained only 37,974/177,000 grid points and only 738 points in fold 2. Reject this selection rule: 586 one-sided event states spanning only about 2.12s otherwise remove much of the tape, biasing regime coverage.
- Attempt 02 uses the last observed valid two-sided midpoint only for causal lag/variation features during missing-side episodes. The next valid quote includes the intervening observed jump. Decision and label endpoints require actual valid two-sided quotes; labels are never filled or clipped. Report the frequency of lag fallback and retained scored points. This is a methodological correction before drawing conclusions, not model selection by PnL.
- Exact market-only time-weighted spread uses valid-state durations. Five-minute and fold descriptions truncate the final interval at the corresponding upper boundary. Gridded signals are equal-time samples; they do not weight busy events more heavily.
