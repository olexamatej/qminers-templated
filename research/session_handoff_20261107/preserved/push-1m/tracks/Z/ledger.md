# Track Z — HB5 forecast integration

Started 2026-11-07 16:41 UTC. Research subtrack of the existing push-1m campaign. All writes restricted to `/tmp/push1m/Z/`; all checkouts and other tracks read-only. No commits or submissions, per explicit campaign instructions. Workspace hook reconciled root `/home/dev/.t3/worktrees/qminers-templated/t3-04062893`, branch `t3/04062893`, HEAD `4244321`, clean. Campaign Python explicitly selects `simulator._engine_native`; no build required.

Parent: frozen HB5, a 139169 / b 137594 / c 141712 / old all 272607. HB1 106106/113042/117003; HB2 109900/115809/122593. Baseline source and upstream R/U source hashes in `sources.json`; copied inputs are retained. Exact shared harness, 5ms latency, depth20, band100, hard limit1000, penalty10000/s; cold windows rebuild book from prefix.

## Plan and acceptance, before measurement

Hypothesis → R's causal selection between R1 and old-first experts transfers its old-regime gains into HB5, while U's richer forecast improves HB5's IOC information conversion. Mechanism → U 50/50 enriched forecast first, then R calibrated expert admission, one resulting forecast for quote/ENTRY/take/calibration. No execution/risk method changes. Both flags off must exactly reproduce HB5. Only TAKE_TH and FAIR_K are retuned on a; `Z_TAKE_TH` / `Z_FAIR_K` are overlay-only aliases so flags-off preserves HB5 defaults.

Verification rule/risk/method/result → exact flags-off parity (native a plus source/extracted-feature checks); causal gate labels (endpoint, duplicate timestamp, warmup synthetic histories); forecast port correspondence (generated histories and real native snapshots); execution risk and profitability (native a/b/c and old all/second, penalties and take/calibration diagnostics); final t1..t6 and native/reference spot replay; CPU runtime <150s/40min and source sandbox AST audit. Temporary scratch checks, outside CI. No retained model target.

New U fits end before2340/4740/7140s; only earlier-fit model b/c evaluations count as chronological. Fit2340 a is explicitly fit-overlap tuning/diagnostic, not OOS. Supplied HB1 prior already overlaps a/b through4740s. R old priors fit old-first<2875s; old-all overlaps that fit, old-second excludes new fit labels but is exposed development data. All R1 data <7200s; no private/untouched-holdout claims.

Success → final R1 a+b+c sum >=HB5 and old-all>=HB5; prefer all three windows. Evaluate R alone, U alone, combined before choosing. Record failures as well as successes. Keep two worker processes maximum across all batches.

## Z00 baseline/disabled parity and Z01/Z02/Z03 initial ablations

Hypothesis → composition is exact when disabled; each module can improve its intended regime without destabilizing HB5 calibration. Mechanism → unchanged HB5 controls; R only, U only, combined, default HB5 policy and U TAKE_TH0.9/FAIR_K0.6 or0.75. Results pending.

### Early integration checks, 16:47 UTC

Z00 → baseline a and flags-off integrated a exactly match PnL139169, penalty216.67, volume466692, fills4542, inventory−100, blocks66181/72988. Exact unrounded values are in initial.jsonl. Native engine active.

Z01 → R's original scalar-calibrated selector on HB5: a137783/b135251/c137700; fails HB5 on all3. The alternate remains unadmitted on R1, so base shrinkage/changed tail decisions are the leading explanation; test R_SKILL=False as a targeted ablation, preserving original expert admission parameters. No R gate parameters are retuned.

Port correspondence caught a source-placement issue before selecting U: the robust-flow update was inserted in `_extra`, rather than at public callback entry. Synthetic tests deliberately called both paths and detected duplicate event accumulation. Version2 moves the update to the exact upstream location, including empty-book behavior. Version1 native a results remain diagnostic and are preserved; final selection/replay uses version2. All3 U fits now match originalU exactly over6000 seeded feature steps apiece; disabled features exact, R transfer exact over10000 histories; strict5ms/1005ms endpoints, same-timestamp rows,60s warmup/admission, bounded pending queue, execution-method AST invariants and sandbox AST checks pass. Static check explicitly allows the permitted `super().__init__`.

### Z04 targeted R calibration ablation, pre-run

