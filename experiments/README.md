# Experimenty a výsledky

[Uzavřená IFJ niche vlna: šest výzkumů a přímé execution měření](../research/ifj_niche_wave_20261107/RESULTS.cs.md). [Předchozí hloubkový audit](../research/ifj_deep_research_20261107/REPORT.cs.md).

Pro nové pokusy začni [key findings](KEY_FINDINGS.cs.md) a [výchozí walk-forward evaluací](WALK_FORWARD.cs.md). Přesné aktivní modely jsou v [active.json](../strategies/active.json).

<!-- active-models:begin -->
## Aktivní modely

Generováno z `strategies/active.json`; modely jsou reference, nikoli nové tvrzení o vítězi.

| Model | Role | Použití |
| --- | --- | --- |
| [r3-regime-fv](../strategies/hybrid_mm_r3_regime_fv.py) | candidate | R3 incumbent C003: r2-regime + insert-price fair value (fit R3 train [0,1350) s, weight 0.5, ladder/wall filter) in volatile takes and passive skew/pull. R3 train WF 217012 vs r2-regime 206293 vs joint6 165590; continuous train 330085. See sprint/README.md and experiments/r3-20261108-005800z-r2regime-transfer/. Default policy remains C003, exactly reproduced by native WF disabled control 20261108T014214795881Z-2280d24274f4. Optional constructor CLOSE_ONLY_IMPROVE=True is a measured risk alternative: WF 215608, sampled DD 3494 vs 9624, but fails fold/markout floors; not a promoted policy. See experiments/r3-20261108-014000z-reducing-improvement/. |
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
| [Round 2 loss diagnosis and HB5 parameter-only retune](r2-20261107-185500z-vol-regime-params/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [HB8 on Round 2 and parameter-only retune](r2-20261107-191000z-hb8-params/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 8 |
| [proč HB5 na Round 2 ztrácí: graf hypotéz a rychlé rozlišující testy](r2-20261107-193000z-information-first/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · claude-opus-5-5 · high; Dominik Huml · claude-opus-5-5 · xhigh | 60 |
| [Round 2 ordinary volatility and execution capture](r2-20261107-193300z-noncrash-volatility/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [A — dynamic IOC sizing](r2-20261107-200000z-hb8-execution/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [C — inventory budgets](r2-20261107-200000z-hb8-inventory/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [B — queue-aware take versus keep](r2-20261107-200000z-hb8-queue/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [E — execution timing and terminal inventory](r2-20261107-200000z-hb8-timing/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [D — wide-spread quoting](r2-20261107-200000z-hb8-wide/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Avellaneda-Stoikov maker with online volatility and intensity (new strategy)](r2-20261107-201000z-adaptive-as-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Asymmetric forecast pull](r2-20261107-201000z-asym-pull/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Deep-book imbalance inventory target (new strategy)](r2-20261107-201000z-deep-book-target/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Inventory-aware quote sizing](r2-20261107-201000z-inv-sizing/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Inventory stop-loss and time stop](r2-20261107-201000z-inv-stop/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Market-by-order signals from individual order IDs (new strategy)](r2-20261107-201000z-mbo-order-signals/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Online recursive least squares forecast (new strategy)](r2-20261107-201000z-online-rls-forecast/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Ordinary-volatility execution ablations on Round 2](r2-20261107-201000z-ordinary-ablations/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 11 |
| [Online forecast calibration for passive skew](r2-20261107-201000z-passive-calibration/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Queue-position expected-value maker (new strategy)](r2-20261107-201000z-queue-value-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Jump and sweep shock guard](r2-20261107-201000z-shock-guard/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Slow 30 s reversal as inventory target](r2-20261107-201000z-slow-reversal/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Deep ladder that catches overshoots (new strategy)](r2-20261107-201000z-spike-ladder/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Sweep continuation taker (new strategy)](r2-20261107-201000z-sweep-follow/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [G-style take volume on the R2 reference maker](r2-20261107-201000z-take-engine/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Causal volatility gate on passive quoting](r2-20261107-201000z-vol-gate/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Volatility-regime momentum taker (new strategy)](r2-20261107-201000z-vol-momentum-taker/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [reprodukovateľné fixed HB8/HB5 kontroly](r2-20261107-202011z-zx1-baseline-audit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 2 |
| [Volatility-aware HB5 for Round 2](r2-20261107-202500z-hb5-vol-extension/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [R2 market anatomy: train-only latency, liquidity and signal diagnostics](r2-20261107-202500z-market-anatomy/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · medium | 0 |
| [kompaktný execution observer](r2-20261107-202539z-zx2-observer/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 3 |
| [TOX: kauzální model toxicity pasivních fillů, IOC redukce a robustnost VOL21](r2-20261107-203000z-toxicity-model/README.md) | [Hotovo](r2-20261107-203000z-toxicity-model/README.md) | [Hotovo](runs/20261107T210603263159Z-40ccb508c35c/outcome.json) | [Hotovo](../research/r2_toxicity_model_20261107/cycle3_results.json) | [Hotovo](r2-20261107-203000z-toxicity-model/README.md) | Dominik Huml · claude-opus-5-5 · xhigh | 7 |
| [safe reservation bez zmeny HB8 alpha](r2-20261107-203925z-zx3-safe-reservation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 4 |
| [Directional-efficiency inventory controller on the remote runner](r2-20261107-204000z-directional-efficiency/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padi142 · gpt-6.1-sol · high | 89 |
| [Volatility gate on HB8 vs HB5](r2-20261107-204500z-hb8-vol-gate/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [R2 perfect-foresight capacity: executable oracle and certified ceiling](r2-20261107-204500z-oracle-capacity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · medium | 0 |
| [Yx1: audit — nepotvrdené](r2-20261107-204823z-yx1-audit/README.md) | [Hotovo](../research/yx_20261107/audit.json) | [Hotovo](../research/yx_20261107/audit.json) | [Hotovo](../research/yx_20261107/audit.json) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | neuvedeno | 0 |
| [Yx10: logistic-takes — nepotvrdené](r2-20261107-204823z-yx10-logistic-takes/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx11: quantile-takes — nepotvrdené](r2-20261107-204823z-yx11-quantile-takes/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx12: distribution-table — nepotvrdené](r2-20261107-204823z-yx12-distribution-table/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx13: edge-sizing — development grid completed](r2-20261107-204823z-yx13-edge-sizing/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](r2-20261107-204823z-yx13-edge-sizing/README.md) | [Hotovo](r2-20261107-204823z-yx13-edge-sizing/README.md) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 12 |
| [Yx14: confidence-sizing — nepotvrdené](r2-20261107-204823z-yx14-confidence-sizing/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx14-confidence-sizing/README.md) | [Hotovo](r2-20261107-204823z-yx14-confidence-sizing/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 9 |
| [Yx15: deep-ioc — nepotvrdené](r2-20261107-204823z-yx15-deep-ioc/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx15-deep-ioc/README.md) | [Hotovo](r2-20261107-204823z-yx15-deep-ioc/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 6 |
| [Yx16: persistence-cooldown — development grid completed](r2-20261107-204823z-yx16-persistence-cooldown/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](r2-20261107-204823z-yx16-persistence-cooldown/README.md) | [Hotovo](r2-20261107-204823z-yx16-persistence-cooldown/README.md) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 3 |
| [Yx17: freshness — nepotvrdené](r2-20261107-204823z-yx17-freshness/README.md) | [Hotovo](r2-20261107-201000z-ordinary-ablations/README.md) | Čeká | Čeká | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | neuvedeno | 0 |
| [Yx18: pending-risk — nepotvrdené](r2-20261107-204823z-yx18-pending-risk/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx18-pending-risk/README.md) | [Hotovo](r2-20261107-204823z-yx18-pending-risk/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 2 |
| [Yx19: feature-ablation — nepotvrdené](r2-20261107-204823z-yx19-feature-ablation/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx2: measurement-contract — nepotvrdené](r2-20261107-204823z-yx2-measurement-contract/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](../research/yx_20261107/surface.json) | [Běží](../research/yx_20261107/CHECKPOINT.md) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 17 |
| [Yx20: fixed-u-mix — development grid completed](r2-20261107-204823z-yx20-fixed-u-mix/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](r2-20261107-204823z-yx20-fixed-u-mix/README.md) | [Hotovo](r2-20261107-204823z-yx20-fixed-u-mix/README.md) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 4 |
| [Yx21: adaptive-blend — nepotvrdené](r2-20261107-204823z-yx21-adaptive-blend/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx22: skill-gain — development grid completed](r2-20261107-204823z-yx22-skill-gain/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](r2-20261107-204823z-yx22-skill-gain/README.md) | [Hotovo](r2-20261107-204823z-yx22-skill-gain/README.md) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 3 |
| [Yx23: robust-gain — nepotvrdené](r2-20261107-204823z-yx23-robust-gain/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx24: three-experts — nepotvrdené](r2-20261107-204823z-yx24-three-experts/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx25: expert-warmup — development grid completed](r2-20261107-204823z-yx25-expert-warmup/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](r2-20261107-204823z-yx25-expert-warmup/README.md) | [Hotovo](r2-20261107-204823z-yx25-expert-warmup/README.md) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 8 |
| [Yx26: robust-target — nepotvrdené](r2-20261107-204823z-yx26-robust-target/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx27: rolling-refit — nepotvrdené](r2-20261107-204823z-yx27-rolling-refit/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx28: recursive-fit — nepotvrdené](r2-20261107-204823z-yx28-recursive-fit/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx29: conditional-fair — nepotvrdené](r2-20261107-204823z-yx29-conditional-fair/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx29-conditional-fair/README.md) | [Hotovo](r2-20261107-204823z-yx29-conditional-fair/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 9 |
| [Yx3: early-crash — nepotvrdené](r2-20261107-204823z-yx3-early-crash/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](../research/yx_20261107/surface.json) | [Hotovo](../research/yx_20261107/surface.json) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 3 |
| [Yx30: toxic-l2 — nepotvrdené](r2-20261107-204823z-yx30-toxic-l2/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx30-toxic-l2/README.md) | [Hotovo](r2-20261107-204823z-yx30-toxic-l2/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 6 |
| [Yx31: entry-interval — development grid completed](r2-20261107-204823z-yx31-entry-interval/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](r2-20261107-204823z-yx31-entry-interval/README.md) | [Hotovo](r2-20261107-204823z-yx31-entry-interval/README.md) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 9 |
| [Yx32: entry-shift — nepotvrdené](r2-20261107-204823z-yx32-entry-shift/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx33: passive-ladder — development grid completed](r2-20261107-204823z-yx33-passive-ladder/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](r2-20261107-204823z-yx33-passive-ladder/README.md) | [Hotovo](r2-20261107-204823z-yx33-passive-ladder/README.md) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 7 |
| [Yx34: asymmetric-ladder — nepotvrdené](r2-20261107-204823z-yx34-asymmetric-ladder/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx34-asymmetric-ladder/README.md) | [Hotovo](r2-20261107-204823z-yx34-asymmetric-ladder/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 4 |
| [Yx35: conditional-capacity — nepotvrdené](r2-20261107-204823z-yx35-conditional-capacity/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx35-conditional-capacity/README.md) | [Hotovo](r2-20261107-204823z-yx35-conditional-capacity/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 6 |
| [Yx36: inventory-target — nepotvrdené](r2-20261107-204823z-yx36-inventory-target/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx36-inventory-target/README.md) | [Hotovo](r2-20261107-204823z-yx36-inventory-target/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 4 |
| [Yx37: conditional-unwind — nepotvrdené](r2-20261107-204823z-yx37-conditional-unwind/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx38: online-hurdle — nepotvrdené](r2-20261107-204823z-yx38-online-hurdle/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx39: bandit — nepotvrdené](r2-20261107-204823z-yx39-bandit/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx4: regime-attribution — nepotvrdené](r2-20261107-204823z-yx4-regime-attribution/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx40: disagreement-gate — nepotvrdené](r2-20261107-204823z-yx40-disagreement-gate/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx41: uncertainty — nepotvrdené](r2-20261107-204823z-yx41-uncertainty/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx42: policy-scheduler — nepotvrdené](r2-20261107-204823z-yx42-policy-scheduler/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx43: snapshot-integrity — nepotvrdené](r2-20261107-204823z-yx43-snapshot-integrity/README.md) | [Hotovo](../research/yx_20261107/audit.json) | [Hotovo](../research/yx_20261107/audit.json) | [Hotovo](../research/yx_20261107/audit.json) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | neuvedeno | 0 |
| [Yx44: snapshot-augmentation — nepotvrdené](r2-20261107-204823z-yx44-snapshot-augmentation/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx45: volume-augmentation — nepotvrdené](r2-20261107-204823z-yx45-volume-augmentation/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx46: path-time-augmentation — nepotvrdené](r2-20261107-204823z-yx46-path-time-augmentation/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx47: event-tape-integrity — nepotvrdené](r2-20261107-204823z-yx47-event-tape-integrity/README.md) | [Hotovo](../research/yx_20261107/audit.json) | [Hotovo](../research/yx_20261107/audit.json) | [Hotovo](../research/yx_20261107/audit.json) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | neuvedeno | 0 |
| [Yx48: event-block-bootstrap — nepotvrdené](r2-20261107-204823z-yx48-event-block-bootstrap/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx49: queue-reactive-generator — nepotvrdené](r2-20261107-204823z-yx49-queue-reactive-generator/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx5: forecast-scale — nepotvrdené](r2-20261107-204823z-yx5-forecast-scale/README.md) | [Hotovo](../research/yx_20261107/queue.json) | [Hotovo](../research/yx_20261107/surface.json) | [Hotovo](../research/yx_20261107/surface.json) | [Začleněno](../research/yx_20261107/CHECKPOINT.md) | LufyCZ · gpt-6-astra · xhigh | 8 |
| [Yx50: directional-stresses — nepotvrdené](r2-20261107-204823z-yx50-directional-stresses/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx51: liquidity-stresses — nepotvrdené](r2-20261107-204823z-yx51-liquidity-stresses/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx52: regime-transitions — nepotvrdené](r2-20261107-204823z-yx52-regime-transitions/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx53: generator-fidelity — nepotvrdené](r2-20261107-204823z-yx53-generator-fidelity/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx54: synthetic-ranking — nepotvrdené](r2-20261107-204823z-yx54-synthetic-ranking/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx55: synthetic-training — nepotvrdené](r2-20261107-204823z-yx55-synthetic-training/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx56: synthetic-confirmation — nepotvrdené](r2-20261107-204823z-yx56-synthetic-confirmation/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx57: reactive-agents — nepotvrdené](r2-20261107-204823z-yx57-reactive-agents/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx58: synthetic-verdict — nepotvrdené](r2-20261107-204823z-yx58-synthetic-verdict/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx59: method-ranking — nepotvrdené](r2-20261107-204823z-yx59-method-ranking/README.md) | [Běží](../research/yx_20261107/ranking.json) | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx6: execution-stress — nepotvrdené](r2-20261107-204823z-yx6-execution-stress/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx60: composition — nepotvrdené](r2-20261107-204823z-yx60-composition/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx61: frozen-artifact — nepotvrdené](r2-20261107-204823z-yx61-frozen-artifact/README.md) | Čeká | Čeká | Čeká | Čeká | neuvedeno | 0 |
| [Yx7: vol-hurdle — nepotvrdené](r2-20261107-204823z-yx7-vol-hurdle/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx7-vol-hurdle/README.md) | [Hotovo](r2-20261107-204823z-yx7-vol-hurdle/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 12 |
| [Yx8: forecast-hurdle — nepotvrdené](r2-20261107-204823z-yx8-forecast-hurdle/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx8-forecast-hurdle/README.md) | [Hotovo](r2-20261107-204823z-yx8-forecast-hurdle/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 6 |
| [Yx9: hybrid-hurdle — nepotvrdené](r2-20261107-204823z-yx9-hybrid-hurdle/README.md) | [Hotovo](../research/yx_20261107/tranche2-queue.json) | [Hotovo](r2-20261107-204823z-yx9-hybrid-hurdle/README.md) | [Hotovo](r2-20261107-204823z-yx9-hybrid-hurdle/README.md) | [Začleněno](../research/yx_20261107/tranche2-ranking.json) | LufyCZ · gpt-6-astra · xhigh | 12 |
| [Causal price-channel breaks with explicit short inventory](r2-20261107-205000z-channel-break-short/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padi142 · gpt-6.1-sol · high | 175 |
| [Online fill-feedback quote edges above the volatility-gated baseline](r2-20261107-205000z-fill-feedback/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padi142 · gpt-6.1-sol · high | 98 |
| [forecast škála a expert gate, bez zmeny politiky](r2-20261107-205019z-zx4-forecast-scale/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 4 |
| [Insert-price fair value maker-taker with jump protection](r2-20261107-205200z-insert-fair-jump-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Round 2 PnL maximization](r2-20261107-210000z-pnl-max/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 78 |
| [Shock recovery hysteresis](r2-20261107-210000z-shock-recovery/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Round 2 full-tape IOC hindsight optimizer](r2-20261107-210700z-oracle-ioc/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Pre-jump thin-book side gate on HB5-R2vol](r2-20261107-210700z-prejump-thin-book/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [complete causal HB8 fit adapter](r2-20261107-210707z-zx5-hb8-fit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 0 |
| [R2: vyplatí se splity, nebo ladění na celé pásce?](r2-20261107-211000z-split-value/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · medium | 1 |
| [Spread-compensated volatility gate](r2-20261107-211000z-spread-vol-gate/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [complete Round2 HB8 prefix refit](r2-20261107-211218z-zx6-hb8-refit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 3 |
| [Sweep-continuation quote withdrawal above the volatility gate](r2-20261107-211300z-sweep-continuation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padi142 · claude-opus-5-5 · high | 56 |
| [Předstih varování před skokem](r2-20261107-211500z-jump-risk/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · xhigh | 3 |
| [Stack the winning mechanisms on the volatility-gated HB5](r2-20261107-211500z-mechanism-stack/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [separate regular and volatile strategy states](r2-20261107-211600z-regime-switch/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 7 |
| [bounded-preserving flow scale EWMA](r2-20261107-211854z-zx7-flow-ewma/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 3 |
| [target 1.3 million](r2-20261107-212100z-oracle-impact/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Economic ablation of thin-book protection](r2-20261107-212100z-thin-book-pnl/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Causal MBO insert-price innovation and cancel-cascade guard on volatility-gated HB5](r2-20261107-212200z-mbo-event-flow/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [R2: audit výsledků, srovnatelnosti a priorit](r2-20261107-212200z-results-audit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6-astra · high | 0 |
| [Pause a side after an adverse own passive fill](r2-20261107-212500z-fill-pause/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Insert-fair maker-taker (SLIP1.5), local re-measurement](r2-20261107-212730z-insert-fair-slip15-remeasure/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh; Padi142 · claude-sonnet-5-5 · high | 2 |
| [winsorized fit target on original HB8 features](r2-20261107-212912z-zx8-winsor-target/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 4 |
| [Gradual re-entry after the volatility gate releases](r2-20261107-213000z-gate-ramp/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Calm-regime take-profit exits for the insert-fair maker-taker](r2-20261107-213000z-ifj-calm-take-profit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padi142 · claude-opus-5-5 · high | 27 |
| [Forecast-conditioned inventory reload, latency-aligned MBO forecast, and execution refinements on InsertFairMM](r2-20261107-213100z-ifj-reload-and-mbo-v2/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Forecast-conditioned thin-book withdrawal](r2-20261107-213100z-thin-forecast/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [B: Causal realized-edge calibration](r2-20261107-213200z-ifj-online-margin/README.md) | [Hotovo](r2-20261107-213200z-ifj-online-margin/IMPLEMENTATION.md) | [Hotovo](../research/ifj_astra_20261107/RESULTS.md) | [Hotovo](r2-20261107-213200z-ifj-online-margin/WAVE2.md) | [Začleněno](../research/ifj_astra_20261107/README.md) | Dominik Huml · gpt-6-astra · high | 0 |
| [A: Depth-priced reachable IOC edge](r2-20261107-213200z-ifj-reachable-edge/README.md) | [Hotovo](r2-20261107-213200z-ifj-reachable-edge/IMPLEMENTATION.md) | [Hotovo](../research/ifj_astra_20261107/RESULTS.md) | [Hotovo](r2-20261107-213200z-ifj-reachable-edge/RESULTS.md) | [Začleněno](../research/ifj_astra_20261107/README.md) | Dominik Huml · gpt-6-astra · high | 0 |
| [C: Signal-conditioned IOC timing](r2-20261107-213200z-ifj-signal-timing/README.md) | [Hotovo](r2-20261107-213200z-ifj-signal-timing/IMPLEMENTATION.md) | [Hotovo](../research/ifj_astra_20261107/RESULTS.md) | [Hotovo](r2-20261107-213200z-ifj-signal-timing/RESULTS.md) | [Začleněno](../research/ifj_astra_20261107/README.md) | Dominik Huml · gpt-6-astra · high | 0 |
| [Trade-intensity gate as a leading stress indicator](r2-20261107-213500z-intensity-gate/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Top-of-book liquidity thinning as a leading jump indicator](r2-20261107-213500z-liquidity-thinning/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Podmíněné ponechání vlastní FIFO fronty](r2-20261107-214000z-ifj-fifo/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · xhigh | 0 |
| [Huber loss for the existing expert gate](r2-20261107-214320z-zx9-huber-gate/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 2 |
| [Two-tier volatility gate (reduce-only, then pull-all)](r2-20261107-214500z-gate-tiers/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Expanding per-fold refit of the insert-fair forecast](r2-20261107-214500z-ifj-expanding-refit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [IFJ causal prefix-fit adapter (bounded infrastructure)](r2-20261107-214500z-ifj-prefix-fit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Online fill-toxicity model gating passive quotes on IFJ](r2-20261107-215000z-ifj-fill-toxicity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Forecast-confidence scaling of skew and takes on IFJ](r2-20261107-215000z-ifj-forecast-confidence/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Volatility-regime-conditioned quoting and take parameters on IFJ](r2-20261107-215000z-ifj-regime-params/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Forecast-scaled IOC take sizing and passive take exits on IFJ](r2-20261107-215000z-ifj-take-sizing/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [6701: IFJm6701: Forecast-target inventory skew, with optional IOC reserve](r2-20261107-215000z-ifjm6701-inventory/README.md) | [Hotovo](../research/ifjm67xx_20261107/checks.json) | [Hotovo](../research/ifjm67xx_20261107/summary.json) | [Hotovo](../research/ifjm67xx_20261107/README.md) | [Začleněno](r2-20261107-215000z-ifjm6701-inventory/final/IFJm6701.py) | olexamatej · gpt-6.1-sol · medium | 3 |
| [6702: IFJm6702: Side-specific adverse-selection shield](r2-20261107-215000z-ifjm6702-toxicity/README.md) | [Hotovo](../research/ifjm67xx_20261107/checks.json) | [Hotovo](../research/ifjm67xx_20261107/summary.json) | [Hotovo](../research/ifjm67xx_20261107/README.md) | [Začleněno](r2-20261107-215000z-ifjm6702-toxicity/final/IFJm6702.py) | olexamatej · gpt-6.1-sol · medium | 1 |
| [6703: IFJm6703: Multi-horizon insert momentum and reversal filter](r2-20261107-215000z-ifjm6703-momentum/README.md) | [Hotovo](../research/ifjm67xx_20261107/checks.json) | [Hotovo](../research/ifjm67xx_20261107/summary.json) | [Hotovo](../research/ifjm67xx_20261107/README.md) | [Začleněno](r2-20261107-215000z-ifjm6703-momentum/final/IFJm6703.py) | olexamatej · gpt-6.1-sol · medium | 1 |
| [saturate passive forecast shift only](r2-20261107-215627z-zx10-passive-saturation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 2 |
| [seven online tail-calibration buckets](r2-20261107-220727z-zx11-tail-buckets/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6-astra · xhigh | 2 |
| [IFJ jumpk2 with FAIR_K 0.7, local re-measurement and full tape](r2-20261107-220800z-ifj-jumpk2-fk07-remeasure/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · unknown; LufyCZ · claude-opus-5-5 · xhigh; Padi142 · claude-sonnet-5-5 · high | 1 |
| [IFJ jump-k2 + FAIR_K 0.7 + gated-take forecast confidence](r2-20261107-221000z-ifj-stack/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-opus-5-5 · high | 5 |
| [New information sources for the insert-fair forecast](r2-20261107-221200z-ifj-info-sources/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [causal drift surcharge on countertrend takes](r2-20261107-221349z-zx12-cascade-hurdle/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [R2: původ a život insertové informace](r2-20261107-222100z-insert-information/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Full-tape replay of the runner top 100](r2-20261107-222600z-leaderboard-top100/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high; Padias · claude-opus-5-5 · high; Padias · cerit/qwen3.8-flash-next · medium; Padias · metacentrum/nvidia/Qwen3.8-Flash-Next-NVFP4 · medium | 103 |
| [Bayesian optimisation of volatility gate and thin-book pull on the IFJ stack](r2-20261107-223000z-bo-gate/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Bayesian optimisation of joint search over the most influential constants of all groups on the IFJ stack](r2-20261107-223000z-bo-joint/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Bayesian optimisation of jump-onset (IMPJ) takes on the IFJ stack](r2-20261107-223000z-bo-jump/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Bayesian optimisation of passive quoting on the IFJ stack](r2-20261107-223000z-bo-quoting/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Bayesian optimisation of IOC takes and gated-take confidence on the IFJ stack](r2-20261107-223000z-bo-takes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [R2: zbývající cenový pohyb vůči insertové kotvě](r2-20261107-223000z-insert-anchor/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Four latest leading IFJ policies: full-history refit](r2-20261107-225000z-top-four-full-refit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Agresivní LIMIT se zbytkem v knize](r2-20261107-225200z-niche-aggressor-residual/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Marginální hodnota IOC a inventáře](r2-20261107-225200z-niche-inventory-value/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Inverzní model rozdělení cen objednávek](r2-20261107-225200z-niche-latent-placement/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Opakující se hodiny obnovy kotací](r2-20261107-225200z-niche-refresh-clock/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Absorpce, vyčerpání a doplnění cenové hladiny](r2-20261107-225200z-niche-reload-hysteresis/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Nesoučasná aktualizace bid a ask](r2-20261107-225200z-niche-side-leader/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [R2: Hidden Markov Model a deset ablací režimové kalibrace](r2-20261107-225600z-hmm-regimes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · xhigh | 13 |
| [r2-20261107-230000z-gauntlet-ablations](r2-20261107-230000z-gauntlet-ablations/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6-astra · high | 5 |
| [r2-20261107-230000z-gauntlet-compliance](r2-20261107-230000z-gauntlet-compliance/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r2-20261107-230000z-gauntlet-execution](r2-20261107-230000z-gauntlet-execution/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6-astra · high | 2 |
| [r2-20261107-230000z-gauntlet-forecast](r2-20261107-230000z-gauntlet-forecast/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6-astra · high | 3 |
| [r2-20261107-230000z-gauntlet-inventory](r2-20261107-230000z-gauntlet-inventory/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6-astra · high | 3 |
| [r2-20261107-230000z-gauntlet-regimes](r2-20261107-230000z-gauntlet-regimes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6-astra · high | 3 |
| [r2-20261107-230400z-hb25-gauntlet-ablations](r2-20261107-230400z-hb25-gauntlet-ablations/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r2-20261107-230400z-hb25-gauntlet-compliance](r2-20261107-230400z-hb25-gauntlet-compliance/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r2-20261107-230400z-hb25-gauntlet-execution](r2-20261107-230400z-hb25-gauntlet-execution/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r2-20261107-230400z-hb25-gauntlet-forecast](r2-20261107-230400z-hb25-gauntlet-forecast/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r2-20261107-230400z-hb25-gauntlet-inventory](r2-20261107-230400z-hb25-gauntlet-inventory/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [r2-20261107-230400z-hb25-gauntlet-regimes](r2-20261107-230400z-hb25-gauntlet-regimes/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Krátký repricing burst a nové opening kotace](r2-20261107-230500z-burst-quote-pause/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · xhigh | 4 |
| [r2-20261107-231500z-hb25-prefix-economics](r2-20261107-231500z-hb25-prefix-economics/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · gpt-6.1-sol · high | 4 |
| [Public leader mechanism scouting](r2-20261107-235600z-delfini-scouting/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Round 2 leaders on Round 3 train](r3-20261108-001100z-top-three/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 3 |
| [ID-gap jump alarm on joint6](r3-20261108-001500z-id-gap-jump/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 12 |
| [hidden-insert jump guard on joint6](r3-20261108-001600z-jump-guard/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Does an explicit pressure lifecycle improve decisions?](r3-20261108-003623z-pressure-lifecycle/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · xhigh | 7 |
| [Short-history bot trade predictor](r3-20261108-004800z-trade-history/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · gpt-6.1-sol · high | 4 |
| [joint6 + hidden-insert quote guard (d2), frozen and placebo-tested](r3-20261108-005100z-gap-pull/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | LufyCZ · claude-opus-5-5 · xhigh | 4 |
| [r3-20261108-005800z-r2regime-transfer](r3-20261108-005800z-r2regime-transfer/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Dominik Huml · claude-opus-5-5 · high; LufyCZ · gpt-6.1-sol · high | 10 |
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
| [learn opening IOC quality](r3-20261108-020000z-opening-ioc-quality/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | neuvedeno | 0 |
| [Round 2 regime-switch IFJ na Round 3](r3-20261108-020000z-regime-ifj-joint6-transfer/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | Padias · claude-sonnet-5-5 · high | 1 |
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

Nejdřív si přečti související reporty, [pravidla práce s experimenty](../skills/market-experiment/SKILL.md) a [návod ke spouštění](WORKFLOW.cs.md). Pravidla soutěže jsou v [CORE_KNOWLEDGE.md](../CORE_KNOWLEDGE.md).

1. Zapiš, co očekáváš, proč by to mělo fungovat a s čím výsledek porovnáš. Zaregistruj report na `main` před měřením.
2. Pro kód založ vlastní větev `experiments/<id>`. Pokud navazuješ na starší pokus, uveď ho v reportu a převezmi potřebný kód z aktuálního `main`.
3. Spusť kandidáta i srovnávací strategii na stejných datech a se stejným nastavením. Nové běhy vytvářej přes `experiment.py` podle návodu.
4. Do reportu napiš skutečné výsledky, jejich omezení a rozhodnutí. Zaznamenej i neúspěch nebo chybu při spuštění.
5. Dokončenou větev sluč přes `--no-ff`. Zachovej původní commity. Kód pokusu zůstává v `experiments/`; prokázaný přínos lze převést také do `strategies/`.

Stav práce se upravuje pouze v existující evidenci kampaně, výsledky ukládá runner. Po změně spusť `python experiment.py catalog --write`. Příkaz obnoví přehled i stavové části reportů. `python experiment.py catalog --check` v CI odmítne neaktuální výstup. Závěr výzkumu a rozhodnutí `pending`, `promote` nebo `archive` vysvětli v reportu. U `promote` vždy uveď data, časové okno a srovnávací strategii. Výsledek na jednom úseku není obecný důkaz ziskovosti.

## Kde najít kód a výsledky

- `experiments/<id>/README.md` obsahuje popis pokusu, závěry a odkazy na běhy.
- `datasets/`, `hypotheses/`, `configs/` a `runs/<run-id>/` uvnitř `experiments/` obsahují neměnné záznamy runneru. Report na ně odkazuje, nekopíruje je do dalšího seznamu.
- `request.json` uchovává zadání běhu a odkazy na uložené zdroje v `source/`. `outcome.json` obsahuje výsledek nebo chybu, dobu běhu a návratový kód. Runner kopíruje také původní `result.json` a `metadata.json`.
- Starší ruční běhy mají pod reportem `runs/<run-id>/` se strategií, příkazem, údaji o původu a výstupy. Tento formát zůstává podporovaný, ale nevytvářej ho navíc k automatickému záznamu.
- Velké logy patří do lokálního `logs/<id>/<run-id>/`, vstupní data do `data/`. Git je ignoruje.

Pro zopakování běhu musí být dohledatelné přesné znění příkazu, spuštěný kód a jeho SHA-256, původ a SHA-256 dat, časové okno, commit, parametry simulátoru, verze prostředí, čas spuštění, délka běhu a návratový kód. Samotné `metadata.json` tyto údaje všechny neobsahuje. U ručního běhu je doplň do `provenance.md`.

Ulož všechny zkoušené varianty, nejen nejlepší výsledek. Přilož průběh zisku nebo diagnostiku, pokud o ně opíráš závěr. Pokud vstup není dostupný, uveď, kde ho získat a co bez něj nejde zopakovat. Nové běhy a komentáře přidávej jako nové záznamy; původní výsledky nepřepisuj.

Spuštěný pokus má report na `main`, ale kód může být zatím jen na jeho větvi. Odkaz na GitHubu začne fungovat po jejím odeslání. Lokálně lze kód přečíst takto:

```bash
git show experiments/<id>:experiments/<id>/strategy.py
```

Uloženou verzi staršího ručního běhu lze znovu spustit například takto. Nahraď zástupné cesty skutečnými:

```bash
uv run exchange-simulator --strategy experiments/<id>/runs/<run-id>/strategy.py --backtest /absolute/path/to/round.csv --log-dir logs/<id>/retest-01 --public-depth 20 --no-logs
```

Nový výsledek patří do nového běhu nebo navazujícího experimentu. Strategie určená k odevzdání musí být samostatný soubor a nesmí při běhu importovat archiv experimentů.

## Starší podklady

- [Kontrola runneru na nulové strategii](r0-20261107-112900z-tracker-smoke/README.md): 2 000 000 událostí, nulový výsledek na tehdejších blocích. Dokončeno a archivováno.
- [Audit původních syntetických dat](../research/sample_audit_20261107/REPORT.cs.md).
- [Opětovná kontrola nahrazeného datasetu](../research/data_recheck_20261107/REPORT.cs.md).

Tyto podklady vznikly před současnou sérií experimentů. Nejde o dodatečně zaregistrované pokusy Round 1.
