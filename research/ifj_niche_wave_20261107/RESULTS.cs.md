# Šest Astra výzkumů a jeden přímý execution test

Všech šest pracovníků `gpt-6-astra / high` dokončilo odlišný krátký test. Parent `gpt-6.1-sol / xhigh`, Dominik Huml podle Git identity, výsledky zkontroloval a navázal přímým čtyřjobovým měřením. **Nového vítěze ani +30000PnL tato vlna nepřinesla.** Žádná strategie nebyla promoted a žádná competition submission neproběhla.

Základem byla předem zmrazená rekonstrukce181377WF, nikoli původní173027. [baseline.json](baseline.json) a [source](baseline_181377.py) mají SHA256e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e. Parent ji na runneru skutečně zopakoval: shodovalo se všech pět foldových metrik i hash všech pěti PnL křivek s původním jobem181377. Zdrojová byte-identita starého uploadu se tím zpětně netvrdí; nové uploady jsou přesně zachycené.

## Pět odlišných mechanismů po ověření

Pořadí vyjadřuje další informační hodnotu, nikoli očekávaný zisk. Jen první směr zůstává technicky otevřený; ostatní konkrétní implementace nesplnily vlastní předem zapsané podmínky. Pět ziskových fint jsme nenašli.

| Mechanismus | Proč dává na tomto trhu smysl | Co jsme skutečně zjistili | Rozhodnutí |
| --- | --- | --- | --- |
| Marginální IOC hodnota při pokračování celé IFJ | Vlastní objednávky mění další matching, filly a využití inventáře, přestože vnější páska nereaguje | V syntetické celé IFJ continuation q100 a q50 skončily se stejnou hodnotou účtu; větší akce vytvořila100lotů obratu navíc. Kopie FIFO/pending/clock ověřena na konkrétních historiích. | Technický základ existuje. Chybí empirical prefix paired labels a skutečný ekonomický model; generic cap/skew se nenasadil. |
| Dvoufázové přecenění stran knihy | Jedna strana může už obsahovat novou cenu a protistrana ještě starou | Potvrzený50ms detector:229epizod,86matched párů; residual−0.0465tick, increment+0.0067, markout po půlspreadu−0.581tick. | Archive této verze. Sub50ms skutečné price cohorts nebyly ověřeny. |
| Tvar cenzorovaného placement rozdělení | Clipped mean může ztratit dominantní cenový střed a multimodalitu | Median-minus-mean přidal nad15features a intensity/confidence jen0.0266%SSE, požadováno0.2%. | Archive konkrétní L1/statistické korekce. Plný směsový latentní model tím vyvrácen není. |
| Trade-confirmed absorpce a reload stejné ceny | Stejná nynější fronta může mít jinou historii spotřebování a doplnění | Residual SSE+0.121%, gate0.5%; koeficient−0.04259 měl opačné znaménko než hypotéza absorpce. | Archive, bez obrácení směru po výsledku. |
| Krátký repricing burst místo periodických hodin | Změny touch se shlukují: při stáří0–20ms je další změna za5–25ms častější | Forward hazard8.81%vs2.86%. Periodický interior peak chyběl. Následný přímý pause nových opening quotes0–20ms dal−2840WF. | Clock i konkrétní execution pause archive. Hazard samotný nezaručuje ekonomickou hodnotu. |

Šestý prověřený nápad byl agresivní LIMIT se zbytkem v knize. V492207 market-only callbackech neměl ani jednu událost; všech10913 obchodujících taker ID patřilo IOC. Veřejný join je technicky platný a vlastní kotace jej synteticky mohou vytvořit, takže nejde o univerzální nemožnost při aktivní policy. Market-only mechanismus ale nemá zdejší empirickou podporu.

## Přímé PnL měření

Po skončení periodic-clock testu parent samostatně zaregistroval [burst-quote-pause](../../experiments/r2-20261107-230500z-burst-quote-pause/README.md). Tato hypotéza používá pozorované krátké shlukování, žádnou periodicitu. Původní stop rule clocku zůstala zachovaná.

Pravidlo0–20ms po změně příslušného market touch blokuje jen novou opening část pasivního příkazu. Nechává fungovat stale cancels, existující frontu, novou reducing část a všechny IOC. Kontrola používá stejné pravidlo v100–120ms. Je časová, nikoli zaručeně objemově matched. Parametry byly stanovené před prvním uploadem; neproběhl následný grid.

| Zdroj | Součet5WFfoldů | Delta baseline | Fold deltas | Penalty | Max sampledDD |
| --- | ---: | ---: | --- | ---: | ---: |
| Fresh baseline |181377|0|0/0/0/0/0|250|3099|
| Disabled |181377|0|0/0/0/0/0|250|3099|
| Opening pause0–20ms |178537|−2840|−755/−337/−603/−626/−519|300|3099|
| Kontrola100–120ms |181673|+296|+5/−43/+334/0/0|250|3099|