Hypothesis → HB5's preexisting tail calibrator already handles take overconfidence, so R's additional scalar shrinkage can unnecessarily drop profitable TAKE/ENTRY signals even while alternate weight stays0. Mechanism → `R_SKILL=False` leaves R's old expert, delayed scoring,60s warmup and5–7% admission unchanged, but passes the chosen R1/U expert without scalar shrinking. Test all3 R1 windows and old all/second; compare original calibrated R ablation. This is a mechanism ablation, not fitting a new model or changing HB5 risk/ENTRY/calibration parameters.


## Z05 local policy plateau, registered16:53 before b/c outcomes

Hypothesis → a small neighborhood around the initial a-only optimum TH.9/FK.75 can establish whether its gain is a broad plateau and improve the final policy using only the authorized two knobs. Mechanism →9 RrawU a runs, TH{.875,.9,.925} × FK{.65,.7,.8}, fixed U_MIX.5 and all HB5 execution/calibration parameters. Compare against initial.9/.75; choose a maximum, then test that frozen setting on b/c/old. This registration occurs before any new U b/c trading outcomes are available to Z. All a results are training/tuning diagnostics, not OOS. No other knob is searched.


### Early old-tape outcomes,16:55 UTC

OriginalR/HB5: oldall295222 / second147984, penalties0. Rraw/HB5:296054 /148396, penalties0, versus HB5272607 /137691. Mean alternate weight.9896 in old-all forRraw;9 takes,402 lots; ending cal_r1.0. U alone fit2340TH.9/FK.75:271830 /137997, penalties0; oldall−777 fails the final gate. Its oldsecond+306 is small and does not rescue the all-tape criterion. Combined runs pending. This shows why retaining the old-first causal expert module matters even when U is stronger on R1.


### R transfer diagnosis confirmed,16:59 UTC

Rraw a/b/c reproduce HB5 **exactly**, including full result economics, volume, takes and risk. OriginalR's scalar calibration was redundant/harmful for HB5 tails; the conservative alternate gate itself preserves all R1 baseline behavior. CombinedRrawU TH.9/FK.75 passes oldall296022 (+23415,+8.59%) and oldsecond148580 (+10889,+7.91%), all penalties0. New U b/c results are still pending at this checkpoint.


### Main all-window integration outcome,17:03 UTC

RrawU=.9/.75 a154547 / b147592 / c143419.60, sum445558.60 versusHB5418475.30,+27083.30(+6.47%), eachwindowhigher. Penalties0/100/360.40,total460.40 versusHB5534.70. RcalU154532/146404/143689.0 sacrifices R1sum933.60 relativeRrawU and oldall522, despiteoldsecond53higher; retainRraw mechanism. New alternate weight is0 throughout all3 R1windows; RrawU therefore exactlymatchesU there. Oldall296022/second148580, penalties0,meanoldweight.9895654,7takes312lots,cal_r1.0. All requested single/combined ablations now have R1abc and botholdwindows. Parameterplateau remains a-only and was registered before these b/c results; final snapshot replays/t1..t6 stillpending.


### Walk-forward refit check,17:05 UTC

Same RrawU policyTH.9/FK.75 with U coefficients fit before4740s yields c145979,penalty200,versus fit2340c143419.60 andHB5c141711.97. This is a separate fit-a+b→c corroboration, not an a/b evaluation of later-fit coefficients. Primary default remains the earlier-fit variant until final artifact selection, to keep all a/b/c receipt claims tied to one concrete source.


## Final policy promotion rule,registered17:07 before local challenger's b/c outcomes

Frozen candidate_000=.9/.75 is the already accepted integration. Candidate_001 will be selected solely by maxa among the registered local neighborhood plus candidate_000, then evaluated without further tuning. Promote challenger only if a,b,c each>=HB5,oldall/second>=HB5 and b+csum>=candidate_000's147592+143419.60=291011.60. This gate asks the a-selected small policy change to corroborate its gain chronologically; otherwise retain000. No b/c search over the other local-grid configurations. Final default is the fit2340 version so one delivered source has all a/b/c and both old receipts; later-fit4740/7140 variants are separate artifacts/checks only.


### Z05 challenger decision,17:09 UTC

Maxa local setting TH.875/FK.7: a154981.80,penalty65.20; b147146.63,penalty212.37; c143277.01,penalty406.99. b+csum290423.64 loses587.96 to original291011.60,so challenger fails the prewritten promotion rule despitea+434.80. Retain TH.9/FK.75; no further policy tuning. best_strategy.py is byte-identical to frozen candidate_000_fit2340.py; later-fit siblings are explicitly separate. All mechanism flags remain available. Final validation still running.


## 30-minute checkpoint / Z06 latestU finalization,17:11 UTC

