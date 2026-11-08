# Fill-role diagnostics: HB5 → TSL0 → TSL0+CAL0 → TSL0+VOL21

**Research-only post-hoc analysis; no replay was run.** The existing `logs/r2if/*-f*` records are fixed R1-weight diagnostic logs. They describe fill mechanics and are **not the current R2-refit benchmark**. Current scope permits economic conclusions only from R2-refit runs; this fixed-weight report is mechanism-only. Any `*-refit-f*` directories are analyzed separately under their own cohort and are never pooled with fixed weights.

Analyst attribution: Dominik Huml / gpt-6-luna / xhigh (as requested).

Input root: `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if`. Output generation is reproducible with `python analyze.py --logs /home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/logs/r2if --out /home/dev/.t3/worktrees/qminers-templated/t3-d86323d1/research/r2_fill_roles_20261107`.

## Definitions and limits

- Policies remain separate throughout; F2 and F3 are never pooled. `tc` maps to TSL0+CAL0. Cohorts separate the existing fixed R1 weights from R2 refit logs.
- Fill action class: if `inv_before × sign < 0`, `qty > |inv_before|` is `flip`, otherwise `reduce` (equality reaches flat); if the product is zero or positive, it is `increase`.
- Takes are `kind=8`; `kind=9` unwind is reported in transition changes but excluded from takes and passive summaries. Passive fills are `kind<8`: at touch (0), improve (1), and behind (<0).
- Markout per lot is `sign × (market-only mid at the last book row ≤ t+h − fill price)`; aggregation weights by `qty`. The market-only mid is `(b1+a1)/2`. Markout is not realized PnL.
- Volatility is the causal trailing 10 s sum of absolute consecutive market-only mid changes, computed from `book.csv` with the same cumulative/searchsorted method as the existing VOL21 verification. Fill bins use the last callback strictly before the fill: low ≤13, mid (13,28], high >28.
- VOL21 widening time share is duration-weighted: each callback's `sum|Δmid|>21` state is held until the next callback; the final interval ends at `engine_final_us`.
- Event matching uses the available multiset key `(t_us, sign, price, qty, kind)`; these logs have no order ID. `inv_before` and `pred` are not identity fields. Matched events whose action class changes are listed separately. Added/removed unmatched records describe observed log differences, not causal effects of a policy change.
- The tercile thresholds are fixed at 13 and 28 as specified by the prior diagnostic pattern, not re-estimated per policy/fold. The VOL21 removed-fill table gives the removed events' markout measured in TSL0's book.

## Cohort availability

| cohort | runs |
| --- | --- |
| fixed-R1 | 8 |
| R2-refit | 0 |

## fixed-R1

### Inputs

| fold | policy | log directory | fills |
| --- | --- | --- | --- |
| 2 | HB5 | hb5-f2 | 1678 |
| 2 | TSL0 | tsl0-f2 | 1773 |
| 2 | TSL0+CAL0 | tc-f2 | 1773 |
| 2 | TSL0+VOL21 | vol21-f2 | 1001 |
| 3 | HB5 | hb5-f3 | 1560 |
| 3 | TSL0 | tsl0-f3 | 1611 |
| 3 | TSL0+CAL0 | tc-f3 | 1689 |
| 3 | TSL0+VOL21 | vol21-f3 | 1196 |

### Policy progression: exact fill events added and removed

Event identity is `(t_us, sign, price, qty, kind)` as a multiset. `inv_before` and `pred` are attributes. Rows matched on that identity may still be reclassified if inventory before the fill changed.

| fold | comparison | matched_fills | removed_fills | removed_lots | added_fills | added_lots | net_lots |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | HB5 → TSL0 | 1541 | 137 | 11249 | 232 | 16339 | 5090 |
| 2 | TSL0 → TSL0+CAL0 | 1773 | 0 | 0 | 0 | 0 | 0 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | 811 | 962 | 62484 | 190 | 17680 | -44804 |
| 2 | TSL0 → TSL0+VOL21 | 811 | 962 | 62484 | 190 | 17680 | -44804 |
| 3 | HB5 → TSL0 | 1456 | 104 | 7051 | 155 | 11013 | 3962 |
| 3 | TSL0 → TSL0+CAL0 | 1438 | 173 | 10066 | 251 | 15078 | 5012 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | 898 | 791 | 48682 | 298 | 20028 | -28654 |
| 3 | TSL0 → TSL0+VOL21 | 1061 | 550 | 34589 | 135 | 10947 | -23642 |

Added/removed fills grouped by fill kind and inventory action class (counts and lots):

