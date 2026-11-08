# C006 Round 3 Arena evaluation

The user authorized: “submit our best strategy for round3 for eval”. The registered
`r3-regime-fv-dmr` candidate was submitted once, unchanged, at
2026-11-08 02:46:27 UTC. Attribution detected from this session:
LufyCZ / `gpt-6.1-sol` / `high`.

Exact uploaded [source](strategy.py): 51,081 bytes, SHA-256
`daf1eb821594fc10f7b3f60cc5ff218de4be8df4359ae8acfec5ca8995e4ec55`,
matching `strategies/hybrid_mm_r3_regime_fv_dmr.py` and the active registry.
Static checks covered syntax, the single BaseStrategy subclass, no required
constructor arguments, imports, prohibited calls/dunder access, and file size.
These checks are not a complete replica of the server sandbox.

Selection follows the existing C006 promotion in [the sprint report](../../../../sprint/README.md):
train expanding WF 221,017.56 versus C003 217,012; previously authorized validation
103,492 versus 101,482. Its small lead over C003 remains inside train noise
(paired t approximately 0.79), not a demonstrated statistical gain. Screening
saved newer comparable variants found no advance: higher development scores
came from archived controls or changes below the paired-t threshold. No new
strategy changes, fits, local validation/test replays, or tuning were performed.

Authenticated [preflight](before.json) confirmed Round 3
`458cc469-053e-44de-92cc-a78d15c5f6cb`, submissions open until 05:00 UTC,
2/15 submissions already used, and no evaluation running. The prior selected
public evaluation scored 876,110.12. The existing `submit_strategy.submit_strategy`
function uploaded the frozen snapshot and queued the evaluation.

Arena evaluation:
[27e20d48-4155-4618-8251-730db6ee8054](https://arena.qminers.com/dashboard/submissions/27e20d48-4155-4618-8251-730db6ee8054).
[Authorization/source identity](request.json), [receipt](receipt.json),
[latest authenticated status](latest-status.json).

## Completed result

At 02:54:21 UTC the authenticated API confirmed **COMPLETED**, public score
**979,833.08**, and **isFinal=true**. This is **103,722.96 (+11.84%)** above
the previously selected public evaluation (876,110.12). The server selected C006
automatically; no manual final-selection mutation was needed. Round 3 has
**3/15 submissions used** and no evaluation in progress.

Runtime: 447,892 ms (7 min 27.892 s), below the 15-minute limit. Metrics:
16,329 fills, 1,973,051 traded lots, ending inventory -17, cash 1,151,407,
mark price 10,035, breach penalty 978.92, reported PnL SE 46,333.64.
Absolute inventory quantiles Q50/Q68/Q95/Q99.7 are all 100 lots.

[Completed API evidence](completed.json), [summary](summary.json).
This is a public evaluation, not the private competition score. No result archive
or full event logs were downloaded or analyzed. Tokens and signed download URLs
are excluded from saved evidence.