All work remains inZ; explicit no-checkout/no-commit scope overrides routine research commit checkpoints. Completed ablations and failed local policy challenger are preserved in append-only receipts. Primary old-incumbent integration remains qualified, source frozen and flags-off nativea reproduced again exactly.

U finalized at17:07 with both components fitted on the same prefix. Compared with Z's captured earlier incumbent, only BASE_COEF and BASE_INTERCEPT changed; every method and all130 richer coefficients are identical. Snapshot latest files as upstream_u_final_*.py and their hashes in u_latest_sources.json. Port the new25-feature component behind U_PREFIX_BASE; flags off still exactHB5 and False preserves the earlier U mixture. FixedTH.9/FK.75; **no new policy tuning**. Candidate002 uses prefix2340/4740/7140 versions.

Pre-run selection rule → prefer this cleaner same-prefix forecast if a,b,c each>=HB5,oldall/second>=HB5,all runtime/sandbox checks pass,and b+csum>=99%×291011.60=288101.484. This bounds the cost of removing the frozen HB1 component's historical b exposure to1% of the prior accepted b/c sum. Otherwise retain000 and document why latestU was not promoted. Both remain discoverable. Coefficient-level chronology does not erase prior whole-campaign development exposure.


## Z07 same-prefix forecast × R scalar calibration,registered17:21

Hypothesis → the original R scalar calibration may interact differently with U's final same-prefix default than with the earlier frozen-HB1 blend. Mechanism → one flag R_SKILL=True in candidate002, otherwise fixed.9/.75, all3 R1 and botholdwindows. No parameter fitting or threshold tuning. RetainR_SKILL=False unless True is>=False in every R1window andoldall,with a strictly higher a+b+csum; otherwise report this as an ablation. This completes the originalR versus admission-only interaction check for the actual latest forecast.


### Same-prefix promotion,17:22 UTC

Latestabc=153425.00/145979.00/143855.16; b+c=289834.16,retaining99.595% ofprevious. All3 beatHB5. Oldall295882.00,oldsecond148580.00,zero penalties. All prespecified Z06 gates pass; promote002 provisionally for final validation. best_strategy.py exact bytes=candidate_002_fit2340.py; old000 remains asbest_strategy_legacy_blend.py. Both new components now fitstrictlybefore2340s for b/c. No newthreshold/FK search.


### Z07 result and final selection,17:29 UTC

LatestRcal a/b/c=153659.00/144504.00/143753.56; oldall295635.00. Fails both b/c dominance and old-all dominance; keep R_SKILL=False. No more fitting/tuning or model changes. The selected full-prefix002 is final pending verification. Runtime host14cores load5.21/6.56/7.93; separate120s cProfile replay precedes five single-worker40min a repetitions interleaved withHB5, plus selected finalc and flags-offa. This benchmark times full real native trading work; no speedup comparison is claimed.


## Final robustness verification plan,17:32

No more selection or tuning. Replay frozenbest versusHB5 at fixed10ms (2×competition latency) on b,c,oldsecond; settings matched,record any deterioration/penalty honestly. Replay both on allowed continuous R1train[0,7200) to validate carried forecast/calibration state, separate from cold-window sum. Run actual selected trading calibration diagnostics on oldall,oldsecond,c; native/reference spot parity on R1first120s and oldsecondfirst120s, requiring active old expert in the latter. Re-run frozen sandbox/source/result audits. None of these checks opensR1holdouts or fits newcoefficients.


### Additional boundary parity probe,17:43

The known one-sided ask-book gap around5543s is a consequential HB5 risk boundary. Add native/Python reference replays of selectedbest on train-only tuple[5400s,5620s),with a cold prefix-rebuilt book,so features/label/calibration state have143s warm-up before the gap. Require exact actual result and order/selector counters in both engines. This is validation only; no source/policy changes and no holdout access.


## Final verification and delivery,17:49 UTC

All120 native batch records complete without errors, plus actual native diagnostic and parity replays. Frozenbest is47,058bytes,SHA256e1cfb6f564f6d8abc7ae9e4710987ee817d3d8d418a66c27240940924250c257. Both modules off exactlymatch every baselinea result field and counter. Native/Python results andstrategycounters match exactly on R1first120s,oldsecondfirst120s withactiveexpert,and the220s[5400,5620)empty-book-gap probe.

Five single-worker40min a repeats are economically identical; CPUmedian45.144995842s,range44.960561407–45.705339465s,wallmedian45.2s. Finalc143855.16 reproduces. NativebatchpeakRSS65.11MiB; oneCPU/strategy,max2researchworkers. A separate profile identifies_extra/_features/_robust callbackwork as the dominant cost. No speedup claim.

