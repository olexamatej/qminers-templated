# Track Z: HB5 forecast integration

`best_strategy.py` blends U's robust-flow and EMA ridge forecast with its 25-feature ridge forecast, weighted equally. Both models fit labels ending before 2,340 s. R's online loss test admits an expert fitted on the old tape's first half when that expert predicts better. HB5's tail calibration, ENTRY rule, sizing, and risk logic remain unchanged.

The defaults are `USE_R=True`, `USE_U=True`, `U_PREFIX_BASE=True`, `R_SKILL=False`, and `U_MIX=0.5`. The effective policy settings are `Z_TAKE_TH=0.9` and `Z_FAIR_K=0.75`. Turning both module flags off restores HB5's original threshold and fair-value weight of 0.85 and 0.75.

The admission test uses a 120 s EWMA of realized prediction loss. It waits 60 s, requires 5% less loss, and reaches full alternative weight at 7%. The old expert's coefficients depend on the visible spread. The strategy does not identify tapes.

|Window|HB5|Selected|Change|Selected penalty|
|---|---:|---:|---:|---:|
|a, tuning and fit overlap|139,169|**153,425**|14,256 (+10.24%)|50.00|
|b, earlier-fit evaluation|137,594|**145,979**|8,385 (+6.09%)|100.00|
|c, earlier-fit evaluation|141,712|**143,855**|2,143 (+1.51%)|360.84|
|Old all, includes prior-fit overlap|272,607|**295,882**|23,275 (+8.54%)|0.00|
|Old second, from 2,875 s|137,691|**148,580**|10,889 (+7.91%)|0.00|

The sum of R1 windows a, b, and c is **443,259 versus 418,475, up 5.92%**. Every window improves. These are separate cold starts.

The model fitted before 4,740 s earns **144,279** on c, with a 200.00 penalty. The model fitted before 7,140 s earns **296,108** on the old tape, with no penalty. Neither later-fit file has a validation claim on earlier R1 windows.

## Ablations and failed attempts

|Forecast in HB5|a|b|c|Old all|Old second|
|---|---:|---:|---:|---:|---:|
|HB5|139,169|137,594|141,712|272,607|137,691|
|R original scalar calibration|137,783|135,251|137,700|295,222|147,984|
|R admission without scalar shrinkage|139,169|137,594|141,712|296,054|148,396|
|U earlier frozen-HB1 blend|154,547|147,592|143,420|271,830|137,997|
|Rcal + earlier U|154,532|146,404|143,689|295,500|148,633|
|Rraw + earlier U|154,547|147,592|143,420|296,022|148,580|
|Latest same-prefix U alone|153,425|145,979|143,855|272,440|138,127|
|Latest same-prefix U + Rraw|153,425|145,979|143,855|295,882|148,580|
|Latest same-prefix U + Rcal|153,659|144,504|143,754|295,635|148,632|

R's original scalar calibration lowers HB5's R1 profit even when the old expert is inactive. Disabling scalar shrinkage preserves HB5 exactly on all three R1 windows. Both U versions alone lose on the full old tape.

A local challenger with threshold 0.875 and fair-value weight 0.7 gained 434.80 on a but lost 587.96 on b plus c. It failed the recorded promotion rule. The final U update required no further policy tuning. It retained 99.6% of the previous blend's b-plus-c profit while removing the frozen HB1 component's historical b exposure. The rule required at least 99%. `selection.json` and `ledger.md` record the decision.

## Six cold 20-minute blocks

|Block|HB5|Selected|Change|Penalty|
|---|---:|---:|---:|---:|
|t1|66,281|75,211|8,930|0.00|
|t2|72,559|78,413|5,854|50.00|
|t3|66,582|71,333|4,751|50.00|
|t4|71,151|74,361|3,210|50.00|
|t5|72,083|73,107|1,024|200.44|
|t6|69,582|70,549|967|160.40|

The selected strategy improves all six blocks. Each block starts flat with a book reconstructed from the prefix.

## Take calibration and correctness

The diagnostic replay reproduces old-all PnL of 295,882 with no penalty. It sends **6 IOC takes totaling 209 lots**. The final `cal_r` is 1.0, and the mean old-expert weight is 0.9896. The selected forecast feeds quotes, ENTRY, takes, and HB5's tail calibrator. `diagnostic_old.json` records samples every 10 s and the time spent below calibration thresholds.

On c, the minimum calibration ratio is 0.976, and the old expert remains inactive. On old-second, its mean weight is 0.9791, with two IOC takes totaling 38 lots. No new take-overtrading failure appears in these replays.

