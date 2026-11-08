# Experimenty a výsledky

[Uzavřená IFJ niche vlna: šest výzkumů a přímé execution měření](../archive/round2/research/ifj_niche_wave_20261107/RESULTS.cs.md). [Předchozí hloubkový audit](../archive/round2/research/ifj_deep_research_20261107/REPORT.cs.md).

Většina pokusů Round 2 je v [archivu](../archive/round2/README.md); zde zůstávají jen ty, na které odkazuje živý kód nebo testy.

Pro nové pokusy začni [key findings](KEY_FINDINGS.cs.md) a [výchozí walk-forward evaluací](WALK_FORWARD.cs.md). Přesné aktivní modely jsou v [active.json](../strategies/active.json).

<!-- active-models:begin -->
## Aktivní modely

Generováno z `strategies/active.json`; modely jsou reference, nikoli nové tvrzení o vítězi.

| Model | Role | Použití |
| --- | --- | --- |
| [r3-dir-r1](../strategies/hybrid_mm_r3_dir_r1.py) | research-reference | Zero-parameter clean directional R1 HB25 (DIR_MODE=1, R3_MODE=0: zeroing INTERCEPT, v1s, tsl, sp2, qi_f1s, f10s, dm10, dm60 and symmetrizing lbq/laq). R3 expanding WF 221850 vs C003 217012 (+4838, +2.23%, paired t=+1.45, penalty 300, sampled DD 9300). See experiments/r3-20261108-035800z-c003-dir-hb25-shrinkage/README.md. |
| [r3-dir-plus-d](../strategies/hybrid_mm_r3_dir_plus_d.py) | research-reference | Clean directional R1 HB25 (DIR_MODE=1) + prefix-fitted deep-insert residual (R3_MODE=1, D-w0.5: deep100, deep500 without mom10). R3 expanding WF 223436 vs C003 217012 (+6424, +2.96%, 4/5 folds, volatile regime +5598 t=+1.89, overall paired t=+1.39, penalty 350, sampled DD 9170). See experiments/r3-20261108-041700z-c003-dir-f10s-plus-deep/README.md. |
| [r3-regime-fv-dmr-tsl20](../strategies/hybrid_mm_r3_regime_fv_dmr_tsl20.py) | research-reference | Research parent for new R3 experiments (user decision, 2026-11-08): deployed C006 (all-trades flow fix, sha 7a5cbe41) with the post-mid-change take gate TSL_MIN_US shortened 100 ms -> 20 ms. Train WF (fixed) 226293 vs deployed C006 222702: +3591, paired t 1.10 (below the 2.0 screen; promoted on mechanism + replication: C003 +6019 t 1.36, pre-fix C006 +3485 t 1.06). Not a submit candidate; C003 remains the recommendation. See experiments/r3-20261108-050000z-c006-deployed-tsl20/. |
| [r3-regime-fv-dmr](../strategies/hybrid_mm_r3_regime_fv_dmr.py) | research-reference | C006: non-promoted residual-feature attempt, retained for research. WF +1.85% vs C003 misses the 2% screen; paired train gain is borderline after ~80 variants. Recommended R3 submit candidate is C003, r3-regime-fv. See sprint/R3_CANDIDATE_CORRECTION.cs.md. Flow-ingestion correction: all market trades consumed before invalid-book return, using original trade timestamps. User-requested correctness fix retained; local native refitted train WF 194797.53 vs 194618.53 (+179, +0.09%, paired t=0.14); penalty +50 and no significant PnL gain, so no performance promotion. Earlier historical scores refer to pre-fix source. See experiments/r3-20261108-031000z-c003-all-trades/ and experiments/r3-20261108-031001z-c006-all-trades/. |
| [r3-guard-lab](../strategies/hybrid_mm_r3_guard_lab.py) | research-reference | C003-derived optional inventory reservation and circuit-breaker experiments; both disabled by default. Remote inventory WF -1.55%, circuit WF -94.62%; neither promoted. OFF reproduces C003 refitted fold curves and full-tape metrics. See experiments/r3-20261108-025000z-c003-inventory-reservation/ and experiments/r3-20261108-025100z-c003-circuit-breaker/. |
| [r3-regime-fv](../strategies/hybrid_mm_r3_regime_fv.py) | candidate | Recommended R3 submit candidate C003 (decision belongs to Dominik Huml): insert-price FV, weight 0.5, ladder/wall filter. Train 330084.76; WF 217012 vs r2-regime 206293 (4/5); historical validation 101482 vs 87735. C006 did not clear promotion. See sprint/R3_CANDIDATE_CORRECTION.cs.md. No Arena action authorized. Source now retains optional CLOSE_ONLY_IMPROVE=False (disabled by default); original replay hash and current-source caveat are in the correction report. See experiments/r3-20261108-014000z-reducing-improvement/. Flow-ingestion correction: all market trades consumed before invalid-book return, using original trade timestamps. User-requested correctness fix retained; local native refitted train WF 195388.53 vs 194339.53 (+1049, +0.54%, paired t=0.82); penalty +50 and no significant PnL gain, so no performance promotion. Earlier historical scores refer to pre-fix source. See experiments/r3-20261108-031000z-c003-all-trades/ and experiments/r3-20261108-031001z-c006-all-trades/. |
| [hb5](../strategies/hybrid_mm_hb5.py) | baseline | Odeslaný incumbent, nezměněná obchodní politika. |
| [v](../strategies/hybrid_mm_v.py) | ablation | HB5 bez ENTRY; odděluje pojistky od ENTRY. |
| [g](../strategies/hybrid_mm_g.py) | ablation | Základní take-replace. |
| [hb1](../strategies/hybrid_market_maker.py) | control | Pasivní forecast kontrola. |
| [queue-mm](../strategies/queue_market_maker.py) | fallback | Maker bez HB forecastu. |
| [hb8](../strategies/hybrid_mm_hb8.py) | candidate | Track Z (R + U), zachovaný R1 kandidát; R2 dosud neověřeno. Viz research/hb8_import_20261107/README.cs.md. |
| [hb5-r2vol](../strategies/hybrid_mm_hb5_r2vol.py) | candidate | HB5-R2 + pull-all realized-volatility gate (10 s, 1.5 ticks/sqrt(s)), MAX_POS 100, HB25 refit on R2 train; R2 WF 97133 vs HB5-R2 27174. See experiments/r2-20261107-202500z-hb5-vol-extension/README.md. |
| [r2-pnlmax](../strategies/hybrid_mm_r2_pnlmax.py) | candidate | Maximum of 47 R2 train expanding-WF settings: 107900 vs 97133; deliberately selected on development PnL. See experiments/r2-20261107-210000z-pnl-max/README.md. |
| [round2-hindsight-ioc](../strategies/round2_hindsight_ioc.py) | oracle-reference | Full Round 2 IOC-only hindsight schedule; 1502597.57 net PnL, flat ending. Future information intentionally embedded; no private-data claim. See experiments/r2-20261107-212100z-oracle-impact/README.md. |
| [ifj](../strategies/insert_fair_mm.py) | candidate | New R2 maker-taker: insert-price fair-value forecast (0.5 s, fit R2 [0,1350) s) for quote skew/pull and IOC takes, 2 s volatility gate with lower gated take margin. R2 WF 173027 vs HB5-R2-VOL 97133; full tape 470459. See experiments/r2-20261107-205200z-insert-fair-jump-mm/README.md. |
| [r2-regime](../strategies/hybrid_mm_r2_regime.py) | candidate | r2-pnlmax regular state + separate volatile state (5 s RV gate 1.5; volatile takes without post-change wait, 50 ms cooldown, threshold 0.5, no calibration). Runner WF 125877 vs 107900, full tape 416002 vs 235586. Dominated by ifj. See experiments/r2-20261107-211600z-regime-switch/README.md. |
| [round3-hindsight-ioc](../strategies/round3_hindsight_ioc.py) | oracle-reference | Full Round 3 hindsight IOC schedule; 1747782.89 net PnL, flat ending; best of 24 full-tape fits/combinations. Future information intentionally embedded. See experiments/r3-20261108-024100z-full-hindsight/README.md. |
| [round3-hindsight-mixed](../strategies/round3_hindsight_mixed.py) | oracle-reference | Full Round 3 hindsight maker/taker schedule; 2454768.70 net PnL, flat ending, above IOC-only 1747782.89. Exact-tape future information embedded; no generalization/submission claim. See experiments/r3-20261108-033500z-hindsight-maker/README.md. |
<!-- active-models:end -->