Doubled10mslatency stillwins b139201vs131469,c140462vs136996,oldsecond148158vs136534. The selectedcpenalty1012.05 exceedsbaseline812.05,butnetPnLremainspositive. Continuous R1train443300vs418576,selectedpenalty460.84vs534.70,CPU136.17s; all6continuouscurvechunks improve. These checks do not tune or change the selected policy.

Actualgatedforecast/tailcalibration diagnostics reproducec143855.16,oldall295882,oldsecond148580. c'sminimumcalratio.9761,oldexpertweight0. Oldall6IOC209lots,oldsecond2IOC38lots,zero penalties. A final designedtwo-switch consumerexample uses the actual_transfer then_calib methods: calibration blocks wrongforecasttakes14s after eachswitch,whileexpertschange87.7sand79.8s afterswitches; calibrationrecovers157.1sand148.8s afterswitches. Hypothesis/mechanism were encoded incheck_regime_switch.py before execution. This is a designedexample,not a private-regime guarantee.

Finalaudit.jsonPASS andallstrategybefore/afterhashesmatch. runner_environment.json recordsPython3.13.15,nativebinary/sourcehashes,and exactcompetition settings. workspace_final.json records the same boundroot andHEAD with a cleanworktree. The finalbranchlabel is t3/integrate-forecast-modules,whereas the initialhook saidt3/04062893;ZissuednoGitmutation. AllwriteoutputremainsinZ. NoR1>=7200,commits,checkoutedits,submissions,externalpublication,or delegatedworkers. Bestdefaultusesthe2340prefix; laterfit4740/7140 filesremainseparatewiththeiractualc/old/post-fit evidence. Finalsummaryandledger are the handoff; no externallead message sent.

<!-- measured-results -->
## Actual replay receipts

