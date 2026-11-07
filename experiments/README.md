# Experimenty a výsledky

Tady najdeš, co jsme zkoušeli, co vyšlo a co zatím čeká na měření. Každý pokus má vlastní report s postupem, kódem a výsledky.

## Jak číst výsledky

Aktuální stav práce a všechny uložené běhy jsou v generovaném přehledu níže a na začátku jednotlivých reportů. Čísla pocházejí přímo z runneru, stav práce z existující evidence kampaně. Přehled nevybírá vítěze a nečte výsledky testovací rezervy.

Před srovnáváním použij `experiment.py compare`: různé limity pozice, velikosti objednávek nebo podmínky běhu mohou vysvětlit rozdíl v zisku. Úspěšné testy kódu nejsou důkazem ziskovosti. Výsledek na trénovacích datech není ověření na nových datech.

## Která data smíme použít

Round 1 má pevně rozdělená data:

| Část | Čas v záznamu | Použití |
| --- | --- | --- |
| Trénovací | od začátku do 7 200 s | Vývoj a ladění |
| Ověřovací | 7 200 až 9 600 s | Ověření vybrané varianty podle pravidel |
| Testovací | od 9 600 s | Rezervováno pro závěrečné vyhodnocení |

Dokud je test uzavřený, nespouštěj cenovou analýzu ani strategii přes celý soubor. Podrobnosti jsou v [pravidlech rozdělení dat](ROUND1_SPLITS.cs.md) a [manifestu aktuálního datasetu](datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Starší dataset `dd4e00…` sloužil k vývoji a není to Round 1.

[Dosavadní přehled trhu a kontrola rozdělení 120/40/40 minut](r1-20261107-122600z-overview-splits/README.md) doporučují rozdělení ponechat. Analýza neotevřela rezervované části dat.

**Upozornění na otevřenou rezervu:** pokus [queue-mm](r1-20261107-130600z-queue-mm/README.md) vznikl mimo tento workflow. Spustil své varianty, původní i současný `InventoryMarketMaker` a no-trade na ověřovací i testovací části Round 1 a čtyřikrát přes celý soubor (12:31–13:00 UTC, mimo runner). Pro tyto strategie test už není neviděný. Podrobný seznam běhů je v reportu.

<!-- experiment-catalog:begin -->
## Přehled experimentů

Generováno z evidence kampaní a uložených běhů. Odkaz na report obsahuje všechny dostupné vývojové běhy a jejich výsledky.

| Report | Příprava | Měření | Vyhodnocení | Začlenění | Běhy runneru |
| --- | --- | --- | --- | --- | ---: |
| [průchod evidencí bez obchodování](r0-20261107-112900z-tracker-smoke/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 3 |
| [D01: Původ a identita dat](r1-20261107-121500z-d01/README.md) | [Hotovo](ROUND1_SPLITS.cs.md) | [Hotovo](ROUND1_SPLITS.cs.md) | [Hotovo](ROUND1_SPLITS.cs.md) | [Začleněno](ROUND1_SPLITS.cs.md) | 0 |
| [D02: Rekonstrukce knihy a bilance objemu](r1-20261107-121500z-d02/README.md) | [Hotovo](r1-20261107-121500z-d02/handoff.json) | [Hotovo](r1-20261107-121500z-d02/summary.json) | [Hotovo](r1-20261107-121500z-d02/summary.json) | [Začleněno](r1-20261107-121500z-d02/summary.json) | 0 |
| [D03: Časování událostí](r1-20261107-121500z-d03/README.md) | [Hotovo](r1-20261107-121500z-d03/handoff.json) | [Hotovo](r1-20261107-121500z-d03/results.measure.json) | [Hotovo](r1-20261107-121500z-d03/results.measure.json) | [Začleněno](r1-20261107-121500z-d03/results.measure.json) | 0 |
| [D04: Vkládání, rušení a okamžité příkazy](r1-20261107-121500z-d04/README.md) | [Hotovo](r1-20261107-121500z-d04/handoff.json) | Čeká | Čeká | Čeká | 0 |
| [D05: Rozpětí cen, hloubka knihy a pořadí objednávek](r1-20261107-121500z-d05/README.md) | [Hotovo](r1-20261107-121500z-d05/handoff.json) | [Hotovo](r1-20261107-121500z-d05/results.measure.json) | [Hotovo](r1-20261107-121500z-d05/results.measure.json) | [Začleněno](r1-20261107-121500z-d05/results.measure.json) | 0 |
| [D06: Volatilita a chování trhu](r1-20261107-121500z-d06/README.md) | [Hotovo](r1-20261107-121500z-d06/handoff.json) | [Hotovo](r1-20261107-121500z-d06/train-analysis.json) | [Hotovo](r1-20261107-121500z-d06/train-analysis.json) | [Začleněno](r1-20261107-121500z-d06/train-analysis.json) | 0 |
| [D07: Změna ceny po události](r1-20261107-121500z-d07/README.md) | [Hotovo](r1-20261107-121500z-d07/handoff.json) | Čeká | Čeká | Čeká | 0 |
| [D08: Správa objednávek](r1-20261107-121500z-d08/README.md) | [Hotovo](r1-20261107-121500z-d08/handoff.json) | [Hotovo](r1-20261107-121500z-d08/verification.json) | [Hotovo](r1-20261107-121500z-d08/verification.json) | [Začleněno](r1-20261107-121500z-d08/verification.json) | 0 |
| [R25: Vliv zpoždění příkazů](r1-20261107-121500z-r25/README.md) | Čeká | Čeká | Čeká | Čeká | 0 |
| [R26: Obnovování objednávek a pořadí ve frontě](r1-20261107-121500z-r26/README.md) | Běží | Čeká | Čeká | Čeká | 0 |
| [R27: Velikost objednávek](r1-20261107-121500z-r27/README.md) | [Hotovo](configs/r1-20261107-121500z-r27-C001.json) | Čeká na převzetí důkazu | Čeká | Čeká | 0 |
| [R28: Limit otevřené pozice](r1-20261107-121500z-r28/README.md) | [Hotovo](configs/r1-20261107-121500z-r28-C001.json) | Čeká na převzetí důkazu | Čeká | Čeká | 0 |
| [R29: Odolnost výsledku vůči nákladům](r1-20261107-121500z-r29/README.md) | [Hotovo](r1-20261107-121500z-r29/handoff.json) | Běží | Čeká | Čeká | 0 |
| [R30: Stabilita výsledku v čase](r1-20261107-121500z-r30/README.md) | [Hotovo](r1-20261107-121500z-r30/handoff.json) | Běží | Čeká | Čeká | 0 |
| [R31: Srovnání s náhodným filtrem](r1-20261107-121500z-r31/README.md) | [Hotovo](r1-20261107-121500z-r31/handoff.prepare.json) | Čeká | Čeká | Čeká | 0 |
| [R32: Přínos jednotlivých částí strategie](r1-20261107-121500z-r32/README.md) | Čeká | Čeká | Čeká | Čeká | 0 |
| [S09: Poměr objemů na nejlepších cenách](r1-20261107-121500z-s09/README.md) | [Hotovo](r1-20261107-121500z-s09/handoff.json) | [Hotovo](r1-20261107-121500z-s09/analysis-result.json) | [Hotovo](r1-20261107-121500z-s09/analysis-result.json) | [Začleněno](r1-20261107-121500z-s09/analysis-result.json) | 0 |
| [S10: Poměr objemů na více cenách](r1-20261107-121500z-s10/README.md) | [Hotovo](r1-20261107-121500z-s10/handoff.json) | Čeká | Čeká | Čeká | 0 |
| [S11: Změny nabídky a poptávky v knize (OFI)](r1-20261107-121500z-s11/README.md) | [Hotovo](r1-20261107-121500z-s11/handoff.json) | [Hotovo](r1-20261107-121500z-s11/analysis-d02-train-v1.json) | [Hotovo](r1-20261107-121500z-s11/analysis-d02-train-v1.json) | [Začleněno](r1-20261107-121500z-s11/analysis-d02-train-v1.json) | 0 |
| [S12: Objem nákupů a prodejů beroucích likviditu](r1-20261107-121500z-s12/README.md) | [Hotovo](r1-20261107-121500z-s12/handoff.json) | Čeká | Čeká | Čeká | 0 |
| [S13: Pokračování cenového pohybu](r1-20261107-121500z-s13/README.md) | [Hotovo](r1-20261107-121500z-s13/handoff.json) | Běží | Čeká | Čeká | 0 |
| [S14: Návrat ceny k průměru](r1-20261107-121500z-s14/README.md) | [Hotovo](r1-20261107-121500z-s14/handoff.json) | Čeká | Čeká | Čeká | 0 |
| [S15: Úbytek likvidity](r1-20261107-121500z-s15/README.md) | [Hotovo](r1-20261107-121500z-s15/handoff.json) | Čeká | Čeká | Čeká | 0 |
| [S16: Závislost signálu na chování trhu](r1-20261107-121500z-s16/README.md) | [Hotovo](r1-20261107-121500z-s16/handoff.json) | Čeká | Čeká | Čeká | 0 |
| [T17: Strategie bez obchodů](r1-20261107-121500z-t17/README.md) | [Hotovo](r1-20261107-121500z-t17/handoff.json) | [Hotovo](runs/20261107T122828140921Z-bffc725b80ee/outcome.json) | [Hotovo](runs/20261107T122828140921Z-bffc725b80ee/outcome.json) | [Začleněno](runs/20261107T122828140921Z-bffc725b80ee/outcome.json) | 1 |
| [T18: Základní pasivní kotování](r1-20261107-121500z-t18/README.md) | [Hotovo](r1-20261107-121500z-t18/handoff.adapter.json) | [Hotovo](runs/20261107T123924222920Z-86e76db35419/outcome.json) | [Hotovo](r1-20261107-121500z-t18/coordinator-verification.json) | [Začleněno](r1-20261107-121500z-t18/coordinator-verification.json) | 1 |
| [T19: Kotování dál od nejlepší ceny](r1-20261107-121500z-t19/README.md) | [Hotovo](configs/r1-20261107-121500z-t19-C001.json) | [Hotovo](runs/20261107T125725154616Z-aa3dbd14595a/outcome.json) | Čeká | Čeká | 1 |
| [T20: Posun kotací podle otevřené pozice](r1-20261107-121500z-t20/README.md) | [Hotovo](r1-20261107-121500z-t20/handoff.prepare.json) | [Hotovo](runs/20261107T125519628183Z-ea8aed8cea8e/outcome.json) | Čeká | Čeká | 1 |
| [T21: Filtrování kotací podle poměru objemů](r1-20261107-121500z-t21/README.md) | [Hotovo](r1-20261107-121500z-t21/handoff.prepare.json) | [Hotovo](runs/20261107T125520781258Z-7582baa6c91c/outcome.json) | Čeká | Čeká | 1 |
| [T22: Filtrování kotací podle OFI](r1-20261107-121500z-t22/README.md) | [Hotovo](r1-20261107-121500z-t22/handoff.prepare.json) | [Hotovo](runs/20261107T125627781749Z-74ceb63b207e/outcome.json) | Čeká | Čeká | 1 |
| [T23: Obchodování ve směru cenového pohybu](r1-20261107-121500z-t23/README.md) | [Hotovo](r1-20261107-121500z-t23/handoff.adapter.json) | Čeká | Čeká | Čeká | 0 |
| [T24: Obchodování na návrat ceny](r1-20261107-121500z-t24/README.md) | [Hotovo](r1-20261107-121500z-t24/handoff.adapter.json) | Čeká | Čeká | Čeká | 0 |
| [Round 1: přehled train a posouzení splitů](r1-20261107-122600z-overview-splits/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 0 |
| [Audit týmového InventoryMarketMaker na Round 1 train](r1-20261107-123100z-inventory-mm-audit/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 6 |
| [market maker using the full inventory budget](r1-20261107-123500z-mm-capacity/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 3 |
| [Market making s predikcí ceny a kombinace](r1-20261107-125300z-alpha-mm-combos/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 15 |
| [Kauzální ridge predikce mid z L1/L3 knihy a toku](r1-20261107-125300z-ridge-mid-signal/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 0 |
| [R30M: skutečné fill markouty z replay logů](r1-20261107-125500z-r30m/README.md) | Čeká | Čeká | Čeká | Čeká | 0 |
| [Certified maximum-PnL interval](r1-20261107-125829z-certified-pnl/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 0 |
| [Legacy market maker versus current replenishment on Round 1 train](r1-20261107-125907z-legacy-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 0 |
| [Market maker využívající celé pásmo pozice a pořadí ve frontě](r1-20261107-130600z-queue-mm/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 0 |
| [Přínos zlepšení ceny o tick u InventoryMarketMaker](r1-20261107-131000z-improve-ablation/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 1 |
| [Ověření C001 a A2 na validation](r1-20261107-131000z-maker-validation-pair/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 0 |
| [Stažení ohrožené strany zmenšením objednávky místo zrušení](r1-20261107-131000z-modify-shrink-pull/README.md) | Mimo kampaň | Viz report | Viz report | Viz report | 4 |
<!-- experiment-catalog:end -->

## Strategie v repozitáři

| Kód | Co dělá | Co je ověřené |
| --- | --- | --- |
| [TemplateStrategy](../strategies/template_strategy.py) | Neposílá objednávky. Slouží jako srovnání s nulovým obchodováním. | [Kontrola infrastruktury](r0-20261107-112900z-tracker-smoke/README.md): na třech tehdejších blocích byly hotovost, pozice, zisk, pokuty a počet vyplněných objednávek nulové. Jde o starší dataset. |
| [TrendFollowerStrategy](../strategies/trend_follower.py) | Posílá okamžité jednolotové příkazy podle směru toku obchodů a střídá strany. | Má známou chybu: po `CANCELED` nebo `REJECTED` neuvolní příznak čekající objednávky. V archivu nemá uložené měření. [Podrobnosti](../CORE_KNOWLEDGE.md). |
| [InventoryMarketMaker](../strategies/inventory_market_maker.py) | Kotuje na nejlepších cenách. Při rozpětí alespoň 3 ticků nabídne o tick lepší cenu. Hlídá pozici ±100 včetně čekajících příkazů. | [Audit na trénovacích datech Round 1](r1-20261107-123100z-inventory-mm-audit/README.md): zisk +245 851 proti nulové strategii, bez pokut. [Ověření přes runner](r1-20261107-131000z-maker-validation-pair/README.md): validation **88 384**, bez pokut; varianta se stažením strany podle predikce 88 123, proto zůstává tato jednodušší verze. Test byl spuštěn jen mimo runner v pokusu queue-mm (viz upozornění výše). [Bez zlepšení ceny o tick](r1-20261107-131000z-improve-ablation/README.md) o 0,78 % méně. Původní týmová verze: LufyCZ, `d8f7e02`. |

Samotné umístění v `strategies/` neznamená prokázaný přínos. Při přidání strategie doplň odkaz na experiment a měření.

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

## Prevzaté plány 01–12 a historické pokusy

Pôvodné registrácie, hotové implementácie a technická evidencia zostávajú oddelené. Ekonomické výsledky sú v jednotlivých reportoch.

| Report | Metóda / parent | Vetva / kód | Stav | Dôkazy | Promotion |
| --- | --- | --- | --- | --- | --- |
| [r1-20261107-122133z-executable-hindsight](r1-20261107-122133z-executable-hindsight/README.md) | Engine-replayed one-second hindsight IOC policy; parent: static bound; baseline: no trading | `experiments/r1-20261107-122133z-executable-hindsight` | completed / archive | **285,229** feasible PnL; 195,374 lots; flat ending; zero penalty; [code](../hindsight_pnl.py); exact maximum unresolved | — |
| [r1-20261107-121554z-pnl-bound](r1-20261107-121554z-pnl-bound/README.md) | Offline flat-ending PnL upper bound; parent: none; baseline: no trading | `experiments/r1-20261107-121554z-pnl-bound` | completed / archive | Flat-ending upper bound **1,543,548,883**; [code](../pnl_upper_bound.py), [result](r1-20261107-121554z-pnl-bound/result.json); not an attainable simulator optimum | — |
| [r0-20261107-112900z-tracker-smoke](r0-20261107-112900z-tracker-smoke/README.md) | Nulová strategie; baseline: starter TemplateStrategy | `experiments/r0-20261107-112900z-tracker-smoke`; [kód](r0-20261107-112900z-tracker-smoke/strategy.py) | completed / archive | Train/validation/check: účet 0, 2 000 000 eventů; run důkazy v reportu; bez unseen tvrzení | — |
| [r0-20261107-121533z-linear-l1-alpha](r0-20261107-121533z-linear-l1-alpha/README.md) | 09: L1 ridge implementation; parent/baseline: report | `experiments/r0-20261107-121533z-linear-l1-alpha` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-mlofi-increment](r0-20261107-121533z-mlofi-increment/README.md) | 09: explicit multi-level feature implementation; parent/baseline: report | `experiments/r0-20261107-121533z-mlofi-increment` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-qas-inventory-price](r0-20261107-121533z-qas-inventory-price/README.md) | 10: QAS inventory price skew implementation; parent/baseline: report | `experiments/r0-20261107-121533z-qas-inventory-price` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-qas-alpha-price](r0-20261107-121533z-qas-alpha-price/README.md) | 10: QAS alpha price skew implementation; parent/baseline: report | `experiments/r0-20261107-121533z-qas-alpha-price` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-glft-correctness-audit](r0-20261107-121533z-glft-correctness-audit/README.md) | 11: GLFT correctness implementation; parent/baseline: report | `experiments/r0-20261107-121533z-glft-correctness-audit` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-121533z-glft-passive-comparison](r0-20261107-121533z-glft-passive-comparison/README.md) | 11: executable comparison tooling; parent/baseline: report | `experiments/r0-20261107-121533z-glft-passive-comparison` | planned / pending | not run; fresh-data evaluation pending | — |
| [r0-20261107-115622z-cost-gated-ioc](r0-20261107-115622z-cost-gated-ioc/README.md) | Plan08 cost-gated IOC; vlastní QI timing/cost test; baseline no-trade | `experiments/r0-20261107-115622z-cost-gated-ioc`; [kód](r0-20261107-115622z-cost-gated-ioc/strategy.py) | completed / archive | 12/12 testů; train strong-bucket alpha +0.183 vs cost 1.312 ticks, direct -1.129; gate abstain PnL 0; [evidence](r0-20261107-115622z-cost-gated-ioc/README.md) | — |
| [r0-20261107-120000z-glft-event-ofi](r0-20261107-120000z-glft-event-ofi/README.md) | Exposure-calibrated GLFT + event L1 OFI; parent AS; baseline matched OFI-off + no-trade | `experiments/r0-20261107-120000z-glft-event-ofi` | planned / pending | not run; disclosed unregistered prefix smoke only | — |
| [r0-20261107-120000z-offline-basket](r0-20261107-120000z-offline-basket/README.md) | Native canonical per-leg basket; parent synthetic prototype; baseline no-trade + residual-only hedge fit | `experiments/r0-20261107-120000z-offline-basket` | planned / pending | not run; not an official single-instrument strategy | — |
| [r0-20261107-120000z-deeplob-lite](r0-20261107-120000z-deeplob-lite/README.md) | Small spatial/temporal LOB model; parent DeepLOB/Inception; baseline no-trade + cleaned Deep MLOB | `experiments/r0-20261107-120000z-deeplob-lite` | planned / pending | not run | — |
| [r0-20261107-114338z-one-lot-passive](r0-20261107-114338z-one-lot-passive/README.md) | One-lot passive; parent/baseline: report | `experiments/r0-20261107-114338z-one-lot-passive`; [kód](r0-20261107-114338z-one-lot-passive/strategy.py) | completed / archive | 7 CLI runs + 5 tests; validation PnL 1182/1308 vs 0; sample evidence only; [report](r0-20261107-114338z-one-lot-passive/README.md) | — |
| [r0-20261107-114338z-passive-inventory-skew](r0-20261107-114338z-passive-inventory-skew/README.md) | Inventory participation skew; parent/baseline: report | `experiments/r0-20261107-114338z-passive-inventory-skew`; [kód](r0-20261107-114338z-passive-inventory-skew/strategy.py) | completed / archive | soft25; validation delta +95/0, strict criterion not met; all trials retained; [report](r0-20261107-114338z-passive-inventory-skew/README.md) | — |
| [r0-20261107-114338z-qi-withdrawal](r0-20261107-114338z-qi-withdrawal/README.md) | QI filter; parent/baseline: report | `experiments/r0-20261107-114338z-qi-withdrawal`; [kód](r0-20261107-114338z-qi-withdrawal/strategy.py) | completed / archive | 7 tests; train 1515 vs 2619, delta -1104; later validation not run after user steering; working prototype; [report](r0-20261107-114338z-qi-withdrawal/README.md) | — |
| [r0-20261107-114338z-l1-ofi](r0-20261107-114338z-l1-ofi/README.md) | Standard L1 OFI; parent/baseline: report | `experiments/r0-20261107-114338z-l1-ofi`; [kód](r0-20261107-114338z-l1-ofi/strategy.py) | completed / archive | 10 feature/interface tests; validation delta -569/-585; exact observer/CLI parity; [report](r0-20261107-114338z-l1-ofi/README.md) | — |
| [r0-20261107-114338z-market-trade-flow](r0-20261107-114338z-market-trade-flow/README.md) | Market-market signed flow; parent/baseline: report | `experiments/r0-20261107-114338z-market-trade-flow`; [kód](r0-20261107-114338z-market-trade-flow/strategy.py) | completed / archive | 10 feature/interface tests; validation delta -610/-493; exact observer/CLI parity; [report](r0-20261107-114338z-market-trade-flow/README.md) | — |
| [r0-20261107-114016z-order-lifecycle](r0-20261107-114016z-order-lifecycle/README.md) | Lifecycle kontrakt; parent: nový kód; baseline: engine + očekávané stavy | `experiments/r0-20261107-114016z-order-lifecycle`; [kód](r0-20261107-114016z-order-lifecycle/strategy.py) | completed / archive (technický kontrakt přijat) | [16/16 tests](r0-20261107-114016z-order-lifecycle/runs/contract-03/stderr.txt), nulová penalty; syntetický smoke +2 vs 0, bez ekonomického závěru | — |
| [r0-20261107-114016z-validation-harness](r0-20261107-114016z-validation-harness/README.md) | Isolated prefix validation; baseline: no-trade / manual sweep | experiments/r0-20261107-114016z-validation-harness; [runner](r0-20261107-114016z-validation-harness/harness.py) | completed / archive | [5 tests; no-trade 0; sweep −56; CLI parity](r0-20261107-114016z-validation-harness/evidence.json) | — |
| [r0-20261107-114421z-queue-persistence](r0-20261107-114421z-queue-persistence/README.md) | queue-persistence; parent: nový kód; baseline 03 dosud nezměřen | `experiments/r0-20261107-114421z-queue-persistence`; [kód](r0-20261107-114421z-queue-persistence/strategy.py) | blocked / pending (ekonomika čeká na 03) | [8/8 testů](r0-20261107-114421z-queue-persistence/runs/contracts-01/stderr.txt), syntetická ΔPnL 0, penalty 0; [report](r0-20261107-114421z-queue-persistence/README.md) | — |
| [r0-20261107-114421z-queue-conditioned-cancel](r0-20261107-114421z-queue-conditioned-cancel/README.md) | queue-conditioned-cancel; parent: nový kód; baseline 03 dosud nezměřen | `experiments/r0-20261107-114421z-queue-conditioned-cancel`; [kód](r0-20261107-114421z-queue-conditioned-cancel/strategy.py) | blocked / pending (ekonomika čeká na 03) | [11/11 testů](r0-20261107-114421z-queue-conditioned-cancel/runs/contracts-01/stderr.txt), syntetická ΔPnL 0, penalty 0; [report](r0-20261107-114421z-queue-conditioned-cancel/README.md) | — |
| [r0-20261107-115523z-inventory-participation](r0-20261107-115523z-inventory-participation/README.md) | Plan07 inventory-participation; parent lifecycle; baseline03 pending | `experiments/r0-20261107-115523z-inventory-participation`; [kód](r0-20261107-115523z-inventory-participation/strategy.py) | blocked / pending (technika ověřena, ekonomika čeká na 03) | [12/12 kontraktů](r0-20261107-115523z-inventory-participation/runs/contracts-05/stderr.txt); syntetický baseline/candidate +2/+2, Δ0, penalty0; ekonomika not run | — |
| [r0-20261107-115523z-inventory-price-skew](r0-20261107-115523z-inventory-price-skew/README.md) | Plan07 inventory-price-skew; parent lifecycle; baseline03 pending | `experiments/r0-20261107-115523z-inventory-price-skew`; [kód](r0-20261107-115523z-inventory-price-skew/strategy.py) | blocked / pending (technika ověřena, ekonomika čeká na 03) | [12/12 kontraktů](r0-20261107-115523z-inventory-price-skew/runs/contracts-05/stderr.txt); syntetický baseline/candidate +2/+2, Δ0, penalty0; ekonomika not run | — |
| [r0-20261107-115523z-size-robustness](r0-20261107-115523z-size-robustness/README.md) | Plan07 size-robustness; parent lifecycle; baseline03 pending | `experiments/r0-20261107-115523z-size-robustness`; [kód](r0-20261107-115523z-size-robustness/strategy.py) | blocked / pending (technika ověřena, ekonomika čeká na 03) | [12/12 kontraktů](r0-20261107-115523z-size-robustness/runs/contracts-05/stderr.txt); syntetický baseline/candidate +2/+2, Δ0, penalty0; ekonomika not run | — |
| [r0-20261107-115523z-risk-ioc-valve](r0-20261107-115523z-risk-ioc-valve/README.md) | Plan07 risk-ioc-valve; parent lifecycle; baseline03 pending | `experiments/r0-20261107-115523z-risk-ioc-valve`; [kód](r0-20261107-115523z-risk-ioc-valve/strategy.py) | blocked / pending (technika ověřena, ekonomika čeká na 03) | [12/12 kontraktů](r0-20261107-115523z-risk-ioc-valve/runs/contracts-05/stderr.txt); syntetický baseline/candidate +2/+2, Δ0, penalty0; ekonomika not run | — |
| [r1-20261107-121500z-d01](r1-20261107-121500z-d01/README.md) | D01: Původ a identita; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d02](r1-20261107-121500z-d02/README.md) | D02: Kniha a objemová bilance; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d03](r1-20261107-121500z-d03/README.md) | D03: Časování eventů; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d04](r1-20261107-121500z-d04/README.md) | D04: Insert cancel IOC; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d05](r1-20261107-121500z-d05/README.md) | D05: Spread depth fronta; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d06](r1-20261107-121500z-d06/README.md) | D06: Volatilita a režimy; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d07](r1-20261107-121500z-d07/README.md) | D07: Odezva na událost; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-d08](r1-20261107-121500z-d08/README.md) | D08: Správce příkazů; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s09](r1-20261107-121500z-s09/README.md) | S09: Imbalance touch; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s10](r1-20261107-121500z-s10/README.md) | S10: Imbalance více cen; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s11](r1-20261107-121500z-s11/README.md) | S11: Event OFI; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s12](r1-20261107-121500z-s12/README.md) | S12: Agresivní objem; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s13](r1-20261107-121500z-s13/README.md) | S13: Momentum; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s14](r1-20261107-121500z-s14/README.md) | S14: Návrat ceny; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s15](r1-20261107-121500z-s15/README.md) | S15: Ústup likvidity; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-s16](r1-20261107-121500z-s16/README.md) | S16: Podmínění režimem; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t17](r1-20261107-121500z-t17/README.md) | T17: No trade; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t18](r1-20261107-121500z-t18/README.md) | T18: Základní maker; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t19](r1-20261107-121500z-t19/README.md) | T19: Širší kotace; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t20](r1-20261107-121500z-t20/README.md) | T20: Inventory skew; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t21](r1-20261107-121500z-t21/README.md) | T21: Maker imbalance filtr; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t22](r1-20261107-121500z-t22/README.md) | T22: Maker OFI filtr; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t23](r1-20261107-121500z-t23/README.md) | T23: Taker momentum; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-t24](r1-20261107-121500z-t24/README.md) | T24: Taker návrat; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r25](r1-20261107-121500z-r25/README.md) | R25: Latence; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r26](r1-20261107-121500z-r26/README.md) | R26: Obnovování fronty; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r27](r1-20261107-121500z-r27/README.md) | R27: Velikost; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r28](r1-20261107-121500z-r28/README.md) | R28: Limit rizika; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r29](r1-20261107-121500z-r29/README.md) | R29: Nákladová rezerva; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r30](r1-20261107-121500z-r30/README.md) | R30: Stabilita v čase; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r31](r1-20261107-121500z-r31/README.md) | R31: Náhodný filtr; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |
| [r1-20261107-121500z-r32](r1-20261107-121500z-r32/README.md) | R32: Odebrání složek; baseline dle reportu | vlastní delegovaná větev | planned / pending | not run | — |

## Finalization 09–12 (new attempts)

| ID | Parent | State | Evidence |
| --- | --- | --- | --- |
| [r0-20261107-123500z-linear-l1-alpha](r0-20261107-123500z-linear-l1-alpha/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-mlofi-increment](r0-20261107-123500z-mlofi-increment/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-qas-inventory-price](r0-20261107-123500z-qas-inventory-price/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-qas-alpha-price](r0-20261107-123500z-qas-alpha-price/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-glft-correctness-audit](r0-20261107-123500z-glft-correctness-audit/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-glft-passive-comparison](r0-20261107-123500z-glft-passive-comparison/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
| [r0-20261107-123500z-integration-artifacts](r0-20261107-123500z-integration-artifacts/README.md) | handoff registration / 01–08 | completed / archive; functional prototype | Technical PASS; economic new-data NOT RUN; see report |