| fold | comparison | direction | kind_name | action_class | fills | lots |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | HB5 → TSL0 | added | at_touch | flip | 25 | 3383 |
| 2 | HB5 → TSL0 | added | at_touch | increase | 26 | 987 |
| 2 | HB5 → TSL0 | added | at_touch | reduce | 14 | 470 |
| 2 | HB5 → TSL0 | added | behind | flip | 8 | 1196 |
| 2 | HB5 → TSL0 | added | behind | increase | 6 | 127 |
| 2 | HB5 → TSL0 | added | behind | reduce | 9 | 394 |
| 2 | HB5 → TSL0 | added | improve | flip | 10 | 824 |
| 2 | HB5 → TSL0 | added | improve | increase | 12 | 499 |
| 2 | HB5 → TSL0 | added | improve | reduce | 8 | 193 |
| 2 | HB5 → TSL0 | added | take | flip | 41 | 6018 |
| 2 | HB5 → TSL0 | added | take | increase | 29 | 1147 |
| 2 | HB5 → TSL0 | added | take | reduce | 36 | 912 |
| 2 | HB5 → TSL0 | added | unwind | reduce | 8 | 189 |
| 2 | HB5 → TSL0 | removed | at_touch | flip | 34 | 4964 |
| 2 | HB5 → TSL0 | removed | at_touch | increase | 25 | 906 |
| 2 | HB5 → TSL0 | removed | at_touch | reduce | 16 | 489 |
| 2 | HB5 → TSL0 | removed | behind | flip | 5 | 653 |
| 2 | HB5 → TSL0 | removed | behind | increase | 10 | 395 |
| 2 | HB5 → TSL0 | removed | behind | reduce | 5 | 157 |
| 2 | HB5 → TSL0 | removed | improve | flip | 6 | 858 |
| 2 | HB5 → TSL0 | removed | improve | increase | 6 | 212 |
| 2 | HB5 → TSL0 | removed | improve | reduce | 9 | 209 |
| 2 | HB5 → TSL0 | removed | take | flip | 13 | 2082 |
| 2 | HB5 → TSL0 | removed | take | increase | 5 | 233 |
| 2 | HB5 → TSL0 | removed | take | reduce | 1 | 15 |
| 2 | HB5 → TSL0 | removed | unwind | reduce | 2 | 76 |
| 2 | TSL0 → TSL0+VOL21 | added | at_touch | flip | 18 | 2561 |
| 2 | TSL0 → TSL0+VOL21 | added | at_touch | increase | 6 | 363 |
| 2 | TSL0 → TSL0+VOL21 | added | at_touch | reduce | 12 | 475 |
| 2 | TSL0 → TSL0+VOL21 | added | behind | flip | 56 | 9186 |
| 2 | TSL0 → TSL0+VOL21 | added | behind | increase | 32 | 1386 |
| 2 | TSL0 → TSL0+VOL21 | added | behind | reduce | 33 | 1422 |
| 2 | TSL0 → TSL0+VOL21 | added | improve | flip | 1 | 163 |
| 2 | TSL0 → TSL0+VOL21 | added | take | flip | 10 | 1453 |
| 2 | TSL0 → TSL0+VOL21 | added | take | increase | 9 | 449 |
| 2 | TSL0 → TSL0+VOL21 | added | take | reduce | 13 | 222 |
| 2 | TSL0 → TSL0+VOL21 | removed | at_touch | flip | 200 | 27065 |
| 2 | TSL0 → TSL0+VOL21 | removed | at_touch | increase | 204 | 6390 |
| 2 | TSL0 → TSL0+VOL21 | removed | at_touch | reduce | 202 | 6606 |
| 2 | TSL0 → TSL0+VOL21 | removed | behind | flip | 31 | 4010 |
| 2 | TSL0 → TSL0+VOL21 | removed | behind | increase | 34 | 1159 |
| 2 | TSL0 → TSL0+VOL21 | removed | behind | reduce | 24 | 849 |
| 2 | TSL0 → TSL0+VOL21 | removed | improve | flip | 46 | 6144 |
| 2 | TSL0 → TSL0+VOL21 | removed | improve | increase | 51 | 1502 |
| 2 | TSL0 → TSL0+VOL21 | removed | improve | reduce | 58 | 1902 |
| 2 | TSL0 → TSL0+VOL21 | removed | take | flip | 34 | 4799 |
| 2 | TSL0 → TSL0+VOL21 | removed | take | increase | 32 | 1111 |
| 2 | TSL0 → TSL0+VOL21 | removed | take | reduce | 38 | 758 |
| 2 | TSL0 → TSL0+VOL21 | removed | unwind | reduce | 8 | 189 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | at_touch | flip | 18 | 2561 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | at_touch | increase | 6 | 363 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | at_touch | reduce | 12 | 475 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | behind | flip | 56 | 9186 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | behind | increase | 32 | 1386 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | behind | reduce | 33 | 1422 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | improve | flip | 1 | 163 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | take | flip | 10 | 1453 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | take | increase | 9 | 449 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | added | take | reduce | 13 | 222 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | at_touch | flip | 200 | 27065 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | at_touch | increase | 204 | 6390 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | at_touch | reduce | 202 | 6606 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | behind | flip | 31 | 4010 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | behind | increase | 34 | 1159 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | behind | reduce | 24 | 849 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | improve | flip | 46 | 6144 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | improve | increase | 51 | 1502 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | improve | reduce | 58 | 1902 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | take | flip | 34 | 4799 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | take | increase | 32 | 1111 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | take | reduce | 38 | 758 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | removed | unwind | reduce | 8 | 189 |
| 3 | HB5 → TSL0 | added | at_touch | flip | 22 | 3180 |
| 3 | HB5 → TSL0 | added | at_touch | increase | 15 | 293 |
| 3 | HB5 → TSL0 | added | at_touch | reduce | 8 | 238 |
| 3 | HB5 → TSL0 | added | behind | flip | 9 | 1067 |
| 3 | HB5 → TSL0 | added | behind | increase | 9 | 420 |
| 3 | HB5 → TSL0 | added | behind | reduce | 11 | 319 |
| 3 | HB5 → TSL0 | added | improve | flip | 6 | 728 |
| 3 | HB5 → TSL0 | added | improve | increase | 13 | 364 |
| 3 | HB5 → TSL0 | added | improve | reduce | 4 | 211 |
| 3 | HB5 → TSL0 | added | take | flip | 22 | 3317 |
| 3 | HB5 → TSL0 | added | take | increase | 19 | 327 |
| 3 | HB5 → TSL0 | added | take | reduce | 17 | 549 |
| 3 | HB5 → TSL0 | removed | at_touch | flip | 23 | 2744 |
| 3 | HB5 → TSL0 | removed | at_touch | increase | 19 | 853 |
| 3 | HB5 → TSL0 | removed | at_touch | reduce | 12 | 551 |
| 3 | HB5 → TSL0 | removed | behind | flip | 2 | 274 |
| 3 | HB5 → TSL0 | removed | behind | increase | 7 | 295 |
| 3 | HB5 → TSL0 | removed | behind | reduce | 2 | 69 |
| 3 | HB5 → TSL0 | removed | improve | flip | 5 | 707 |
| 3 | HB5 → TSL0 | removed | improve | increase | 7 | 342 |
| 3 | HB5 → TSL0 | removed | improve | reduce | 4 | 135 |
| 3 | HB5 → TSL0 | removed | take | flip | 5 | 412 |
| 3 | HB5 → TSL0 | removed | take | increase | 5 | 347 |
| 3 | HB5 → TSL0 | removed | take | reduce | 4 | 126 |
| 3 | HB5 → TSL0 | removed | unwind | reduce | 9 | 196 |
| 3 | TSL0 → TSL0+CAL0 | added | at_touch | flip | 21 | 2805 |
| 3 | TSL0 → TSL0+CAL0 | added | at_touch | increase | 37 | 1554 |
| 3 | TSL0 → TSL0+CAL0 | added | at_touch | reduce | 20 | 479 |
| 3 | TSL0 → TSL0+CAL0 | added | behind | flip | 15 | 1781 |
| 3 | TSL0 → TSL0+CAL0 | added | behind | increase | 17 | 418 |
| 3 | TSL0 → TSL0+CAL0 | added | behind | reduce | 19 | 743 |
| 3 | TSL0 → TSL0+CAL0 | added | improve | reduce | 1 | 44 |
| 3 | TSL0 → TSL0+CAL0 | added | take | flip | 39 | 5575 |
| 3 | TSL0 → TSL0+CAL0 | added | take | increase | 35 | 819 |
| 3 | TSL0 → TSL0+CAL0 | added | take | reduce | 47 | 860 |
| 3 | TSL0 → TSL0+CAL0 | removed | at_touch | flip | 44 | 5534 |
| 3 | TSL0 → TSL0+CAL0 | removed | at_touch | increase | 52 | 1448 |
| 3 | TSL0 → TSL0+CAL0 | removed | at_touch | reduce | 54 | 1607 |
| 3 | TSL0 → TSL0+CAL0 | removed | behind | flip | 4 | 687 |
| 3 | TSL0 → TSL0+CAL0 | removed | behind | increase | 9 | 277 |
| 3 | TSL0 → TSL0+CAL0 | removed | behind | reduce | 6 | 116 |
| 3 | TSL0 → TSL0+CAL0 | removed | take | flip | 2 | 387 |
| 3 | TSL0 → TSL0+CAL0 | removed | take | increase | 2 | 10 |
| 3 | TSL0 → TSL0+VOL21 | added | at_touch | flip | 9 | 1277 |
| 3 | TSL0 → TSL0+VOL21 | added | at_touch | increase | 12 | 401 |
| 3 | TSL0 → TSL0+VOL21 | added | at_touch | reduce | 9 | 417 |
| 3 | TSL0 → TSL0+VOL21 | added | behind | flip | 34 | 5509 |
| 3 | TSL0 → TSL0+VOL21 | added | behind | increase | 18 | 707 |
| 3 | TSL0 → TSL0+VOL21 | added | behind | reduce | 17 | 802 |
| 3 | TSL0 → TSL0+VOL21 | added | improve | flip | 1 | 105 |
| 3 | TSL0 → TSL0+VOL21 | added | improve | increase | 1 | 49 |
| 3 | TSL0 → TSL0+VOL21 | added | improve | reduce | 5 | 66 |
| 3 | TSL0 → TSL0+VOL21 | added | take | flip | 8 | 1027 |
| 3 | TSL0 → TSL0+VOL21 | added | take | increase | 13 | 336 |
| 3 | TSL0 → TSL0+VOL21 | added | take | reduce | 7 | 243 |
| 3 | TSL0 → TSL0+VOL21 | added | unwind | reduce | 1 | 8 |
| 3 | TSL0 → TSL0+VOL21 | removed | at_touch | flip | 102 | 13585 |
| 3 | TSL0 → TSL0+VOL21 | removed | at_touch | increase | 99 | 2839 |
| 3 | TSL0 → TSL0+VOL21 | removed | at_touch | reduce | 101 | 3191 |
| 3 | TSL0 → TSL0+VOL21 | removed | behind | flip | 20 | 2820 |
| 3 | TSL0 → TSL0+VOL21 | removed | behind | increase | 24 | 825 |
| 3 | TSL0 → TSL0+VOL21 | removed | behind | reduce | 25 | 822 |
| 3 | TSL0 → TSL0+VOL21 | removed | improve | flip | 31 | 3853 |
| 3 | TSL0 → TSL0+VOL21 | removed | improve | increase | 46 | 1338 |
| 3 | TSL0 → TSL0+VOL21 | removed | improve | reduce | 38 | 1350 |
| 3 | TSL0 → TSL0+VOL21 | removed | take | flip | 21 | 2895 |
| 3 | TSL0 → TSL0+VOL21 | removed | take | increase | 24 | 428 |
| 3 | TSL0 → TSL0+VOL21 | removed | take | reduce | 19 | 643 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | at_touch | flip | 52 | 6627 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | at_touch | increase | 62 | 1802 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | at_touch | reduce | 62 | 1993 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | behind | flip | 36 | 5870 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | behind | increase | 27 | 984 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | behind | reduce | 23 | 918 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | improve | flip | 1 | 105 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | improve | increase | 1 | 49 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | improve | reduce | 5 | 66 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | take | flip | 8 | 1027 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | take | increase | 13 | 336 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | take | reduce | 7 | 243 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | added | unwind | reduce | 1 | 8 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | at_touch | flip | 122 | 16206 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | at_touch | increase | 134 | 4346 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | at_touch | reduce | 120 | 3639 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | behind | flip | 33 | 4275 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | behind | increase | 41 | 1243 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | behind | reduce | 44 | 1565 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | improve | flip | 31 | 3853 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | improve | increase | 46 | 1338 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | improve | reduce | 39 | 1394 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | take | flip | 58 | 8083 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | take | increase | 57 | 1237 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | removed | take | reduce | 66 | 1503 |