<!-- canonical-train-eval:pointer -->
Historické TRAIN → EVAL výsledky 78 ID, odlišný protokol než nový walk-forward: [společný přehled](../research/train_eval_20261107/README.md) a [strojová evidence](../research/train_eval_20261107/results.json). Historické katalogové tabulky níže zahrnují také starší pokusy.
<!-- canonical-train-eval:pointer:end -->

Tady najdeš, co jsme zkoušeli, co vyšlo a co zatím čeká na měření. Každý pokus má vlastní report s postupem, kódem a výsledky.

## Výběr trénování a validace

[Společný návod k trénovacím protokolům](TRAINING.cs.md): výchozí expanding walk-forward, volitelný rolling a purged K-fold nad stejným runnerem. `--plan-only` umožňuje zvolit a prohlédnout časový plán bez spuštění experimentu. Původní [HB5 srovnání 15 foldů](r1-20261107-165500z-hb5-cross-validation/COMPARISON.md) a [souvislý full replay](r1-20261107-165500z-hb5-cross-validation/FULL_REPLAY.md) zůstávají samostatnou historickou evidencí.

## Jak číst výsledky

Aktuální stav práce a všechny uložené běhy jsou v generovaném přehledu níže a na začátku jednotlivých reportů. Čísla pocházejí přímo z runneru, stav práce z existující evidence kampaně. Přehled nevybírá vítěze a nečte výsledky testovací rezervy.

