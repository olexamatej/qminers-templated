# Track AC synthetic generalisation evidence

HB6 survives the tested changes in rates, sizes, lifetimes and IOC share, but loses when the price process changes. With R1 order-flow parameters and an independent latent price, HB6 loses to queue_mm in all seven seeds. It also loses to HB2 in all four fresh confirmation seeds. Fresh means per 40 minutes are HB6 147774, HB2 150126 and queue_mm 151778.

The synthetic base is stable across fresh seeds. HB6 beats both comparators in all seven base seeds. The four fresh seeds give HB6 136743, HB2 129299 and queue_mm 110288. Every primary seed of the core scale and combined liquidity changes also favors HB6.

Two primary losses do not confirm on fresh seeds. The fixed signed IOC jump loses 3692 to HB2 in the primary mean but gains 327 in fresh confirmation, with two wins out of four. The fast upward trend loses 376 initially but gains 2701 in fresh confirmation, with four wins out of four. Treat these as observed sensitivities, not established mean failures.

The independent-price loss is mainly a volume-selection problem. On seed6101, HB6 trades 303746 lots at .4930 PnL per lot, versus queue_mm's 355664 lots at .4359. Better value per lot does not offset 14.6% lower volume. Removing the passive forecast or ENTRY makes HB6 worse. The global skill gate remains inactive, while the take calibrator already suppresses almost all takes. Damping the forecast retains HB6's quote edges and does not restore queue_mm. Changing those edges alone also hurts. The full queue-policy control reproduces queue_mm's accounting exactly.

The fixed-jump seed6101 explains one take-policy failure. Approximate 1s mid markouts from 100ms samples are +.066 tick per taken lot, versus +.337 in the synthetic base and +.409 to +.574 on real R1. Removing takes adds 2203 PnL, although the take calibrator's median ratio is .95. The calibrator measures forecast-tail slopes rather than the value of filled takes after spread, latency, capacity and passive queue opportunities. This mechanism is conditional on that seed. The mean deficit does not persist in fresh confirmation.

OPPQ_LO=30 is mostly neutral or protective. Removing take calibration or the 100ms post-change gate often hurts. The results do not support a universal parameter change or a replacement candidate.

Calibration limits remain material. Synthetic base HB6 PnL is within 2% of the real R1 window mean. Passive HB1 and HB2 PnL are about 16% too high, and queue_mm is about 26% too high. Synthetic spread=1 frequency is 92.34% versus 93.09% in real R1. Mid changes are 2.284 per second versus 2.572, and median touch quantity is 918 versus about 897. These are conditional model stress tests, not an independent market holdout.

The generator is in [generator.py](generator.py) and [market.py](market.py). [calibration_final.json](calibration_final.json) contains its fitted inputs. [ledger.md](ledger.md) records rejected models and every experiment stage. [MECHANISMS.md](MECHANISMS.md) contains the component table and native observation diagnostics. [results/audit.json](results/audit.json) records the completed verification.

Scratch-only research; no repository changes, commits or submissions. All scores use the frozen campaign harness and native engine. R1 source access is restricted to the physical train prefix; all new generator fits use a=[0,2400s) only. Windows b and c are comparisons, not fitting inputs. Old fits use its first 2400s. Synthetic results are model stress evidence, not an independent market holdout.

## Generator and fitted inputs

Default: Poisson G/F arrivals, fair signs, rounded-lognormal volumes, a sum of two independent exponential waits, and FIFO matching. Limits are priced from a latent center minus a signed shifted-lognormal width and clipped to avoid crossing the market-only opposite touch. IOC prices use a narrow signed normal width. R1 latent innovations include a fitted signed square-root IOC-size jump; the old profile has independent Brownian innovations. These are inferred model choices, not organiser specifications.

| Input fitted on first 2400s | R1 | Old |
|---|---:|---:|
|G rate /s|179.933|179.687|
|F rate /s|7.970|5.978|
|G log-volume μ / σ|2.6600 / 1.7975|3.3803 / 0.2077|
|F log-volume μ / σ|4.1085 / 1.4060|3.7200 / 1.3912|
|Lifetime exponential means (s)|0.0392 / 0.4285|0.0354 / 0.7569|
| Cancel consumed G orders | yes | no |
| Latent IOC coupling | .03010 × sign × √min(q,1000) | zero |

The old lifetime fit treats full fills as right-censored lifetimes; fitting only observed cancels was biased downward. R1 primary residual Brownian σ=.1 tick/√s is a floor because fitted jump variance slightly exceeds the coarse total-variance estimate. Drift is exogenous ticks/s. Diffusion-scale rows change the residual Brownian component; the impact-scale rows change the main R1 price innovation. Size scaling changes both G and IOC sizes and their coupled price innovations. Rate scaling changes both insert rates, with lifetime unchanged. IOC scaling changes only F rate.

## Calibration history

