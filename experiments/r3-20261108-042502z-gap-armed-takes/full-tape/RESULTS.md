# Full-tape confirmation of ga100: results

Preregistration: [PREREGISTRATION.md](PREREGISTRATION.md) (commit `bea23514`, before any replay). Who: LufyCZ / claude-opus-5-5 / high. Two continuous native `exchange-simulator --public-depth 20 --no-logs` replays on `data/snapshots/1021586b….csv`, ~1 min each: [ga100/result.json](ga100/result.json), [c003/result.json](c003/result.json), curves `*/pnl.csv`, comparison [compare.json](compare.json) produced by [compare.py](compare.py).

| | ga100 | C003 (`f8857abc`) | Δ |
| --- | ---: | ---: | ---: |
| Whole tape PnL | 575 562.76 | 546 432.76 | +29 130 |
| Penalty | 1089.24 | 1089.24 | 0 |
| Fills / volume | 8071 / 1 002 540 | 8069 / 991 058 | +2 / +11 482 |

| Segment (30 s paired blocks) | ga100 | C003 | Δ | paired t | blocks + / − | top-3 share of Δ | worst block |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: |
| train [0, 3600) — in-sample | 351 398 | 330 085 | +21 313 | 2.04 | 39 / 33 | 72 % | −289 |
| validation [3600, 4800) | 105 013 | 100 566 | +4 447 | 1.24 | 10 / 8 | 108 % | −615 |
| test [4800, end) | 119 152 | 115 782 | +3 370 | 2.11 | 13 / 4 | 74 % | −232 |
| **unseen [3600, end) — primary** | 224 165 | 216 348 | **+7 817 (+3.6 %)** | **1.999** | 23 / 12 | 69 % | −615 |

**Primary criterion: not met.** ΣΔ > 0 holds, but the paired t is 1.999 against the preregistered ≥ 2. The threshold is not relaxed after the fact.

Observations:
- The effect has the same sign in every segment, with identical penalty and an almost identical fill count. Most blocks are untouched (Δ = 0); the worst unseen block is −615. Test alone reaches t 2.11 with 13 positive and 4 negative blocks.
- The gain is concentrated: the top three unseen blocks hold 69 % of ΣΔ (above the 50 % mechanism guideline), and in validation they hold more than all of ΣΔ.
- Unseen Δ is +3.6 % of C003's unseen PnL, smaller than the +9.0 % train walk-forward gain. Part of the train gain was selection (the window was chosen on all of train) and jump concentration.

**Decision (by the preregistered rule): not confirmed. Archive as an effect resolved only on train.** The unseen evidence is directionally consistent and the downside appears small, but it does not reach the bar. Any adoption despite that is a team decision outside this rule. Validation and test have now been used for this comparison, so they cannot confirm a retuned version.

## Arena submission

On 2026-11-08, shortly before the 05:00 UTC Round 3 close, the user (LufyCZ) submitted [ga100_frozen.py](ga100_frozen.py) (SHA-256 `e7bd15e0dbf0dfbd258abddc873c6d1984d11d8151845ac6107f05e0b4892005`) with `submit_strategy.py` from their own terminal, on their explicit decision and after these results. No receipt is stored here, and the evaluation outcome and final selection were not checked from this session. Per the dashboard info, the latest successful submission becomes the default final unless another is selected.