|Receipt|Attempt|Source|Window|Params|PnL|Penalty|Volume|Takes|Cal ratio|Expert mean weight|CPU/wall s|
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
|benchmark.jsonl|best-disabled|best_strategy.py|a|{"USE_R": false, "USE_U": false}|139169.33|216.67|466692|486|1.0|0.0|11.7/11.7|
|benchmark.jsonl|hb5-rep0|hb5_baseline.py|a|{}|139169.33|216.67|466692|486|1.0|None|11.6/11.6|
|benchmark.jsonl|best-rep0|best_strategy.py|a|{}|153425.00|50.00|478070|455|1.0|0.0|45.0/45.0|
|benchmark.jsonl|hb5-rep1|hb5_baseline.py|a|{}|139169.33|216.67|466692|486|1.0|None|11.8/11.8|
|benchmark.jsonl|best-rep1|best_strategy.py|a|{}|153425.00|50.00|478070|455|1.0|0.0|45.1/45.2|
|benchmark.jsonl|hb5-rep2|hb5_baseline.py|a|{}|139169.33|216.67|466692|486|1.0|None|11.8/11.8|
|benchmark.jsonl|best-rep2|best_strategy.py|a|{}|153425.00|50.00|478070|455|1.0|0.0|45.7/45.7|
|benchmark.jsonl|hb5-rep3|hb5_baseline.py|a|{}|139169.33|216.67|466692|486|1.0|None|11.8/11.8|
|benchmark.jsonl|best-rep3|best_strategy.py|a|{}|153425.00|50.00|478070|455|1.0|0.0|45.2/45.2|
|benchmark.jsonl|hb5-rep4|hb5_baseline.py|a|{}|139169.33|216.67|466692|486|1.0|None|11.8/11.8|
|benchmark.jsonl|best-rep4|best_strategy.py|a|{}|153425.00|50.00|478070|455|1.0|0.0|45.0/45.1|
|benchmark.jsonl|best-final-c|best_strategy.py|c|{}|143855.16|360.84|479874|459|1.0|0.0|47.4/47.4|
|challenge.jsonl|challenger|candidate_001_fit2340.py|b|{}|147146.63|212.37|486126|519|1.0|0.0|45.8/45.8|
|challenge.jsonl|challenger|candidate_001_fit2340.py|c|{}|143277.01|406.99|488968|510|1.0|0.0|46.7/46.7|
|challenge.jsonl|challenger|candidate_001_fit2340.py|a|{}|154981.80|65.20|488172|504|1.0|0.0|44.6/44.6|
|challenge.jsonl|frozen000|candidate_000_fit2340.py|a|{}|154547.00|0.00|474418|438|1.0|0.0|44.6/44.6|
|challenge.jsonl|hb5|hb5_baseline.py|t1|{}|66281.33|166.67|222205|222|1.0|None|6.0/6.0|
|challenge.jsonl|frozen000-disabled|candidate_000_fit2340.py|a|{"USE_R": false, "USE_U": false}|139169.33|216.67|466692|486|1.0|0.0|12.0/12.0|
|challenge.jsonl|hb5|hb5_baseline.py|t2|{}|72559.00|50.00|243774|262|1.0|None|6.4/6.4|
|challenge.jsonl|frozen000|candidate_000_fit2340.py|t1|{}|75552.00|0.00|228145|203|1.0|0.0|22.2/22.2|
|challenge.jsonl|hb5|hb5_baseline.py|t3|{}|66582.00|100.00|226146|204|1.0|None|6.9/6.9|
|challenge.jsonl|frozen000|candidate_000_fit2340.py|t2|{}|79227.00|0.00|246122|234|1.0|0.0|22.7/22.7|
|challenge.jsonl|hb5|hb5_baseline.py|t4|{}|71151.00|50.00|231870|245|1.0|None|7.5/7.5|
|challenge.jsonl|frozen000|candidate_000_fit2340.py|t3|{}|71960.00|50.00|234302|215|1.0|0.0|23.4/23.4|
|challenge.jsonl|hb5|hb5_baseline.py|t5|{}|72083.00|0.00|240626|233|1.0|None|8.1/8.1|
|challenge.jsonl|frozen000|candidate_000_fit2340.py|t4|{}|75675.00|50.00|238654|234|1.0|0.0|24.7/24.7|
|challenge.jsonl|hb5|hb5_baseline.py|t6|{}|69581.97|168.03|238292|247|1.0|None|8.5/8.5|
|challenge.jsonl|frozen000|candidate_000_fit2340.py|t5|{}|72852.00|100.00|242702|214|1.0|0.0|25.2/25.2|
|challenge.jsonl|frozen000|candidate_000_fit2340.py|t6|{}|70489.60|210.40|233718|229|1.0|0.0|24.9/24.9|
|challenge.jsonl|challenger|candidate_001_fit2340.py|[2875000000, 100000000000000]|{}|148471.00|0.00|214577|3|1.0|0.9791303156690021|68.8/68.8|
|challenge.jsonl|challenger|candidate_001_fit2340.py|all|{}|294866.00|0.00|419533|7|1.0|0.9895654236693842|134.6/134.6|
|challenge.jsonl|refit4740|candidate_000_fit4740.py|c|{}|145979.00|200.00|475242|403|1.0|0.0|46.8/46.8|
|challenge.jsonl|refit7140-integration|candidate_000_fit7140.py|[7140000000, 7200000000]|{}|3510.00|50.00|13228|16|0.97|0.0|4.4/4.4|
|challenge.jsonl|refit7140|candidate_000_fit7140.py|all|{}|295908.00|0.00|417999|6|1.0|0.9895654236693842|133.4/133.4|
|continuous.jsonl|hb5-train|hb5_baseline.py|train|{}|418576.30|534.70|1403920|1418|1.0|None|35.0/35.0|
|continuous.jsonl|best-train|best_strategy.py|train|{}|443300.16|460.84|1433018|1385|1.0|0.0|136.2/136.2|
|initial.jsonl|hb5|hb5_baseline.py|a|{}|139169.33|216.67|466692|486|1.0|None|13.4/13.4|
|initial.jsonl|disabled|integrated_fit2340.py|a|{}|139169.33|216.67|466692|486|1.0|0.0|17.8/17.8|
|initial.jsonl|R|integrated_fit2340.py|a|{"USE_R": true}|137783.33|316.67|462160|446|1.0|0.0|27.1/27.3|
|initial.jsonl|R|integrated_fit2340.py|b|{"USE_R": true}|135251.00|50.00|451720|382|1.0|0.0|28.7/28.7|
|initial.jsonl|R|integrated_fit2340.py|c|{"USE_R": true}|137700.37|57.63|466044|347|1.0|0.0|26.8/26.8|
|initial.jsonl|U-tune|integrated_fit2340.py|a|{"USE_R": false, "USE_U": true, "Z_FAIR_K": 0.6, "Z_TAKE_TH": 0.85}|153048.63|212.37|508094|591|1.0|0.0|43.0/43.0|
|initial.jsonl|U-tune|integrated_fit2340.py|a|{"USE_R": false, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.85}|154136.63|262.37|490966|575|1.0|0.0|56.0/56.0|
|initial.jsonl|U-tune|integrated_fit2340.py|a|{"USE_R": false, "USE_U": true, "Z_FAIR_K": 0.6, "Z_TAKE_TH": 0.9}|153817.00|0.00|492062|449|1.0|0.0|49.7/49.7|
|initial.jsonl|U-tune|integrated_fit2340.py|a|{"USE_R": false, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|154935.00|0.00|475402|439|1.0|0.0|48.5/48.5|
|initial.jsonl|U-tune|integrated_fit2340.py|a|{"USE_R": false, "USE_U": true, "Z_FAIR_K": 0.6, "Z_TAKE_TH": 1.0}|142944.00|50.00|459058|255|1.0|0.0|49.6/49.7|
|initial.jsonl|U-tune|integrated_fit2340.py|a|{"USE_R": false, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 1.0}|144498.00|50.00|443678|254|1.0|0.0|44.4/44.4|
|initial.jsonl|RU-tune|integrated_fit2340.py|a|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.6, "Z_TAKE_TH": 0.85}|152723.63|312.37|507240|573|1.0|0.0|61.9/62.0|
|initial.jsonl|RU-tune|integrated_fit2340.py|a|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.85}|154438.63|262.37|490442|561|1.0|0.0|47.5/47.5|
|initial.jsonl|RU-tune|integrated_fit2340.py|a|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.6, "Z_TAKE_TH": 0.9}|152977.00|100.00|491766|438|1.0|0.0|57.7/57.8|
|initial.jsonl|RU-tune|integrated_fit2340.py|a|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|154618.00|50.00|474898|428|1.0|0.0|49.9/49.9|
|initial.jsonl|RU-tune|integrated_fit2340.py|a|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.6, "Z_TAKE_TH": 1.0}|142507.00|50.00|458438|251|1.0|0.0|45.8/45.8|
|initial.jsonl|RU-tune|integrated_fit2340.py|a|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 1.0}|144417.00|50.00|443230|249|1.0|0.0|52.9/52.9|
|latest.jsonl|latestRU|candidate_002_fit2340.py|a|{}|153425.00|50.00|478070|455|1.0|0.0|45.3/45.3|
|latest.jsonl|latestRU|candidate_002_fit2340.py|b|{}|145979.00|100.00|474784|471|1.0|0.0|46.6/46.6|
|latest.jsonl|latestU|candidate_002_fit2340.py|a|{"USE_R": false}|153425.00|50.00|478070|455|1.0|0.0|42.5/42.5|
|latest.jsonl|latestRU|candidate_002_fit2340.py|c|{}|143855.16|360.84|479874|459|1.0|0.0|47.9/47.9|
|latest.jsonl|latestU|candidate_002_fit2340.py|b|{"USE_R": false}|145979.00|100.00|474784|471|1.0|0.0|44.6/44.6|
|latest.jsonl|latestU|candidate_002_fit2340.py|c|{"USE_R": false}|143855.16|360.84|479874|459|1.0|0.0|45.8/45.8|
|latest.jsonl|latest-disabled|candidate_002_fit2340.py|a|{"USE_R": false, "USE_U": false}|139169.33|216.67|466692|486|1.0|0.0|12.0/12.0|
|latest.jsonl|latestU|candidate_002_fit2340.py|all|{"USE_R": false}|272440.00|0.00|391894|2|0.649|0.0|128.5/128.6|
|latest.jsonl|latestRU|candidate_002_fit2340.py|all|{}|295882.00|0.00|417947|6|1.0|0.9895654236693842|137.3/137.3|
|latest.jsonl|latestU|candidate_002_fit2340.py|[2875000000, 100000000000000]|{"USE_R": false}|138127.00|0.00|203014|3|0.617|0.0|65.8/65.9|
|latest.jsonl|latestRU|candidate_002_fit2340.py|[2875000000, 100000000000000]|{}|148580.00|0.00|212939|2|1.0|0.9791303156690021|68.8/68.9|
|latest.jsonl|latestRU|candidate_002_fit2340.py|t1|{}|75211.00|0.00|229421|212|1.0|0.0|23.4/23.4|
|latest.jsonl|latestRU|candidate_002_fit2340.py|t2|{}|78413.00|50.00|248696|243|1.0|0.0|23.5/23.5|
|latest.jsonl|latestRU|candidate_002_fit2340.py|t3|{}|71333.00|50.00|235734|228|1.0|0.0|24.5/24.5|
|latest.jsonl|latestRU|candidate_002_fit2340.py|t4|{}|74361.00|50.00|238446|243|1.0|0.0|25.2/25.2|
|latest.jsonl|latestRU|candidate_002_fit2340.py|t5|{}|73106.56|200.44|243684|220|1.0|0.0|25.3/25.3|
|latest.jsonl|latestRU|candidate_002_fit2340.py|t6|{}|70548.60|160.40|236360|238|1.0|0.0|25.6/25.6|
|latest.jsonl|latestRU-fit4740|candidate_002_fit4740.py|c|{}|144279.00|200.00|471438|383|1.0|0.0|49.4/49.4|
|latest.jsonl|latestRU-fit7140-integration|candidate_002_fit7140.py|[7140000000, 7200000000]|{}|3734.00|50.00|13100|11|0.962|0.0|4.5/4.5|
|latest.jsonl|latestRU-fit7140|candidate_002_fit7140.py|all|{}|296108.00|0.00|417999|6|1.0|0.9895654236693842|136.3/136.3|
|main.jsonl|hb5|hb5_baseline.py|[2875000000, 100000000000000]|{}|137691.00|0.00|197255|1|0.496|None|22.2/22.3|
|main.jsonl|hb5|hb5_baseline.py|all|{}|272607.00|0.00|382991|2|0.511|None|37.9/37.9|
|main.jsonl|R|integrated_v2_fit2340.py|[2875000000, 100000000000000]|{"USE_R": true}|147984.00|0.00|212913|4|1.0|0.9644440303867153|32.4/32.4|
|main.jsonl|R|integrated_v2_fit2340.py|all|{"USE_R": true}|295222.00|0.00|417859|8|1.0|0.9609636257893565|52.2/52.3|
|main.jsonl|Rraw|integrated_v2_fit2340.py|[2875000000, 100000000000000]|{"R_SKILL": false, "USE_R": true}|148396.00|0.00|212851|4|1.0|0.9791303156690021|35.7/35.7|
|main.jsonl|Rraw|integrated_v2_fit2340.py|all|{"R_SKILL": false, "USE_R": true}|296054.00|0.00|418137|9|1.0|0.9895654236693842|47.0/47.0|
|main.jsonl|U|integrated_v2_fit2340.py|[2875000000, 100000000000000]|{"USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|137997.00|0.00|203872|4|0.653|0.0|68.0/68.1|
|main.jsonl|U|integrated_v2_fit2340.py|all|{"USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|271830.00|0.00|391378|5|0.684|0.0|145.6/145.7|
|main.jsonl|RU|integrated_v2_fit2340.py|all|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|295500.00|0.00|419147|4|1.0|0.9621750618182775|147.9/147.9|
|main.jsonl|RU|integrated_v2_fit2340.py|[2875000000, 100000000000000]|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|148633.00|0.00|213221|2|1.0|0.9728096761938336|77.4/77.4|
|main.jsonl|RrawU|integrated_v2_fit2340.py|[2875000000, 100000000000000]|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|148580.00|0.00|212939|2|1.0|0.9791303156690021|70.6/70.6|
|main.jsonl|hb5|hb5_baseline.py|b|{}|137594.00|150.00|458094|450|1.0|None|16.2/16.2|
|main.jsonl|hb5|hb5_baseline.py|c|{}|141711.97|168.03|478628|479|1.0|None|15.5/15.5|
|main.jsonl|Rraw|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true}|139169.33|216.67|466692|486|1.0|0.0|16.0/16.0|
|main.jsonl|Rraw|integrated_v2_fit2340.py|b|{"R_SKILL": false, "USE_R": true}|137594.00|150.00|458094|450|1.0|0.0|15.8/15.8|
|main.jsonl|Rraw|integrated_v2_fit2340.py|c|{"R_SKILL": false, "USE_R": true}|141711.97|168.03|478628|479|1.0|0.0|17.1/17.1|
|main.jsonl|RrawU|integrated_v2_fit2340.py|all|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|296022.00|0.00|418149|7|1.0|0.9895654236693842|161.1/161.2|
|main.jsonl|U|integrated_v2_fit2340.py|a|{"USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|154547.00|0.00|474418|438|1.0|0.0|47.6/47.6|
|main.jsonl|U|integrated_v2_fit2340.py|b|{"USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|147592.00|100.00|473518|451|1.0|0.0|46.7/46.7|
|main.jsonl|U|integrated_v2_fit2340.py|c|{"USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|143419.60|360.40|476464|443|1.0|0.0|46.1/46.1|
|main.jsonl|RU|integrated_v2_fit2340.py|a|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|154532.00|50.00|474022|426|1.0|0.0|53.5/53.5|
|main.jsonl|RU|integrated_v2_fit2340.py|b|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|146404.00|50.00|468558|402|1.0|0.0|46.2/46.2|
|main.jsonl|RU|integrated_v2_fit2340.py|c|{"USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|143689.00|200.00|470068|343|1.0|0.0|47.3/47.3|
|main.jsonl|RrawU|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|154547.00|0.00|474418|438|1.0|0.0|47.3/47.3|
|main.jsonl|RrawU|integrated_v2_fit2340.py|b|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|147592.00|100.00|473518|451|1.0|0.0|47.1/47.1|
|main.jsonl|RrawU|integrated_v2_fit2340.py|c|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|143419.60|360.40|476464|443|1.0|0.0|48.1/48.1|
|main.jsonl|RrawU-fit4740|integrated_v2_fit4740.py|c|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.75, "Z_TAKE_TH": 0.9}|145979.00|200.00|475242|403|1.0|0.0|49.4/49.5|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.65, "Z_TAKE_TH": 0.875}|153827.00|0.00|493760|509|1.0|0.0|44.3/44.3|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.7, "Z_TAKE_TH": 0.875}|154981.80|65.20|488172|504|1.0|0.0|44.5/44.5|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.8, "Z_TAKE_TH": 0.875}|154106.00|50.00|478218|502|1.0|0.0|44.8/44.8|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.65, "Z_TAKE_TH": 0.9}|153496.00|0.00|486468|448|1.0|0.0|45.2/45.2|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.7, "Z_TAKE_TH": 0.9}|154827.80|65.20|480880|445|1.0|0.0|44.7/44.7|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.8, "Z_TAKE_TH": 0.9}|153593.00|50.00|470914|438|1.0|0.0|45.2/45.2|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.65, "Z_TAKE_TH": 0.925}|152232.00|100.00|478518|398|1.0|0.0|44.8/44.8|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.7, "Z_TAKE_TH": 0.925}|153430.80|165.20|472686|397|1.0|0.0|44.9/44.9|
|plateau.jsonl|Z05-plateau|integrated_v2_fit2340.py|a|{"R_SKILL": false, "USE_R": true, "USE_U": true, "Z_FAIR_K": 0.8, "Z_TAKE_TH": 0.925}|153383.00|100.00|463478|390|1.0|0.0|44.5/44.5|
|scalar_latest.jsonl|latestRcal|candidate_002_fit2340.py|a|{"R_SKILL": true}|153659.00|50.00|477682|441|1.0|0.0|45.9/45.9|
|scalar_latest.jsonl|latestRcal|candidate_002_fit2340.py|b|{"R_SKILL": true}|144504.00|150.00|469116|411|1.0|0.0|47.6/47.6|
|scalar_latest.jsonl|latestRcal|candidate_002_fit2340.py|c|{"R_SKILL": true}|143753.56|250.44|472906|352|1.0|0.0|47.8/47.9|
|scalar_latest.jsonl|latestRcal|candidate_002_fit2340.py|[2875000000, 100000000000000]|{"R_SKILL": true}|148632.00|0.00|213219|2|1.0|0.9729162275257005|69.5/69.5|
|scalar_latest.jsonl|latestRcal|candidate_002_fit2340.py|all|{"R_SKILL": true}|295635.00|0.00|419201|4|1.0|0.9629597745870978|136.1/136.2|
|stress.jsonl|hb5-10ms|hb5_baseline.py|b|{}|131469.00|400.00|449958|449|1.0|None|12.6/12.6|
|stress.jsonl|hb5-10ms|hb5_baseline.py|c|{}|136995.95|812.05|469824|475|1.0|None|13.6/13.6|
|stress.jsonl|best-10ms|best_strategy.py|b|{}|139201.00|400.00|464465|471|1.0|0.0|46.6/46.6|
|stress.jsonl|hb5-10ms|hb5_baseline.py|[2875000000, 100000000000000]|{}|136534.00|0.00|195995|0|0.503|None|19.6/19.6|
|stress.jsonl|best-10ms|best_strategy.py|c|{}|140461.95|1012.05|473200|457|1.0|0.0|48.2/48.2|
|stress.jsonl|best-10ms|best_strategy.py|[2875000000, 100000000000000]|{}|148158.00|0.00|212211|2|1.0|0.9791303156690021|68.2/68.2|