| Generator | spread=1 | mid changes/s | touch q50 | HB1 | HB2 | HB6 | queue_mm |
|---|---:|---:|---:|---:|---:|---:|---:|
|Real R1 a|93.02%|2.577|904|106,106|109,900|139,169|85,406|
|Marginal spread-only|97.89%|0.832|1045|183,152|172,518|196,208|195,497|
|Spread + ni|94.85%|1.791|1040|166,637|163,510|171,002|180,863|
|Independent latent|95.81%|2.522|847|141,169|144,812|139,932|148,755|
|Fixed-coupling pilot|93.68%|2.337|899|141,087|145,169|144,585|142,417|

Native real R1 reproduction (PnL / penalty):

| Window | HB1 | HB2 | HB6 | queue_mm |
|---|---:|---:|---:|---:|
|a|106,106 / 50|109,900 / 0|139,169 / 217|85,406 / 50|
|b|113,042 / 0|115,809 / 0|137,594 / 150|91,657 / 0|
|c|117,003 / 0|122,593 / 0|141,712 / 168|97,453 / 0|

Primary generator vs real R1 mean per 40 minutes (real a, b, and c, synthetic three seeds):

| Policy | Real R1 mean | Synthetic mean | Gap |
|---|---:|---:|---:|
|hb1|112,050|129,596|+15.7%|
|hb2|116,101|134,544|+15.9%|
|hb6|139,492|142,059|+1.8%|
|queue_mm|91,505|114,853|+25.5%|

Passive-policy PnL and the size of HB6's incremental advantage remain materially wrong despite a similar HB6 PnL level. Use the grid for conditional model sensitivity, with every structural failure retained.

## Robustness grid

Each row reports mean PnL per 2400-second tape across available seeds. Wins count strictly positive HB6 deltas; paired seeds share separate random-number streams. Penalty is the maximum HB6 penalty among those seeds. Results are not significance tests.

| Scenario | seeds | HB1 | HB2 | HB6 | queue_mm | Δ6−2 | Δ6−Q | 6>2 / 6>Q | max pen6 |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
|base|3|129,596|134,544|142,059|114,853|+7,516|+27,207|3/3 · 3/3|250|
|rate_half|3|83,292|89,824|93,978|77,718|+4,154|+16,260|3/3 · 3/3|65|
|rate_double|3|163,030|167,018|182,213|131,874|+15,195|+50,339|3/3 · 3/3|780|
|size_half|3|119,010|123,772|129,988|110,012|+6,216|+19,977|3/3 · 3/3|0|
|size_double|3|125,456|129,343|145,306|100,286|+15,963|+45,020|3/3 · 3/3|252|
|life_half|3|161,098|172,933|186,545|152,630|+13,612|+33,915|3/3 · 3/3|200|
|life_double|3|82,360|80,292|91,213|70,376|+10,922|+20,837|3/3 · 3/3|100|
|ioc_half|3|76,234|80,194|87,978|66,891|+7,784|+21,087|3/3 · 3/3|0|
|ioc_double|3|195,088|206,902|220,332|172,360|+13,430|+47,972|3/3 · 3/3|500|
|diffusion_half|3|128,620|133,926|140,775|109,750|+6,849|+31,025|3/3 · 3/3|200|
|diffusion_double|3|126,597|129,764|138,094|107,010|+8,330|+31,083|3/3 · 3/3|300|
|trend_up|3|130,396|133,503|138,856|114,258|+5,353|+24,598|3/3 · 3/3|275|
|trend_down|3|128,419|132,416|140,570|112,783|+8,154|+27,787|3/3 · 3/3|324|
|trend_fast_up|3|110,882|110,849|110,473|101,580|-376|+8,893|1/3 · 3/3|254|
|trend_fast_down|3|109,821|113,975|115,946|101,263|+1,971|+14,683|2/3 · 3/3|278|
|impact_half|3|182,030|188,688|190,847|187,142|+2,159|+3,705|3/3 · 3/3|113|
|impact_double|3|-6,056|-823|40,631|-31,431|+41,454|+72,062|3/3 · 3/3|350|
|impact_fixed|3|141,709|147,862|144,170|141,164|-3,692|+3,006|0/3 · 3/3|100|
|impact_independent|3|144,238|148,500|147,778|151,030|-722|-3,253|1/3 · 0/3|50|
|old_profile|3|104,370|108,265|109,035|106,877|+770|+2,158|3/3 · 3/3|0|
|thin_fast|3|99,625|104,919|107,579|97,748|+2,660|+9,831|3/3 · 3/3|0|
|deep_slow|3|61,614|62,337|110,593|19,840|+48,256|+90,753|3/3 · 3/3|200|

## Book statistics for primary generator