Matched execution events whose inventory action class changed:

| fold | comparison | kind_name | from_class | to_class | fills | lots |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | HB5 → TSL0 | at_touch | increase | reduce | 2 | 20 |
| 2 | HB5 → TSL0 | at_touch | reduce | flip | 1 | 8 |
| 2 | HB5 → TSL0 | behind | flip | reduce | 1 | 34 |
| 2 | HB5 → TSL0 | behind | reduce | flip | 1 | 34 |
| 2 | HB5 → TSL0 | improve | flip | reduce | 1 | 34 |
| 2 | TSL0 → TSL0+VOL21 | take | increase | flip | 2 | 146 |
| 2 | TSL0 → TSL0+VOL21 | take | increase | reduce | 2 | 49 |
| 2 | TSL0 → TSL0+VOL21 | take | reduce | increase | 1 | 2 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | take | increase | flip | 2 | 146 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | take | increase | reduce | 2 | 49 |
| 2 | TSL0+CAL0 → TSL0+VOL21 | take | reduce | increase | 1 | 2 |
| 3 | HB5 → TSL0 | at_touch | flip | increase | 1 | 64 |
| 3 | HB5 → TSL0 | at_touch | increase | flip | 1 | 50 |
| 3 | HB5 → TSL0 | at_touch | reduce | flip | 1 | 20 |
| 3 | HB5 → TSL0 | at_touch | reduce | increase | 1 | 1 |
| 3 | HB5 → TSL0 | behind | flip | reduce | 1 | 75 |
| 3 | HB5 → TSL0 | improve | flip | reduce | 1 | 3 |
| 3 | HB5 → TSL0 | improve | reduce | flip | 2 | 142 |
| 3 | TSL0 → TSL0+CAL0 | at_touch | flip | reduce | 1 | 72 |
| 3 | TSL0 → TSL0+CAL0 | at_touch | increase | reduce | 2 | 57 |
| 3 | TSL0 → TSL0+CAL0 | at_touch | reduce | flip | 3 | 76 |
| 3 | TSL0 → TSL0+CAL0 | at_touch | reduce | increase | 5 | 118 |
| 3 | TSL0 → TSL0+CAL0 | behind | increase | reduce | 7 | 175 |
| 3 | TSL0 → TSL0+CAL0 | behind | reduce | flip | 1 | 13 |
| 3 | TSL0 → TSL0+CAL0 | behind | reduce | increase | 1 | 1 |
| 3 | TSL0 → TSL0+VOL21 | at_touch | reduce | increase | 1 | 13 |
| 3 | TSL0 → TSL0+VOL21 | improve | flip | reduce | 1 | 39 |
| 3 | TSL0 → TSL0+VOL21 | take | reduce | increase | 1 | 1 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | at_touch | flip | reduce | 3 | 76 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | at_touch | increase | reduce | 5 | 118 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | at_touch | reduce | flip | 1 | 72 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | at_touch | reduce | increase | 3 | 70 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | behind | flip | reduce | 1 | 13 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | behind | increase | reduce | 1 | 1 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | behind | reduce | increase | 7 | 175 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | improve | flip | reduce | 1 | 39 |
| 3 | TSL0+CAL0 → TSL0+VOL21 | take | reduce | increase | 1 | 1 |

