# R3 explore — descriptive pass for lane X (Padias / claude-opus-5-5 / high, 2026-11-08)

Data: R3 `1021586b…`, train rows `t < 3600 s` only (scratch prefix via `awk`). Validation/test not read.
Residual = mid move from t+5 ms to t+1.005 s minus a least-squares fit on C006's own signal (`pred`, `fv_signal`), recorded by
`scripts/c006_preds.py` (instrumented C006 reproduces 341 238.56 exactly). Scripts: `c006_preds.py`, `c006_feats.py`, `depth.py`.

## Findings (all train-only diagnostics)

| question | result | verdict |
| --- | --- | --- |
| IOC limit price through the touch | 1 s move +0.48 (1 tick through) … +2.8 (≥4) vs −0.05 at the touch, also for IOCs that do not empty the level (residual +0.9/+1.9) | real but **invisible**: independent of size, timing, id gap; only fills are public |
| Follow market IOCs in volatile state | residual +0.85 per IOC, but only where C006 already holds that side; with room to trade the take loses −0.8 tick/lot | no (same as closed lane 1) |
| Calm one-level exhaustion | forecast overshoots by 0.6 tick (H1 −0.58, H2 −0.70), decays within ~300 ms | tested as `X_EXH_FADE`: noise-level |
| Cancel→re-insert requote delta | residual ≤0.1 after C006 | no |
| G-insert envelope (max bid / min ask insert) | |corr| with residual ≤0.02 | no |
| Deep book imbalance (levels 2–20) | |corr| ≤0.03 | no |
| GBM on C006's 46 features (fit <1350 s) | residual corr 0.13 / 0.01 in the two test halves; combined corr 0.247 < 0.295 base | no |
| Timing cadences | only the 2 ms ladder bot (other agent's topic) | — |
| Volatile take fill rate | 81 % (calm 88 %); slip 1/2 loses −16k/−20k | no |
| Quick take flip-backs | volatile flips 100–1000 ms apart still earn +1.2…+1.7 tick/lot at 1 s | no whipsaw to fix |
| **Calm passive fills vs market queue at our level** | market touch ≤30 lots before the fill: mk5 −1.84, mk30 −4.2 (7.9k lots); 30–100: mk5 −0.60, mk30 −3.8 (14.4k); >300: ≈0 | candidate `X_THIN` |

C006 PnL split (train): holding 379k (calm 58k, volatile 321k); execution: calm passive +115k, calm takes −68k, volatile takes −84k (half-spread).
