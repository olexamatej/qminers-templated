# Full-tape confirmation of ga100 (preregistered before any replay)

Authorized by the user on 2026-11-08 ("feel free to validate on the full thing"). Written and committed before either replay was run. Who: LufyCZ / claude-opus-5-5 / high.

**Candidate (frozen):** [ga100_frozen.py](ga100_frozen.py), byte-identical to `../strategy.py` (SHA-256 `dbf92f16…`, the source of walk-forward run `20261108T042627926739Z-e18aa67384ce`) except the default `GA_WIN_US=100000`. **Baseline:** C003 as frozen at SHA-256 `f8857abc…` (ga100's parent), copied byte-identically to [c003_frozen.py](c003_frozen.py). `strategies/hybrid_mm_r3_regime_fv.py` has since been changed by another session (`aa634135`, trades ingested before book checks; now `8ae044a2…`), so it is not used here. Nothing is tuned after this point. No other variant (ga300, fast-onset, combinations) is replayed.

**Replay:** one continuous `exchange-simulator --public-depth 20 --no-logs` run per strategy on the verified Round 3 tape `data/snapshots/1021586b….csv` with competition settings (5 ms, ±100, 1000, 10 000/s), native backend. This follows the joint6 precedent (`../../r3-20261108-020000z-regime-ifj-joint6-transfer/README.md`).

**Exposure caveats:** validation and test were already explored once (joint6 full replay), and C003 has a historical validation number, so this is not an untouched holdout. ga100's 100 ms window was chosen from an offline table over all of train. The train segment of these replays is therefore in-sample and only reported.

**Primary criterion (unseen segment [3600 s, end)):** let Δ be the ga100 minus C003 PnL-curve increments from `pnl.csv`, summed in 30 s blocks (80 blocks). **Pass** if ΣΔ > 0 **and** the paired block t = mean/(sd/√n) is ≥ 2.
**Secondary, reported regardless:** Δ on validation [3600, 4800) and test [4800, end) separately; whole-tape Δ; penalty (budget: C003 + 500); fills and volume; the worst and best 30 s Δ blocks, and the share of ΣΔ in the top 3 blocks (concentration; under 50 % expected for a mechanism).
**Decision rule:** a pass makes ga100 the recommended successor candidate to C003, still subject to the team's Arena decision (no submission is authorized here). A failure archives it as a train-only effect.