### Takes (`kind=8`), by policy, fold, and inventory action class

Markout is `sign × (market-only mid at as-of horizon − fill price)`, lot-weighted. Values are ticks per lot; `lots` is filled volume.

| fold | policy | action_class | fills | lots | mo_1s | mo_5s | mo_30s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | HB5 | flip | 59 | 8332 | 0.94 | 1.90 | 2.37 |
| 2 | HB5 | increase | 52 | 1771 | 0.97 | 1.30 | 3.84 |
| 2 | HB5 | reduce | 74 | 1543 | 1.52 | 3.48 | 4.45 |
| 2 | TSL0 | flip | 87 | 12268 | 1.54 | 1.72 | 3.48 |
| 2 | TSL0 | increase | 76 | 2685 | 2.44 | 2.57 | 2.72 |
| 2 | TSL0 | reduce | 109 | 2440 | 1.97 | 3.99 | 7.99 |
| 2 | TSL0+CAL0 | flip | 87 | 12268 | 1.54 | 1.72 | 3.48 |
| 2 | TSL0+CAL0 | increase | 76 | 2685 | 2.44 | 2.57 | 2.72 |
| 2 | TSL0+CAL0 | reduce | 109 | 2440 | 1.97 | 3.99 | 7.99 |
| 2 | TSL0+VOL21 | flip | 65 | 9068 | 0.95 | 0.23 | 1.98 |
| 2 | TSL0+VOL21 | increase | 50 | 1830 | 1.52 | 1.30 | 5.73 |
| 2 | TSL0+VOL21 | reduce | 85 | 1951 | 1.61 | 0.90 | 0.68 |
| 3 | HB5 | flip | 37 | 5116 | 0.62 | 2.51 | 2.07 |
| 3 | HB5 | increase | 38 | 1104 | -0.73 | -2.26 | -3.91 |
| 3 | HB5 | reduce | 28 | 859 | 0.69 | -0.31 | -6.18 |
| 3 | TSL0 | flip | 54 | 8021 | 1.44 | 2.02 | 2.11 |
| 3 | TSL0 | increase | 52 | 1084 | 1.06 | 0.36 | 0.13 |
| 3 | TSL0 | reduce | 41 | 1282 | 1.14 | -0.73 | -6.19 |
| 3 | TSL0+CAL0 | flip | 91 | 13209 | 1.00 | 1.30 | 1.31 |
| 3 | TSL0+CAL0 | increase | 85 | 1893 | 0.65 | -0.29 | -4.13 |
| 3 | TSL0+CAL0 | reduce | 88 | 2142 | 0.94 | -0.28 | -1.08 |
| 3 | TSL0+VOL21 | flip | 41 | 6153 | 0.55 | 2.30 | 3.57 |
| 3 | TSL0+VOL21 | increase | 42 | 993 | 1.09 | 1.90 | 0.36 |
| 3 | TSL0+VOL21 | reduce | 28 | 881 | 1.44 | 0.74 | -5.76 |