Vypnutá varianta má přesně shodné fold metrics a PnL curve hashes. První enabled varianta prohrála5/5; kontrola vyhrála2/5 a přidala jen0.163%. Žádný contribution ani30k gate neprošel. Ani malý kladný control výsledek neautorizuje promotion či výběr nejlepšího věku po tomto měření.

HTTP API poskytlo skutečné outcome, fold metrics a curve hashes. Nové `request.json` jsou označené client receipts. Původní worker request, prostředí a evaluator source kompletně neexportuje; `experiment.py compare` na client receiptu skončil chybějícím `plan_sha256`. Pole jsme nedoplnili vymyšlenou hodnotou. [comparison.json](../../experiments/r2-20261107-230500z-burst-quote-pause/comparison.json) proto odděluje skutečnou hash/metric parity od nepodporované oficiální compare kompatibility.

Full pro všechny čtyři nové běhy je unavailable. Žádný souvislý full replay v této vlně neproběhl; součet pěti resetovaných účtů jej nenahrazuje. R2train a fixed model contract zůstaly stejné. Prefixová predikční skóre proti původním1350s vahám nejsou nezávislým benchmarkem této baseline.

## Co je připravené pro další iteraci

Největší konkrétní nevyřešená věc je malý paired-label recorder na stavech skutečné IFJ: před konkrétní IOC fork, obě větve dál stejnou policy2s, proti tomu přesný účetní reward. Výzkumník5 prokázal nezbytný rebinding clocku, FIFO pořadí, pending send/cancel/modify a native lazy-inventory timer flush na konkrétních fixtures. Jeho kód není univerzálně ověřený serializer a nepokrývá souborové loggery ani všechny native strategy adaptéry. Veřejné `/jobs` API nepodporuje checkpoint label artefakty; empirická pipeline nebyla v této vlně implementovaná. Nahrazení jejího rewardu budoucím midem by opakovalo starý problém.

Živý server mezitím v jiném výzkumu dosáhl183025WF, `r2-20261107-230000z-qwen-sweep c3_ma`, viz [snapshot](final-server-snapshot.json). Není to přínos našich šesti pracovníků ani nový full/holdout důkaz. Tato vlna dál porovnává s vlastní předem vybranou a fresh ověřenou181377baseline.

## Evidence a technické ověření

Všech šest větví bylo do lokálního main začleněno přes no-ff se zachováním commitů a neúspěchů. Shared dirty práce jiných vláken se nepřepínala, nestashovala ani necommitovala. Reporty: [aggressor](../../experiments/r2-20261107-225200z-niche-aggressor-residual/README.md), [clock](../../experiments/r2-20261107-225200z-niche-refresh-clock/README.md), [side-leader](../../experiments/r2-20261107-225200z-niche-side-leader/README.md), [reload](../../experiments/r2-20261107-225200z-niche-reload-hysteresis/README.md), [inventory value](../../experiments/r2-20261107-225200z-niche-inventory-value/README.md), [placement](../../experiments/r2-20261107-225200z-niche-latent-placement/README.md).

Parent zopakoval3aggressor testy,6clock assertions,9side-leader assertions,5reload kontrol a5placement testů. Oba inventory skripty prošly; pro druhý je třeba vPYTHONPATH explicitně zpřístupnit sourozenecký `checkpoint_probe`, protože `python -P` vynechá script directory. Šest nových execution testů prošlo v native i odděleném Python procesu. Přesné měřené zdroje, přímé serverové responses a central run records jsou zachované; capability URL není v publikovaných souborech.

## Uzavření na žádost uživatele

Výzkum je uzavřený jako neúspěšná vlna bez promotion. Všech šest pracovníků dokončilo práci, všechny čtyři odeslané ekonomické joby mají terminální completed výsledek. Žádné další varianty ani pokračování action-value projektu se v této vlně nespouštějí. Zdrojové větve, negativní výsledky, přesné uploady, serverové responses, ověřovací skripty a původní atribuce zůstávají zachované pro případné budoucí použití.

Publikační integrace zachovala98 lokálních výzkumných commitů bez squash/rebase a sloučila je s novějším vzdáleným main. Při konfliktech byly sjednoceny všechny nekonfliktní atribuce a ponechán dokončený novější jump-risk report místo staré registrace bez výsledků; starší verze zůstává v historii. Katalog je přegenerovaný ze všech skutečně přítomných podkladů.

V publikačním checkoutu prošel `catalog --check` a všech39 cílených testů: katalog12, reporting9, audit2, insert information/anchor10 a burst quote pause6. Integrační úpravy prošly `git diff --check`; kontrola celého importovaného archivu hlásí zachované whitespace/CRLF v původních důkazních souborech, které se kvůli byte-identitě nepřepisovaly. Integrace nemění `simulator/` ani `strategies/` oproti vzdálenému základu.
