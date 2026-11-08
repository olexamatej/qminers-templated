# Literature features vs C003 (Padias / claude-opus-5-5 / effort unconfirmed, 2026-11-08)

Data: R3 train rows `t < 3600 s` only (scratch prefix via `awk`), native engine. Validation/test not read.
`scripts/record.py` is an instrumented C003 replay (reproduces 330 084.76 exactly). It records C003's `pred`, `fv_signal`, `regime`
and `inv` with candidate features every ≥20 ms. `scripts/resid.py` measures the residual correlation of each candidate:
label = mid move from t+5 ms to t+5 ms+h, minus an OLS fit on (`pred`, `fv_signal`) fitted on H1. Kill rule (R3 lessons):
|corr| < 0.05 in either half. Raw output: `resid_screen.txt`.

## Sources and candidates

| Idea | Source | Feature | Residual corr (h 250 ms, H1 / H2) | Verdict |
| --- | --- | --- | --- | --- |
| Book filtration: drop short-lived orders before computing imbalance | [Order Book Filtration…, arXiv 2507.22712](https://arxiv.org/html/2507.22712v1) | touch imbalance of orders aged ≥100 ms / ≥1 s / <100 ms, levels 1–3 aged | ≤ 0.034 | dead |
| Queue-reactive next-move probability (depletion race) | [Fill probabilities…, arXiv 2403.02572](https://arxiv.org/pdf/2403.02572); Huang–Lehalle–Rosenbaum | log time-to-depletion asymmetry, outflow EWMA 200 ms / 1 s | 0.042 / 0.031 (0.05 only at 100 ms) | dead at the 0.5–1 s horizon |
| Cont OFI with exponential decay | Cont–Kukanov–Stoikov | touch OFI 50 / 300 ms per depth | ≤ 0.047 | dead |
| Hawkes-kernel market-order flow | [Hawkes OFI forecasting, Comp. Econ. 2026](https://ideas.repec.org/a/kap/compec/v67y2026i1d10.1007_s10614-025-11039-3.html); [multivariate Hawkes on BTC LOB, 2026](https://link.springer.com/article/10.1007/s10203-026-00570-z) | signed count of distinct market takers, exp kernel 20–200 ms | **0.054 / 0.083, volatile 0.16 / 0.17** (plateau 20–100 ms, counts ≈ volume) | passes the screen |
| Burst onset (fast/slow intensity ratio) | same | unsigned 50 ms / 500 ms ratio | ≈ 0 | dead |

The Hawkes term, fitted on H1, raises H2 out-of-sample R² in the volatile regime from 0.204 to 0.218 (250 ms) and from 0.186 to 0.198 (500 ms).

## Trading test: lane K (`sprint/laneK`, `summary.txt`)

`k.py` = C003 + `HK_*` flags. All off reproduces 330 084.76. Weights come from the H1 fit (volatile ≈ 1.2 in pred units, calm ≈ 0.25)
and were fixed before the runs; continuous train replay, halves vs C003.

| Variant | Δ PnL | H1 | H2 |
| --- | ---: | ---: | ---: |
| add to forecast, volatile 0.6 / 1.2 / 1.8 | −2.6k / −37k / −93k | | |
| 1.2 with 100 ms kernel | −32k | | |
| 1.2 volatile + 0.25 calm / calm 0.25 only | −52k / −16k | | |
| fair (passive quotes) only, 0.6 / 1.2 / 1.2 + calm 0.25 | +285 / −2.5k / −11k | +179 / −2.9k | +106 / +426 |
| veto takes against kernel flow > 0.5 / 1 / 2 | +240 / −23 / 0 | +166 | +74 |

**Why it does not pay.** With |flow| > 1 in the volatile regime, C003 already holds the flow side in 61 % of samples.
There the taker edge after the spread is +1.7 ticks/lot at 1 s, but C003 has no room left to add. Where C003 is opposed (29 %),
it is the only place a take changes anything, and the taker edge there is **−0.27 ticks/lot**. Adding the term adds ~620 fills
of flips in that losing state. Bid and ask move the same way, so this is not a refill artefact. Lane X found the same for
following IOCs on C006.

Verdict: **no — lane K closed.** The new information is real, but it is redundant with C003's position, not with its forecast.
Lesson for R4: screen a candidate on the residual *in the states where the strategy can still act* (not aligned at ±100),
not on the unconditional residual.