### Passive fills by trailing-volatility tercile and inventory action class

Passive means `kind<8` (touch, improve, or behind); tercile boundaries are fixed at 13 and 28. The fill uses the last logged callback strictly before its event. Markouts are per lot.

| fold | policy | vol_bin | action_class | fills | lots | mo_1s | mo_5s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | HB5 | low ≤13 | flip | 155 | 19430 | 0.08 | 0.13 |
| 2 | HB5 | low ≤13 | increase | 158 | 5412 | 0.24 | 0.08 |
| 2 | HB5 | low ≤13 | reduce | 162 | 4920 | 0.26 | -0.09 |
| 2 | HB5 | mid (13,28] | flip | 102 | 13746 | 0.31 | 0.13 |
| 2 | HB5 | mid (13,28] | increase | 78 | 2861 | -0.07 | -0.16 |
| 2 | HB5 | mid (13,28] | reduce | 94 | 3241 | 0.58 | 0.88 |
| 2 | HB5 | high >28 | flip | 241 | 33699 | -1.27 | -1.29 |
| 2 | HB5 | high >28 | increase | 255 | 7889 | -1.41 | -1.17 |
| 2 | HB5 | high >28 | reduce | 246 | 7840 | 0.46 | -0.80 |
| 2 | TSL0 | low ≤13 | flip | 152 | 18690 | 0.09 | 0.13 |
| 2 | TSL0 | low ≤13 | increase | 160 | 5633 | 0.22 | 0.10 |
| 2 | TSL0 | low ≤13 | reduce | 151 | 4580 | 0.21 | -0.23 |
| 2 | TSL0 | mid (13,28] | flip | 105 | 14103 | 0.32 | 0.18 |
| 2 | TSL0 | mid (13,28] | increase | 81 | 2886 | -0.06 | -0.18 |
| 2 | TSL0 | mid (13,28] | reduce | 101 | 3492 | 0.58 | 0.90 |
| 2 | TSL0 | high >28 | flip | 239 | 32984 | -1.37 | -1.48 |
| 2 | TSL0 | high >28 | increase | 251 | 7723 | -1.66 | -1.27 |
| 2 | TSL0 | high >28 | reduce | 253 | 8177 | 0.22 | -0.89 |
| 2 | TSL0+CAL0 | low ≤13 | flip | 152 | 18690 | 0.09 | 0.13 |
| 2 | TSL0+CAL0 | low ≤13 | increase | 160 | 5633 | 0.22 | 0.10 |
| 2 | TSL0+CAL0 | low ≤13 | reduce | 151 | 4580 | 0.21 | -0.23 |
| 2 | TSL0+CAL0 | mid (13,28] | flip | 105 | 14103 | 0.32 | 0.18 |
| 2 | TSL0+CAL0 | mid (13,28] | increase | 81 | 2886 | -0.06 | -0.18 |
| 2 | TSL0+CAL0 | mid (13,28] | reduce | 101 | 3492 | 0.58 | 0.90 |
| 2 | TSL0+CAL0 | high >28 | flip | 239 | 32984 | -1.37 | -1.48 |
| 2 | TSL0+CAL0 | high >28 | increase | 251 | 7723 | -1.66 | -1.27 |
| 2 | TSL0+CAL0 | high >28 | reduce | 253 | 8177 | 0.22 | -0.89 |
| 2 | TSL0+VOL21 | low ≤13 | flip | 148 | 18266 | 0.08 | 0.13 |
| 2 | TSL0+VOL21 | low ≤13 | increase | 155 | 5348 | 0.19 | 0.10 |
| 2 | TSL0+VOL21 | low ≤13 | reduce | 149 | 4474 | 0.22 | -0.22 |
| 2 | TSL0+VOL21 | mid (13,28] | flip | 78 | 11476 | 0.26 | 0.22 |
| 2 | TSL0+VOL21 | mid (13,28] | increase | 53 | 2081 | 0.35 | -0.16 |
| 2 | TSL0+VOL21 | mid (13,28] | reduce | 78 | 2719 | 0.43 | 0.70 |
| 2 | TSL0+VOL21 | high >28 | flip | 68 | 10726 | -2.81 | -2.72 |
| 2 | TSL0+VOL21 | high >28 | increase | 33 | 1511 | -1.49 | -1.99 |
| 2 | TSL0+VOL21 | high >28 | reduce | 39 | 1596 | -2.04 | -0.78 |
| 3 | HB5 | low ≤13 | flip | 166 | 20989 | 0.07 | 0.17 |
| 3 | HB5 | low ≤13 | increase | 180 | 5833 | 0.33 | 0.18 |
| 3 | HB5 | low ≤13 | reduce | 171 | 5378 | 0.55 | 0.67 |
| 3 | HB5 | mid (13,28] | flip | 147 | 18523 | -0.09 | -0.46 |
| 3 | HB5 | mid (13,28] | increase | 168 | 4851 | 0.28 | -1.72 |
| 3 | HB5 | mid (13,28] | reduce | 189 | 5736 | 0.15 | 0.32 |
| 3 | HB5 | high >28 | flip | 127 | 16455 | -0.97 | -1.25 |
| 3 | HB5 | high >28 | increase | 153 | 4949 | -0.66 | -0.69 |
| 3 | HB5 | high >28 | reduce | 147 | 5069 | -0.85 | 0.70 |
| 3 | TSL0 | low ≤13 | flip | 165 | 20975 | 0.07 | 0.18 |
| 3 | TSL0 | low ≤13 | increase | 179 | 5761 | 0.33 | 0.17 |
| 3 | TSL0 | low ≤13 | reduce | 171 | 5407 | 0.54 | 0.73 |
| 3 | TSL0 | mid (13,28] | flip | 147 | 18381 | -0.11 | -0.53 |
| 3 | TSL0 | mid (13,28] | increase | 167 | 4776 | 0.29 | -1.75 |
| 3 | TSL0 | mid (13,28] | reduce | 193 | 5856 | 0.18 | 0.31 |
| 3 | TSL0 | high >28 | flip | 136 | 17931 | -0.90 | -0.81 |
| 3 | TSL0 | high >28 | increase | 160 | 4698 | -1.04 | -0.49 |
| 3 | TSL0 | high >28 | reduce | 146 | 4848 | -1.44 | 0.05 |
| 3 | TSL0+CAL0 | low ≤13 | flip | 153 | 19286 | 0.07 | 0.23 |
| 3 | TSL0+CAL0 | low ≤13 | increase | 166 | 5744 | 0.32 | 0.26 |
| 3 | TSL0+CAL0 | low ≤13 | reduce | 144 | 4739 | 0.63 | 0.86 |
| 3 | TSL0+CAL0 | mid (13,28] | flip | 152 | 18762 | -0.12 | -0.60 |
| 3 | TSL0+CAL0 | mid (13,28] | increase | 169 | 4855 | 0.39 | -1.69 |
| 3 | TSL0+CAL0 | mid (13,28] | reduce | 200 | 6163 | 0.17 | 0.48 |
| 3 | TSL0+CAL0 | high >28 | flip | 134 | 17621 | -0.90 | -0.80 |
| 3 | TSL0+CAL0 | high >28 | increase | 161 | 4770 | -1.06 | -0.52 |
| 3 | TSL0+CAL0 | high >28 | reduce | 146 | 4848 | -1.44 | 0.05 |
| 3 | TSL0+VOL21 | low ≤13 | flip | 171 | 21767 | 0.10 | 0.18 |
| 3 | TSL0+VOL21 | low ≤13 | increase | 180 | 5834 | 0.34 | 0.17 |
| 3 | TSL0+VOL21 | low ≤13 | reduce | 175 | 5357 | 0.53 | 0.74 |
| 3 | TSL0+VOL21 | mid (13,28] | flip | 120 | 15070 | -0.20 | -0.84 |
| 3 | TSL0+VOL21 | mid (13,28] | increase | 156 | 4475 | 0.23 | -1.68 |
| 3 | TSL0+VOL21 | mid (13,28] | reduce | 170 | 5350 | 0.35 | 0.32 |
| 3 | TSL0+VOL21 | high >28 | flip | 47 | 7044 | -0.75 | -1.03 |
| 3 | TSL0+VOL21 | high >28 | increase | 33 | 1094 | 0.00 | -1.67 |
| 3 | TSL0+VOL21 | high >28 | reduce | 32 | 1352 | -2.60 | 1.50 |