With both module flags off, native window a reproduces every HB5 result field and order counter exactly. The execution, private-fill, and inventory methods have identical syntax trees.

Each U version matches its upstream forecast across 18,000 synthetic feature steps and 13,074 sampled native snapshots. R's selector matches 10,000 steps. Tests cover strict label endpoints, duplicate timestamps, warm-up, and expert admission. A premature-endpoint mutation fails the intended assertion. Wrong-sign tail forecasts block takes, and calibration recovers after accuracy improves.

Native and Python engines return identical results and strategy counters in three probes. They cover the first 120 s of R1, 120 s of old-second with active expert admission, and 220 s around the one-sided-book gap. These probes do not establish full-tape reference parity.

A designed example reverses expert accuracy twice. Tail calibration blocks takes after 14 s, before the selector changes experts at 80 to 88 s. Calibration then recovers. `regime_switch_verification.json` records the actual method calls and transition times. This example does not predict private-data adaptation speed.

## Doubled latency and continuous training data

|10 ms window|HB5|Selected|Change|HB5 penalty|Selected penalty|
|---|---:|---:|---:|---:|---:|
|b|131,469|139,201|+5.88%|400.00|400.00|
|c|136,996|140,462|+2.53%|812.05|1012.05|
|Old second|136,534|148,158|+8.51%|0.00|0.00|

On continuous R1 training data from 0 to 7,200 s, PnL is **443,300 versus 418,576, up 5.91%**. Penalties are 460.84 versus 534.70. This run checks carried forecast, calibration, and order state. It includes fitting data. No parameters changed for stress or continuous runs.

At 10 ms, the selected strategy still wins all three comparisons. Its c penalty rises to 1,012.05 versus HB5's 812.05. The table reports net PnL after those penalties.

## Runtime and limits

Five single-worker repetitions of the 40-minute a window have a CPU median of **45.14 s**, ranging from 44.96 to 45.71 s. Wall time has a 45.2 s median and ranges from 45.0 to 45.7 s. Each repetition returns identical trading results. HB5 runs alternate with selected-strategy runs.

Timing includes native replay and result extraction. Separate profiling identifies Python feature extraction as the main added cost. This is a shared host, and no speedup is claimed. Recorded native batch replays peak below 66 MiB. Each strategy uses one CPU, with at most two research workers. The 12,000 s R1 tape was not run. The required 150 s limit for a 40-minute window is met.

The final audit passes 120 native batch replays plus diagnostic and parity probes. The selected file is 47,058 bytes with one `BaseStrategy` subclass. Imports are limited to `math` and the permitted simulator modules. Strategy hashes match before and after each batch run. R1 endpoints never exceed 7,200 s. Guard checks refuse R1 holdout windows without replaying them.

SHA-256: `e1cfb6f564f6d8abc7ae9e4710987ee817d3d8d418a66c27240940924250c257`.

## Evidence and delivery

- [best_strategy.py](/tmp/push1m/Z/best_strategy.py) contains the tested earlier-fit default and matches the frozen candidate byte for byte.
- [best_strategy_fit4740.py](/tmp/push1m/Z/best_strategy_fit4740.py) contains the separate model fitted on a plus b and evaluated on c.
- [best_strategy_refit7140.py](/tmp/push1m/Z/best_strategy_refit7140.py) contains the all-train refit checked on the old tape. Earlier R1 windows do not validate it.
- [ledger.md](/tmp/push1m/Z/ledger.md), `metrics.csv`, and the JSONL files retain every tested setting, penalty, volume, source identity, data path, and runtime. `build.py` and `build_prefix.py` reproduce the integrations from frozen upstream sources. `selection.json` identifies the selected file. `best_strategy_legacy_blend.py` retains the earlier blend.
- `final_audit.json`, `reference_parity.json`, the forecast-verification files, and the calibration diagnostics retain the temporary verification evidence. These checks are outside CI. `report.py` followed by `polish_report.py` regenerates this summary.

## Evidence limits

a includes fitting and tuning data. The new b and c forecast coefficients fit strictly earlier data, but the inherited HB5 policy and public windows have prior campaign exposure. The old priors fit first-half labels. Old-all includes that overlap. Old-second excludes those fitted labels but has been used for model selection.

Two public regimes do not prove private-data robustness or statistical superiority. Both experts can fail in a new regime. All new files remain under `/tmp/push1m/Z/`. No checkout edits, commits, submissions, or external publication occurred.