Každý pokus uvádí **člena týmu, model a reasoning effort**. Nové běhy je mají v `request.json`, runner je sám zjistí ze session Claude Code/Codex ([detekce a přepsání](WORKFLOW.cs.md#kdo-a-jakým-modelem)). Starší pokusy mají hodnoty zpětně odvozené z commitů a evidence v [attribution.json](attribution.json); co odvodit nešlo, je `unknown`.

Před srovnáváním použij `experiment.py compare`: různé limity pozice, velikosti objednávek nebo podmínky běhu mohou vysvětlit rozdíl v zisku. Úspěšné testy kódu nejsou důkazem ziskovosti. Výsledek na trénovacích datech není ověření na nových datech.

## Která data smíme použít

Aktuální data jsou **Round 3** (`data/round3.csv.gz`, 100 minut) s pevným rozdělením:

| Část | Čas v záznamu | Použití |
| --- | --- | --- |
| Trénovací | od začátku do 3 600 s | Vývoj a ladění |
| Ověřovací | 3 600 až 4 800 s | Ověření vybrané varianty podle pravidel |
| Testovací | od 4 800 s | Rezervováno pro závěrečné vyhodnocení |

Dokud je test uzavřený, nespouštěj cenovou analýzu ani strategii přes celý soubor. Podrobnosti jsou v [pravidlech rozdělení dat](ROUND3_SPLITS.cs.md) a [manifestu aktuálního datasetu](datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json). Kandidáty z Round 2 (včetně koeficientů fitovaných na Round 2) znovu změř na Round 3 train.

**Round 2 je archivovaný** (`data/archive/round2_ARCHIVED_DO_NOT_USE.csv.gz`, [pravidla](ROUND2_SPLITS.cs.md)). Experimenty `r2-*` níže jsou historie na této pásce; jejich cesta `data/round2.csv` znamená archiv. Nový výzkum na něm nedělej. **Aktualizace 18:43 UTC:** uživatelem výslovně vyžádané [souvislé replaye HB5, V a G přes celý Round 2](r2-20261107-183000z-top-three/README.md#full-round-2-outcome-2026-11-07-1843-utc) jsou dokončené. Celá páska včetně původního testu je nyní prozkoumaná vývojová evidence; původní rozdělení a manifest zachováváme, žádná část již není neviděný holdout. Původní pravidlo před tímto otevřením: dokud je test uzavřený, nespouštět cenovou analýzu ani strategii přes celý soubor. Podrobnosti jsou v [pravidlech Round 2](ROUND2_SPLITS.cs.md) a [manifestu Round 2](datasets/88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4.json).

**Round 1 je archivovaný** (`data/archive/round1_ARCHIVED_DO_NOT_USE.csv.gz`, [pravidla](ROUND1_SPLITS.cs.md)). Experimenty `r1-*` níže jsou historie na této pásce; jejich cesta `data/round1.csv` znamená archiv. Nový výzkum na něm nedělej, závěry z Round 1 ověř na Round 3 train. Starší dataset `dd4e00…` sloužil k vývoji a není to žádné kolo.

**Upozornění na otevřenou rezervu Round 1:** pokus [queue-mm](r1-20261107-130600z-queue-mm/README.md) vznikl mimo tento workflow. Spustil své varianty, původní i současný `InventoryMarketMaker` a no-trade na ověřovací i testovací části Round 1 a čtyřikrát přes celý soubor (12:31–13:00 UTC, mimo runner). Pro tyto strategie test už není neviděný. Podrobný seznam běhů je v reportu.

<details>
<summary>Historický katalog a všechny experimenty</summary>

<!-- experiment-catalog:begin -->
## Přehled experimentů

Generováno z evidence kampaní a uložených běhů. Odkaz na report obsahuje všechny dostupné vývojové běhy a jejich výsledky.

| Report | Příprava | Měření | Vyhodnocení | Začlenění | Kdo / model / effort | Běhy runneru |
| --- | --- | --- | --- | --- | --- | ---: |
| [průchod evidencí bez obchodování](r0-20261107-112900z-tracker-smoke/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · high (odhad) | 5 |
| [Lifecycle a konzervativní rezervace](r0-20261107-114016z-order-lifecycle/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 2 |
| [r0-20261107-114016z-validation-harness](r0-20261107-114016z-validation-harness/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 12 |
| [Standard L1 OFI](r0-20261107-114338z-l1-ofi/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 30 |
| [Market-market signed flow](r0-20261107-114338z-market-trade-flow/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 21 |
| [One-lot passive maker](r0-20261107-114338z-one-lot-passive/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 2 |
| [Passive inventory participation skew](r0-20261107-114338z-passive-inventory-skew/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 4 |
| [QI filter](r0-20261107-114338z-qi-withdrawal/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 2 |
| [r0-20261107-114421z-queue-conditioned-cancel](r0-20261107-114421z-queue-conditioned-cancel/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 4 |
| [r0-20261107-114421z-queue-persistence](r0-20261107-114421z-queue-persistence/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 4 |
| [r0-20261107-115523z-inventory-participation](r0-20261107-115523z-inventory-participation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 4 |
| [r0-20261107-115523z-inventory-price-skew](r0-20261107-115523z-inventory-price-skew/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 2 |
| [r0-20261107-115523z-risk-ioc-valve](r0-20261107-115523z-risk-ioc-valve/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 2 |
| [r0-20261107-115523z-size-robustness](r0-20261107-115523z-size-robustness/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Cost-gated IOC](r0-20261107-115622z-cost-gated-ioc/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 4 |
| [Small spatial/temporal LOB predictor](r0-20261107-120000z-deeplob-lite/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Exposure-calibrated GLFT + L1 OFI](r0-20261107-120000z-glft-event-ofi/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 1 |
| [Native multi-leg offline basket adapter](r0-20261107-120000z-offline-basket/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [11: GLFT correctness implementation](r0-20261107-121533z-glft-correctness-audit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [11: executable comparison tooling](r0-20261107-121533z-glft-passive-comparison/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [09: L1 ridge implementation](r0-20261107-121533z-linear-l1-alpha/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [09: explicit multi-level feature implementation](r0-20261107-121533z-mlofi-increment/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [10: QAS alpha price skew implementation](r0-20261107-121533z-qas-alpha-price/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [10: QAS inventory price skew implementation](r0-20261107-121533z-qas-inventory-price/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r0-20261107-123500z-glft-correctness-audit](r0-20261107-123500z-glft-correctness-audit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 2 |
| [r0-20261107-123500z-glft-passive-comparison](r0-20261107-123500z-glft-passive-comparison/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r0-20261107-123500z-integration-artifacts](r0-20261107-123500z-integration-artifacts/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 4 |
| [r0-20261107-123500z-linear-l1-alpha](r0-20261107-123500z-linear-l1-alpha/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 2 |
| [r0-20261107-123500z-mlofi-increment](r0-20261107-123500z-mlofi-increment/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r0-20261107-123500z-qas-alpha-price](r0-20261107-123500z-qas-alpha-price/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r0-20261107-123500z-qas-inventory-price](r0-20261107-123500z-qas-inventory-price/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [D01: Původ a identita dat](r1-20261107-121500z-d01/README.md) | [Hotovo](ROUND1_SPLITS.cs.md) | [Hotovo](ROUND1_SPLITS.cs.md) | [Hotovo](ROUND1_SPLITS.cs.md) | [Začleněno](ROUND1_SPLITS.cs.md) | Dominik Huml · gpt-6.1-sol · high (odhad) | 0 |
| [D02: Rekonstrukce knihy a bilance objemu](r1-20261107-121500z-d02/README.md) | [Hotovo](r1-20261107-121500z-d02/handoff.json) | [Hotovo](r1-20261107-121500z-d02/summary.json) | [Hotovo](r1-20261107-121500z-d02/summary.json) | [Začleněno](r1-20261107-121500z-d02/summary.json) | Dominik Huml · gpt-6.1-sol · high | 0 |
| [D03: Časování událostí](r1-20261107-121500z-d03/README.md) | [Hotovo](r1-20261107-121500z-d03/handoff.json) | [Hotovo](r1-20261107-121500z-d03/results.measure.json) | [Hotovo](r1-20261107-121500z-d03/results.measure.json) | [Začleněno](r1-20261107-121500z-d03/results.measure.json) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [D04: Vkládání, rušení a okamžité příkazy](r1-20261107-121500z-d04/README.md) | [Hotovo](r1-20261107-121500z-d04/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/diagnostics-d04-native/d04-summary.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [D05: Rozpětí cen, hloubka knihy a pořadí objednávek](r1-20261107-121500z-d05/README.md) | [Hotovo](r1-20261107-121500z-d05/handoff.json) | [Hotovo](r1-20261107-121500z-d05/results.measure.json) | [Hotovo](r1-20261107-121500z-d05/results.measure.json) | [Začleněno](r1-20261107-121500z-d05/results.measure.json) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [D06: Volatilita a chování trhu](r1-20261107-121500z-d06/README.md) | [Hotovo](r1-20261107-121500z-d06/handoff.json) | [Hotovo](r1-20261107-121500z-d06/train-analysis.json) | [Hotovo](r1-20261107-121500z-d06/train-analysis.json) | [Začleněno](r1-20261107-121500z-d06/train-analysis.json) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [D07: Změna ceny po události](r1-20261107-121500z-d07/README.md) | [Hotovo](r1-20261107-121500z-d07/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/diagnostics-results-v3/d07.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [D08: Správa objednávek](r1-20261107-121500z-d08/README.md) | [Hotovo](r1-20261107-121500z-d08/handoff.json) | [Hotovo](r1-20261107-121500z-d08/verification.json) | [Hotovo](r1-20261107-121500z-d08/verification.json) | [Začleněno](r1-20261107-121500z-d08/verification.json) | Dominik Huml · gpt-6.1-sol · high | 0 |
| [R25: Vliv zpoždění příkazů](r1-20261107-121500z-r25/README.md) | [Hotovo](../research/experiment_alignment_20261107/risk-checks/20261107T133411022787Z-a47cb2b24790/plan.json) | [Hotovo](../research/experiment_alignment_20261107/risk-checks/20261107T133411022787Z-a47cb2b24790/r25.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high (odhad) | 0 |
| [R26: Obnovování objednávek a pořadí ve frontě](r1-20261107-121500z-r26/README.md) | [Hotovo](configs/r1-20261107-121500z-r26-C001.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 3 |
| [R27: Velikost objednávek](r1-20261107-121500z-r27/README.md) | [Hotovo](configs/r1-20261107-121500z-r27-C001.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 3 |
| [R28: Limit otevřené pozice](r1-20261107-121500z-r28/README.md) | [Hotovo](configs/r1-20261107-121500z-r28-C001.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 3 |
| [R29: Odolnost výsledku vůči nákladům](r1-20261107-121500z-r29/README.md) | [Hotovo](r1-20261107-121500z-r29/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/trading-diagnostics/index.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [R30: Stabilita výsledku v čase](r1-20261107-121500z-r30/README.md) | [Hotovo](r1-20261107-121500z-r30/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/trading-diagnostics/index.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [R31: Srovnání s náhodným filtrem](r1-20261107-121500z-r31/README.md) | [Hotovo](r1-20261107-121500z-r31/handoff.prepare.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 8 |
| [R32: Přínos jednotlivých částí strategie](r1-20261107-121500z-r32/README.md) | [Hotovo](../research/experiment_alignment_20261107/risk-checks/20261107T133411022787Z-a47cb2b24790/plan.json) | [Hotovo](../research/experiment_alignment_20261107/risk-checks/20261107T133411022787Z-a47cb2b24790/r32-v2.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high (odhad) | 0 |
| [S09: Poměr objemů na nejlepších cenách](r1-20261107-121500z-s09/README.md) | [Hotovo](r1-20261107-121500z-s09/handoff.json) | [Hotovo](r1-20261107-121500z-s09/analysis-result.json) | [Hotovo](r1-20261107-121500z-s09/analysis-result.json) | [Začleněno](r1-20261107-121500z-s09/analysis-result.json) | Dominik Huml · gpt-6-luna · xhigh; Dominik Huml · gpt-6.1-sol · high | 0 |
| [S10: Poměr objemů na více cenách](r1-20261107-121500z-s10/README.md) | [Hotovo](r1-20261107-121500z-s10/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/diagnostics-results-v3/s10.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [S11: Změny nabídky a poptávky v knize (OFI)](r1-20261107-121500z-s11/README.md) | [Hotovo](r1-20261107-121500z-s11/handoff.json) | [Hotovo](r1-20261107-121500z-s11/analysis-d02-train-v1.json) | [Hotovo](r1-20261107-121500z-s11/analysis-d02-train-v1.json) | [Začleněno](r1-20261107-121500z-s11/analysis-d02-train-v1.json) | Dominik Huml · gpt-6-luna · xhigh; Dominik Huml · gpt-6.1-sol · high | 0 |
| [S12: Objem nákupů a prodejů beroucích likviditu](r1-20261107-121500z-s12/README.md) | [Hotovo](r1-20261107-121500z-s12/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/diagnostics-results-v3/s12.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [S13: Pokračování cenového pohybu](r1-20261107-121500z-s13/README.md) | [Hotovo](r1-20261107-121500z-s13/handoff.json) | [Hotovo](r1-20261107-121500z-s13/train-analysis.json) | [Hotovo](r1-20261107-121500z-s13/train-analysis.json) | [Začleněno](r1-20261107-121500z-s13/train-analysis.json) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [S14: Návrat ceny k průměru](r1-20261107-121500z-s14/README.md) | [Hotovo](r1-20261107-121500z-s14/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/diagnostics-results-v3/s14.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [S15: Úbytek likvidity](r1-20261107-121500z-s15/README.md) | [Hotovo](r1-20261107-121500z-s15/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/diagnostics-results-v3/s15.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [S16: Závislost signálu na chování trhu](r1-20261107-121500z-s16/README.md) | [Hotovo](r1-20261107-121500z-s16/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/diagnostics-results-v3/s16.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 0 |
| [T17: Strategie bez obchodů](r1-20261107-121500z-t17/README.md) | [Hotovo](r1-20261107-121500z-t17/handoff.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6-luna · xhigh | 2 |
| [T18: Základní pasivní kotování](r1-20261107-121500z-t18/README.md) | [Hotovo](r1-20261107-121500z-t18/handoff.adapter.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 3 |
| [T19: Kotování dál od nejlepší ceny](r1-20261107-121500z-t19/README.md) | [Hotovo](configs/r1-20261107-121500z-t19-C001.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 3 |
| [T20: Posun kotací podle otevřené pozice](r1-20261107-121500z-t20/README.md) | [Hotovo](r1-20261107-121500z-t20/handoff.prepare.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 4 |
| [T21: Filtrování kotací podle poměru objemů](r1-20261107-121500z-t21/README.md) | [Hotovo](r1-20261107-121500z-t21/handoff.prepare.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 3 |
| [T22: Filtrování kotací podle OFI](r1-20261107-121500z-t22/README.md) | [Hotovo](r1-20261107-121500z-t22/handoff.prepare.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 3 |
| [T23: Obchodování ve směru cenového pohybu](r1-20261107-121500z-t23/README.md) | [Hotovo](r1-20261107-121500z-t23/handoff.adapter.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 2 |
| [T24: Obchodování na návrat ceny](r1-20261107-121500z-t24/README.md) | [Hotovo](r1-20261107-121500z-t24/handoff.adapter.json) | [Hotovo](../research/experiment_alignment_20261107/results.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high | 2 |
| [Round 1 hindsight PnL bound](r1-20261107-121554z-pnl-bound/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Executable hindsight benchmark](r1-20261107-122133z-executable-hindsight/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Round 1: přehled train a posouzení splitů](r1-20261107-122600z-overview-splits/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · high (odhad) | 0 |
| [Audit týmového InventoryMarketMaker na Round 1 train](r1-20261107-123100z-inventory-mm-audit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high | 14 |
| [market maker using the full inventory budget](r1-20261107-123500z-mm-capacity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high (odhad) | 9 |
| [Market making s predikcí ceny a kombinace](r1-20261107-125300z-alpha-mm-combos/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high | 19 |
| [Kauzální ridge predikce mid z L1/L3 knihy a toku](r1-20261107-125300z-ridge-mid-signal/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high | 0 |
| [R30M: skutečné fill markouty z replay logů](r1-20261107-125500z-r30m/README.md) | [Hotovo](r1-20261107-125500z-r30m/markout_measure.json) | [Hotovo](../research/experiment_alignment_20261107/trading-diagnostics/index.json) | [Hotovo](../research/experiment_alignment_20261107/REPORT.cs.md) | [Začleněno](../research/experiment_alignment_20261107/REPORT.cs.md) | Dominik Huml · gpt-6.1-sol · high (odhad) | 0 |
| [Certified maximum-PnL interval](r1-20261107-125829z-certified-pnl/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high (odhad) | 0 |
| [Legacy market maker versus current replenishment on Round 1 train](r1-20261107-125907z-legacy-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high (odhad) | 0 |
| [Market maker využívající celé pásmo pozice a pořadí ve frontě](r1-20261107-130600z-queue-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high (odhad) | 2 |
| [Přínos zlepšení ceny o tick u InventoryMarketMaker](r1-20261107-131000z-improve-ablation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high | 3 |
| [Ověření C001 a A2 na validation](r1-20261107-131000z-maker-validation-pair/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high | 0 |
| [Stažení ohrožené strany zmenšením objednávky místo zrušení](r1-20261107-131000z-modify-shrink-pull/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high | 6 |
| [Standard-protocol replay of the 422k market maker](r1-20261107-132026z-maker-replay/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 2 |
| [Jednotná reprodukce a audit experimentů](r1-20261107-132300z-alignment/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 10 |
| [Round 1: prevzatie a meranie plánov 01–12](r1-20261107-133000z-plans-evaluation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 2 |
| [Hybrid maker: queue-aware quoting plus a 1 s flow/imbalance forecast](r1-20261107-135000z-hybrid-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 4 |
| [F35: standalone C004 a sizing kontrola](r1-20261107-135748z-c004-standalone/README.md) | [Hotovo](r1-20261107-135748z-c004-standalone/summary.json) | [Hotovo](r1-20261107-135748z-c004-standalone/summary.json) | [Hotovo](r1-20261107-135748z-c004-standalone/summary.json) | [Začleněno](r1-20261107-135748z-c004-standalone/summary.json) | neuvedeno | 4 |
| [Maximum Round 1 gain: perfect-foresight oracle executed by the real simulator](r1-20261107-140335z-oracle-max-gain/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 0 |
| [Short-biased HB1 maker (persistent short inventory target)](r1-20261107-151317z-short-bias/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · low | 25 |
| [stopa G: spread-1 take-replace IOC nad HB2-fairk](r1-20261107-151500z-take-replace/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · claude-opus-5-5 · high | 15 |
| [Conditional short-only 1 s forecast taker](r1-20261107-151839z-short-flow-taker/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · kimi · max | 4 |
| [Subtractive ablation of the HB1 forecast](r1-20261107-152300z-hybrid-ablation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Sweep fade: deep resting orders that catch and fade multi-level sweeps](r1-20261107-152413z-sweep-fade/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · low | 5 |
| [Wall pennying: quote in front of large visible resting orders](r1-20261107-152413z-wall-penny/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · low | 4 |
| [Probes for a structural jump above HB3 (replay ghosts, sweep depth, queue bank, volatility edge, nonlinear forecast)](r1-20261107-153500z-ceiling-probes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [HB3 plus next-level queue reservation](r1-20261107-153700z-hybrid-ladder/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [HB2 and HB3 hybrid makers as registered runner runs](r1-20261107-154801z-hybrid-mm-hb23/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 6 |
| [Basket one-book execution control](r1-20261107-160800z-native-port-basket-execution/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gpt-6.1-sol · medium | 2 |
| [DeepLOB-lite frozen import](r1-20261107-160800z-native-port-deeplob-lite/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gpt-6.1-sol · medium | 2 |
| [GLFT/AS + OFI](r1-20261107-160800z-native-port-glft-ofi/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gpt-6.1-sol · medium | 5 |
| [Decision-targeted models for HB3's touch / step-back choice](r1-20261107-161000z-hb-decision/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [HB3 execution, queue position and inventory dynamics](r1-20261107-161000z-hb-execution/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [HB3 with an online-adaptive forecast, plus overlay ideas](r1-20261107-161000z-hb-online/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [HB5 promotion](r1-20261107-164500z-hb5-promotion/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Pareto front take-replace G: zisk × riziko × agresivita](r1-20261107-164500z-take-replace-pareto/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · claude-opus-5-5 · high | 1 |
| [HB5 cross-validation](r1-20261107-165500z-hb5-cross-validation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gpt-6.1-sol · medium | 0 |
| [Public-market basket: HB5, G and G-calm](r1-20261107-174700z-public-market-basket/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Společné walk-forward baseline po migraci evaluátoru](r1-20261107-175800z-walk-forward-baselines/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · low | 5 |
| [Crypto exchange-scale stress test](r1-20261107-crypto-native-scale/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [BTC and ETH transfer stress test](r1-20261107-crypto-transfer/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Round 2: top three carried-over strategies](r2-20261107-183000z-top-three/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 3 |
| [proč HB5 na Round 2 ztrácí: graf hypotéz a rychlé rozlišující testy](r2-20261107-193000z-information-first/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · claude-opus-5-5 · high; Dominik Huml · claude-opus-5-5 · xhigh | 60 |
| [Volatility-aware HB5 for Round 2](r2-20261107-202500z-hb5-vol-extension/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [kauzální model toxicity pasivních fillů, IOC redukce a robustnost VOL21](r2-20261107-203000z-toxicity-model/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · claude-opus-5-5 · xhigh | 7 |
| [logistic-takes — nepotvrdené](r2-20261107-204823z-yx10-logistic-takes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [measurement-contract — nepotvrdené](r2-20261107-204823z-yx2-measurement-contract/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 17 |
| [vol-hurdle — nepotvrdené](r2-20261107-204823z-yx7-vol-hurdle/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 12 |
| [Online fill-feedback quote edges above the volatility-gated baseline](r2-20261107-205000z-fill-feedback/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padi142 · gpt-6.1-sol · high | 98 |
| [Insert-price fair value maker-taker with jump protection](r2-20261107-205200z-insert-fair-jump-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Round 2 PnL maximization](r2-20261107-210000z-pnl-max/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 78 |
| [Předstih varování před skokem](r2-20261107-211500z-jump-risk/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · xhigh | 3 |
| [separate regular and volatile strategy states](r2-20261107-211600z-regime-switch/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 7 |
| [bounded-preserving flow scale EWMA](r2-20261107-211854z-zx7-flow-ewma/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 3 |
| [target 1.3 million](r2-20261107-212100z-oracle-impact/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [IFJ causal prefix-fit adapter (bounded infrastructure)](r2-20261107-214500z-ifj-prefix-fit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Public leader mechanism scouting](r2-20261107-235600z-delfini-scouting/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · kimi · xhigh | 4 |
| [Round 2 leaders on Round 3 train](r3-20261108-001100z-top-three/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 3 |
| [ID-gap jump alarm on joint6](r3-20261108-001500z-id-gap-jump/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 12 |
| [hidden-insert jump guard on joint6](r3-20261108-001600z-jump-guard/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Does an explicit pressure lifecycle improve decisions?](r3-20261108-003623z-pressure-lifecycle/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 7 |
| [Short-history bot trade predictor](r3-20261108-004800z-trade-history/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 4 |
| [joint6 + hidden-insert quote guard (d2), frozen and placebo-tested](r3-20261108-005100z-gap-pull/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 4 |
| [r3-20261108-005800z-r2regime-transfer](r3-20261108-005800z-r2regime-transfer/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · claude-opus-5-5 · high; LufyCZ · gpt-6.1-sol · high; Padias · claude-opus-5-5 · high | 18 |
| [age: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-age/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [burst: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-burst/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [depth: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-depth/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [flow: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-flow/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [microprice: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-microprice/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [momentum: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-momentum/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [ofi: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-ofi/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [Feature-by-feature lifecycle and response sensitivity](r3-20261108-005942z-feature-sensitivity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 2 |
| [spread: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-spread/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [touch: one-factor lifecycle sensitivity](r3-20261108-005942z-feature-touch/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 10 |
| [Take stale touch liquidity](r3-20261108-011000z-stale-liquidity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 5 |
| [vacated-level guard on C003](r3-20261108-012200z-vacated-level-guard/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 5 |
| [release unsupported inventory](r3-20261108-012300z-inventory-release/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 6 |
| [Allocate capacity and close stale-quote trades](r3-20261108-012500z-stale-capacity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 10 |
| [Realize stale-trade edge with a passive exit](r3-20261108-013500z-stale-passive-exit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 5 |
| [justify inside-spread quotes](r3-20261108-013500z-supported-improvement/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 3 |
| [price closing fills, budget opening fills](r3-20261108-014000z-reducing-improvement/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 2 |
| [freeze C003's position while the spread is blown out](r3-20261108-014200z-spread-position-lock/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 5 |
| [react to large executed IOCs on C003](r3-20261108-015600z-large-ioc-follow/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 8 |
| [learn opening IOC quality](r3-20261108-020000z-opening-ioc-quality/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 4 |
| [Round 2 regime-switch IFJ na Round 3](r3-20261108-020000z-regime-ifj-joint6-transfer/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-sonnet-5-5 · high | 1 |
| [Add stale-liquidity trades to C006](r3-20261108-021500z-c006-stale-overlay/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 5 |
| [Round 3 full-tape hindsight PnL optimization](r3-20261108-024100z-full-hindsight/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 0 |
| [r3-20261108-024100z-tooling-parity](r3-20261108-024100z-tooling-parity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 1 |
| [r3-20261108-025000z-c003-inventory-reservation](r3-20261108-025000z-c003-inventory-reservation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [vědomé držení inventáře nad ±100](r3-20261108-025000z-over-band/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r3-20261108-025100z-c003-circuit-breaker](r3-20261108-025100z-c003-circuit-breaker/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r3-20261108-031000z-c003-all-trades](r3-20261108-031000z-c003-all-trades/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gpt-6.1-sol · medium | 2 |
| [r3-20261108-031001z-c006-all-trades](r3-20261108-031001z-c006-all-trades/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gpt-6.1-sol · medium | 2 |
| [opening maker action value (predictive gate)](r3-20261108-033000z-M01-maker-value/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [target 2 million](r3-20261108-033500z-hindsight-maker/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 0 |
| [whole-policy opening maker selector economics](r3-20261108-034000z-M03-maker-economics/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gpt-6.1-sol · high | 6 |
| [r3-20261108-034442z-rdf-gated-take](r3-20261108-034442z-rdf-gated-take/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 6 |
| [r3-20261108-034443z-crx-gated-controller](r3-20261108-034443z-crx-gated-controller/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 13 |
| [r3-20261108-034444z-ohc-opening-half](r3-20261108-034444z-ohc-opening-half/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 6 |
| [r3-20261108-034500z-oracle-momentum-hold](r3-20261108-034500z-oracle-momentum-hold/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 7 |
| [r3-20261108-035800z-c003-dir-hb25-shrinkage](r3-20261108-035800z-c003-dir-hb25-shrinkage/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gemini-4-argon · high | 6 |
| [r3-20261108-040500z-c003-take-gates](r3-20261108-040500z-c003-take-gates/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 7 |
| [r3-20261108-040536z-gated-forecast-fit](r3-20261108-040536z-gated-forecast-fit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 4 |
| [r3-20261108-041427z-fast-onset-takes](r3-20261108-041427z-fast-onset-takes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 5 |
| [r3-20261108-041700z-c003-dir-f10s-plus-deep](r3-20261108-041700z-c003-dir-f10s-plus-deep/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gemini-4-argon · high | 6 |
| [r3-20261108-042502z-gap-armed-takes](r3-20261108-042502z-gap-armed-takes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 6 |
| [r3-20261108-042830z-book-collapse](r3-20261108-042830z-book-collapse/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 3 |
| [r3-20261108-042843z-gap-spread2-takes](r3-20261108-042843z-gap-spread2-takes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 5 |
| [r3-20261108-043000z-c003-residual-forecast](r3-20261108-043000z-c003-residual-forecast/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 8 |
| [C006 historical R2 + R3 HB25 refit](r3-20261108-043000z-c006-r2r3/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | olexamatej · gpt-6.1-sol · medium | 4 |
| [r3-20261108-043500z-c003-take-timing](r3-20261108-043500z-c003-take-timing/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 4 |
| [Inventory-aware action-value policy](r3-20261108-043900z-inventory-action-value/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 4 |
| [r3-20261108-044500z-c003-rc-quantile](r3-20261108-044500z-c003-rc-quantile/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 5 |
| [r3-20261108-044500z-runner-fit-check](r3-20261108-044500z-runner-fit-check/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high | 8 |
| [r3-20261108-045000z-c006-tsl20](r3-20261108-045000z-c006-tsl20/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 3 |
| [r3-20261108-050000z-c006-deployed-tsl20](r3-20261108-050000z-c006-deployed-tsl20/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 3 |
| [r3-20261108-050000z-live-quote-value](r3-20261108-050000z-live-quote-value/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r3-20261108-050700z-sweep-geometry](r3-20261108-050700z-sweep-geometry/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r3-20261108-051000z-parent-take-retry](r3-20261108-051000z-parent-take-retry/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · high | 3 |
| [r3-20261108-051500z-book-aware-sweep](r3-20261108-051500z-book-aware-sweep/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 4 |
| [r3-20261108-052100z-liquidity-elasticity](r3-20261108-052100z-liquidity-elasticity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r3-20261108-052500z-forecast-transport](r3-20261108-052500z-forecast-transport/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r3-20261108-053300z-book-state-trees](r3-20261108-053300z-book-state-trees/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [R4 observable ID-gap bursts and executable jump liquidity](r4-20261108-074000z-visible-gap-edge/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Joint volatile-take prediction with matched signal activity](r4-20261108-075000z-joint-volatile-take/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Combine the new order-placement forecast with established execution fixes](r4-20261108-080000z-opf-information-routing/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [provenance bridge](upload/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 1 |
| [Marker added to verify the qminers.krejzac.cz push webhook rebuilds the dashboard. Safe to delete.](webhook-smoke/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
<!-- experiment-catalog:end -->

</details>

<details>
<summary>Historické strategie a původní popisy</summary>

## Strategie v repozitáři

| Kód | Co dělá | Co je ověřené |
| --- | --- | --- |
| [TemplateStrategy](../strategies/template_strategy.py) | Neposílá objednávky. Slouží jako srovnání s nulovým obchodováním. | [Kontrola infrastruktury](r0-20261107-112900z-tracker-smoke/README.md): na třech tehdejších blocích byly hotovost, pozice, zisk, pokuty a počet vyplněných objednávek nulové. Jde o starší dataset. |
| [TrendFollowerStrategy](../strategies/archive/round1/trend_follower.py) | Posílá okamžité jednolotové příkazy podle směru toku obchodů a střídá strany. | Má známou chybu: po `CANCELED` nebo `REJECTED` neuvolní příznak čekající objednávky. V archivu nemá uložené měření. [Podrobnosti](../CORE_KNOWLEDGE.md). |
| [InventoryMarketMaker](../strategies/archive/round1/inventory_market_maker.py) | Kotuje na nejlepších cenách. Při rozpětí alespoň 3 ticků nabídne o tick lepší cenu. Hlídá pozici ±100 včetně čekajících příkazů. | [Audit na trénovacích datech Round 1](r1-20261107-123100z-inventory-mm-audit/README.md): zisk +245 851 proti nulové strategii, bez pokut. [Ověření přes runner](r1-20261107-131000z-maker-validation-pair/README.md): validation **88 384**, bez pokut; varianta se stažením strany podle predikce 88 123, proto zůstává tato jednodušší verze. [Formálny frozen native final aj celý produkčný replay](r1-20261107-133000z-plans-evaluation/README.md) boli následne overené: test 88 060, celý replay 422 391, penalty 0; rezerva už bola tímovo preskúmaná. [Bez zlepšení ceny o tick](r1-20261107-131000z-improve-ablation/README.md) o 0,78 % méně. Původní týmová verze: LufyCZ, `d8f7e02`. |

| [GLFTOFIStrategy](../strategies/archive/round1/glft_ofi.py) | Importovaný GLFT/AS+OFI port s L2 agregáciou a ohraničeným online fitom intenzity; cap 20. | [Native port a merania](r1-20261107-160800z-native-port-glft-ofi/README.md). Výskumná alternatíva bez promotion; pôvodná verzia je zachovaná v [archíve](../research/native_method_ports_20261107/original_sources/glft_ofi_before_port.py). |
| [NoTradeStrategy](../strategies/archive/round1/no_trade.py) | Samostatná nulová kontrola. | Infraštruktúrna baseline; neposiela objednávky, ekonomický edge sa nepredpokladá. |
| [MarketMaker](../strategies/archive/round1/market_maker.py) | Existujúci parameterizovaný pasívny maker z main. | [Merania kapacity a prístupy k dátam](r1-20261107-123500z-mm-capacity/README.md); v prevzatí 01–12 sa znovu neladil. |
| [AS market maker](../strategies/archive/round1/as_market_maker.py) | Existujúca Avellaneda–Stoikov alternatíva z main. | Mimo plány01–12; v tomto prevzatí nemá nové meranie ani promotion. |
| [Signal taker](../strategies/archive/round1/signal_taker.py) | Existujúci taker s cost gate z main. | Mimo plány01–12; nezamieňať s osobitným cost-gated-ioc experimentom08. Nové meranie ani promotion tu neprebehli. |

| [HybridMarketMaker](../strategies/hybrid_market_maker.py) | queue_mm maker (celé pásmo ±100, stojící kotace, `OVERSUB`) + kauzální lineární predikce midu za 1 s (nerovnováha počtu i objemu objednávek na touch, agresivní tok, poslední pohyby). Predikce posouvá férovou cenu, takže ohrožená kotace ustoupí o tick a zařadí se do fronty další úrovně dřív. | [hybrid-mm](r1-20261107-135000z-hybrid-mm/README.md): train **336 372** (queue_mm 274 691, C001 245 851), validation přes runner **114 846** (queue_mm 91 022, C001 88 384), pokuta 50, všechny 10min bloky validation lepší. Test neotevřen (již použit pro C001). Bajtově shodný s validovaným snapshotem. |

| [DeepLOBLiteStrategy](../strategies/archive/round1/deeplob_lite.py) | Model 4×16×3, 2211 parametrov; pretrénovaný na Round 1 train prefixe, pasívne príkazy, cap 8. | [Tréning a frozen replay](r1-20261107-160800z-native-port-deeplob-lite/README.md); bez promotion. Pôvodné váhy aj zdroje zachované. |
| [OfflineBasketStrategy](../strategies/archive/round1/offline_basket.py) | One-book pasívna execution kontrola, cap 12; nejde o multi-instrument basket model. | [Native train a validation](r1-20261107-160800z-native-port-basket-execution/README.md); bez promotion pôvodnej basket hypotézy. |

Samotné umístění v `strategies/` neznamená prokázaný přínos. Při přidání strategie doplň odkaz na experiment a měření.


</details>

## Jak přidat další pokus

Postup je v [market-experiment](../skills/market-experiment/SKILL.md) a [rychlé smyčce](ITERATION.cs.md):
`idea` založí pokus z přesně změřeného rodiče, `try` zveřejní hypotézu, zaregistruje a spustí varianty
na walk-forward plánu, porovná je párovými bloky, ověří kontrolu `off`, zapíše `screens/<id>.md` a obnoví
tento katalog. Pokus žije v `experiments/<id>/` na `main`; vlastní větev je potřeba jen při změně sdíleného
kódu. Výsledek, omezení a rozhodnutí (`archive`, `promote`, `pending`) napiš do reportu, i při neúspěchu.
Commituj přes `tools/commit_paths.py` (sdílený checkout). Stav kampaní patří do jejich `runtime.json`,
výsledky do runneru; generované bloky se ručně neupravují.

## Kde najít kód a výsledky

- `experiments/<id>/README.md`: hypotéza, mechanismus, výsledky a rozhodnutí; `screens/` obsahuje výstupy `try`.
- `experiments/{datasets,hypotheses,configs,runs}/`: neměnné záznamy runneru. `runs/<run-id>/` má `request.json`
  (zadání, hashe, prostředí, autor), `source/` (spuštěný kód), `outcome.json` a `folds/<n>/` (`result.json`,
  `pnl.csv`, `fit.json`). Nové běhy a poznámky se přidávají, původní se nepřepisují.
- Starší ruční běhy mají `experiments/<id>/runs/<run-id>/` s `provenance.md`; tento formát zůstává čitelný.
- Velké logy jsou v `logs/` a data v `data/`; Git je ignoruje. Kód starších pokusů na vlastních větvích:
  `git show experiments/<id>:experiments/<id>/strategy.py`.

## Starší podklady

- [Kontrola runneru na nulové strategii](r0-20261107-112900z-tracker-smoke/README.md): 2 000 000 událostí, nulový výsledek na tehdejších blocích. Dokončeno a archivováno.
- [Audit původních syntetických dat](../research/sample_audit_20261107/REPORT.cs.md).
- [Opětovná kontrola nahrazeného datasetu](../research/data_recheck_20261107/REPORT.cs.md).

Tyto podklady vznikly před současnou sérií experimentů. Nejde o dodatečně zaregistrované pokusy Round 1.