### Passive fills changed by VOL21 versus TSL0

For each bin/class, `Δ lots` is VOL21 minus TSL0. `removed TSL0` contains unmatched exact fill events; its 1 s/5 s markout is computed from the TSL0 book. Added and removed event volumes can exceed the net volume change.

| fold | vol_bin | action_class | tsl0_lots | vol21_lots | delta_lots | removed_fills | removed_lots | removed_mo_1s | removed_mo_5s |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | low ≤13 | flip | 18690 | 18266 | -424 | 1.00 | 118.00 | 1.50 | -1.00 |
| 2 | low ≤13 | increase | 5633 | 5348 | -285 | 2.00 | 82.00 | 1.50 | -1.50 |
| 2 | low ≤13 | reduce | 4580 | 4474 | -106 | 0.00 | 0.00 | — | — |
| 2 | mid (13,28] | flip | 14103 | 11476 | -2627 | 38.00 | 4259.00 | 0.26 | 0.33 |
| 2 | mid (13,28] | increase | 2886 | 2081 | -805 | 36.00 | 1246.00 | -0.66 | -0.12 |
| 2 | mid (13,28] | reduce | 3492 | 2719 | -773 | 34.00 | 1223.00 | 0.73 | 0.94 |
| 2 | high >28 | flip | 32984 | 10726 | -22258 | 238.00 | 32842.00 | -1.38 | -1.60 |
| 2 | high >28 | increase | 7723 | 1511 | -6212 | 251.00 | 7723.00 | -1.66 | -1.27 |
| 2 | high >28 | reduce | 8177 | 1596 | -6581 | 250.00 | 8134.00 | 0.24 | -0.88 |
| 3 | low ≤13 | flip | 20975 | 21767 | 792 | 1.00 | 187.00 | -0.50 | 1.50 |
| 3 | low ≤13 | increase | 5761 | 5834 | 73 | 1.00 | 39.00 | -0.50 | -2.00 |
| 3 | low ≤13 | reduce | 5407 | 5357 | -50 | 0.00 | 0.00 | — | — |
| 3 | mid (13,28] | flip | 18381 | 15070 | -3311 | 22.00 | 2654.00 | -0.32 | 1.42 |
| 3 | mid (13,28] | increase | 4776 | 4475 | -301 | 13.00 | 352.00 | -0.32 | -2.16 |
| 3 | mid (13,28] | reduce | 5856 | 5350 | -506 | 23.00 | 707.00 | -0.93 | 1.26 |
| 3 | high >28 | flip | 17931 | 7044 | -10887 | 130.00 | 17417.00 | -0.55 | -0.43 |
| 3 | high >28 | increase | 4698 | 1094 | -3604 | 155.00 | 4611.00 | -0.94 | -0.68 |
| 3 | high >28 | reduce | 4848 | 1352 | -3496 | 141.00 | 4656.00 | -0.82 | -0.08 |

### Share of time VOL21 widening condition is active

Duration-weighted across consecutive `book.csv` callbacks; each callback's condition is held until the next callback, with the last interval ending at `engine_final_us`.

| fold | active_seconds | observed_seconds | time_share |
| --- | --- | --- | --- |
| 2 | 177.33 | 450.00 | 0.39 |
| 3 | 98.92 | 449.99 | 0.22 |


## Machine-readable outputs

- [Input manifest and SHA-256 hashes](input_manifest.json)
- [Take markouts](takes.csv)
- [Passive markouts by volatility bin and class](passive_by_volatility.csv)
- [Transition totals](transition_totals.csv), [grouped added/removed rows](transition_detail.csv), [unmatched fill records](unmatched_fills.csv), [matched class changes](matched_reclassifications.csv)
- [Exact passive fills removed by VOL21, marked using TSL0](vol21_removed_passive.csv), [net passive lot deltas by bin/class](vol21_passive_bin_delta.csv)
- [VOL21 widening time share](vol21_time_share.csv)

No complete `*-refit-f*` logs were present when this report was generated. Rerun `analyze.py` after they are supplied; the script will detect and analyze them as a separate R2-refit cohort.