| Scenario | spread=1 | mid changes/s | touch q50 | touch n50 | traded lots/s |
|---|---:|---:|---:|---:|---:|
|base|92.34%|2.284|918|16|1197|
|rate_half|81.86%|2.009|457|9|536|
|rate_double|97.25%|2.512|1774|28|2386|
|size_half|88.99%|2.095|498|18|606|
|size_double|94.42%|2.531|1666|14|2332|
|life_half|81.17%|4.087|460|9|1078|
|life_double|97.28%|1.246|1783|28|1200|
|ioc_half|93.21%|1.317|1053|19|620|
|ioc_double|87.27%|4.923|722|12|2279|
|diffusion_half|92.25%|2.291|916|16|1197|
|diffusion_double|92.21%|2.337|908|16|1194|
|trend_up|92.19%|2.320|911|16|1196|
|trend_down|92.33%|2.312|912|16|1196|
|trend_fast_up|93.14%|2.450|870|15|1176|
|trend_fast_down|93.16%|2.474|866|15|1176|
|impact_half|83.55%|1.939|1097|20|1214|
|impact_double|95.78%|2.840|743|13|1135|
|impact_fixed|93.50%|2.408|885|16|1128|
|impact_independent|94.12%|2.565|864|16|1009|
|old_profile|46.53%|1.331|807|27|552|
|thin_fast|64.12%|3.382|117|6|215|
|deep_slow|99.17%|1.626|5880|43|4140|

## Interpretation and limitations

The first two memoryless placement kernels failed calibration and remain preserved. Insertion residual persistence and the a-only IOC/center event study motivated the latent model. R1 has positive sign/size-linked price innovations; the old tape does not. This association does not establish causal direction or the organiser implementation. The old lifetime fit accounts for full-fill censoring and its generator omits dead cancellation rows.

All strategy sources are frozen under `strategies/`. Primary generator: `generator.py`, configuration: `calibration_final.json`; exact planned cases: `grid_manifest.json`; original score receipts: `results/grid.jsonl`; detailed attempt history: `ledger.md`. `results/verification.json` records deterministic CSV, FIFO, replay, and native snapshot checks. Further mechanism ablations will be reported separately.

## Fresh-seed confirmation

Four fresh seeds per scenario (7101–7104), selected after the primary grid; generator and strategies frozen. Figures are per 40 minutes.

| Scenario | HB6 | HB2 | queue_mm | Δ6−2 | Δ6−Q | wins vs 2 / Q |
|---|---:|---:|---:|---:|---:|---|
|base|136,743|129,299|110,288|+7,444|+26,454|4/4 · 4/4|
|impact_fixed|145,014|144,686|133,482|+327|+11,532|2/4 · 4/4|
|impact_independent|147,774|150,126|151,778|-2,352|-4,005|0/4 · 0/4|
|trend_fast_up|112,648|109,946|97,305|+2,701|+15,343|4/4 · 4/4|

## Edge and exact-policy controls

Mean PnL delta versus HB6 across primary seeds6101–6103. `edge_red_qmm` changes only EDGE_RED .1→.2. `edges_qmm` also uses EDGE=.2, EDGE_INC=.2 and EDGE2=.6. `hb2_policy` disables takes, ENTRY and the skill gate. `exact_queue_policy` removes all forecast decisions and uses queue_mm edges. Exact accounting parity for the last two controls is audited independently.

| Scenario | HB2 control | EDGE_RED=.2 | queue edges | queue policy control |
|---|---:|---:|---:|---:|
|impact_independent|+722|-3,649|-4,414|+3,253|
|impact_fixed|+3,692|-1,284|-662|-3,006|
|trend_fast_up|+376|-1,956|-4,039|-8,893|

## Source-law validation without refitting

The quote-center smoother is an offline diagnostic using future observations. It is not a trading feature. Measurements on b and c did not change the generator.

| R1 window | signed center response around IOC (±1s) | observed sqrt-size slope | a-fitted slope |
|---|---:|---:|---:|
|a|0.290|0.03010|.03010|
|b|0.269|0.02746|.03010|
|c|0.254|0.02668|.03010|

## Verification and replay

Native engine source was rebuilt inside AC because the source checkout selected the Python fallback. Frozen real a, b, and c baselines reproduced exactly. Deterministic seed, strict CSV chronology/IDs/cancel semantics, FIFO examples and round-trip replay checks passed. Native replay matches generated touch prices, touch quantities and touch order counts at 93134 sampled states across full base, old, thin and deep tapes. Observation instrumentation and the HB2/queue policy controls have exact accounting parity. Original receipts and hashes are in `results/audit.json`.

Completed: 264 primary runs, 64 fresh-seed runs, 130 component/diagnostic runs, with 0 errors.

Reproduce a tape: `/home/dev/projects/personal/qm-mmpush/.venv/bin/python /tmp/push1m/AC/generator.py --profile r1 --seed 6101 --duration 2400 --out /tmp/push1m/AC/tapes/replay.csv`. Set `PUSH1M_DATA` to that tape, use the frozen campaign harness with window `all`, and select a strategy under `strategies/`. The native runtime is under `runtime/`; `run_jobs.py` configures it and enforces at most two workers.
