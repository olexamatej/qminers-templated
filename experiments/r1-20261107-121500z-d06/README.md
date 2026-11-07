# r1-20261107-121500z-d06 — Volatilita a chování trhu

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-luna · xhigh. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](train-analysis.json) |
| Vyhodnocení | [Hotovo](train-analysis.json) |
| Začlenění | [Začleněno](train-analysis.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Dynamika může být jiná než na předchozí pásce.

Mechanismus: Round 1 campaign D06: Volatilita a režimy. Mechanism and dependencies: D02. Prior sample conclusions are not transferred.

Kritérium před měřením: Kauzální grid, missingness, returns/ACF, předem dané bloky; režimy definované z train. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: D06; tracking: external_analysis; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

Analýza používá pouze neměnný D02 artefakt `grid_100ms.csv`; originální páska ani data za train hranicí nebyla otevřena. [measure.py](measure.py) kontroluje SHA-256 a přesné pořadí 22 D02 sloupců, mapuje timestampy a 17 numerických feature do rozhraní [analysis.py](analysis.py), překládá prázdné buňky na `None` a vytváří missingness příznaky bez doplňování. D02 příznaky `bid_missing` a `ask_missing` musí souhlasit s příslušnou cenovou buňkou. Stávající analyzátor ověřuje rostoucí časy, `source_timestamp_us <= timestamp_us`, train interval a přesné konce horizontů.

Předběžná kontrola: syntetický adaptér a diagnostické fixture prošly; kontrola artefaktu potvrdila 22 sloupců a hash `6dfc53fa56157fb018ef159d8d834c8d484f4e356e90543e4d7668919b0df81b`. Příkazy a výstupy jsou v [handoff.measure.json](handoff.measure.json). Analýza použila Python 3.13.15, `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`, interval `[8661,7200000000)` us, horizonty 100 ms/1 s/5 s, tři předem dané časové bloky a ACF lagy 1–10. Neproběhl tracker run ani obchodní/PnL simulace.

## 3. Výsledky a rozhodnutí

Analytický běh zpracoval 71 999 řádků: bloky měly 23 999, 24 000 a 24 000 řádků. Chybějící vstupní hodnoty byly pouze `mid=7`, `bid=1`, `ask=6`; zbývajících 14 feature polí mělo nulu chybějících hodnot. Pro každý horizont chybělo 14 labelů kvůli base/target mid; přesné cílové řádky nechyběly a nulová base cena se nevyskytla. Purge na hranicích měl 3, 30 a 150 labelů pro 100 ms, 1 s a 5 s. Rozpad po blocích a polích je v [train-analysis.json](train-analysis.json).

| Horizont | Labely | Průměrný jednoduchý výnos | Směrodatná odchylka | ACF lagy 1–10 |
| --- | ---: | ---: | ---: | --- |
| 100 ms | 71 982 | 6.0706e-8 | 2.8906e-5 | `[0.004204, 0.000130, -0.000273, 0.008374, 0.005458, 0.008892, 0.001104, -0.002314, -0.000669, 0.000252]` |
| 1 s | 71 955 | 6.8769e-7 | 9.2853e-5 | `[0.902630, 0.805096, 0.707607, 0.609869, 0.511535, 0.412421, 0.312386, 0.212637, 0.113248, 0.014070]` |
| 5 s | 71 835 | 3.5614e-6 | 2.0893e-4 | `[0.980793, 0.961574, 0.942375, 0.923096, 0.903463, 0.883577, 0.863374, 0.843075, 0.823010, 0.803062]` |

Časové bloky měly následující počty labelů, průměry a ACF. Každý vektor obsahuje koeficienty lagů 1–10; přesné hodnoty i směrodatné odchylky jsou v JSON artefaktu.

| Blok | Horizont | Labely | Průměr | ACF lagy 1–10 |
| --- | ---: | ---: | ---: | --- |
| 1 | 100 ms | 23 990 | 1.2113e-7 | `[0.009760, 0.007043, 0.008843, 0.006689, 0.005842, 0.003388, 0.001063, 0.005439, 0.003734, -0.002223]` |
| 1 | 1 s | 23 981 | 1.3409e-6 | `[0.905034, 0.807991, 0.710955, 0.612378, 0.513476, 0.413498, 0.314026, 0.215882, 0.116998, 0.018297]` |
| 1 | 5 s | 23 941 | 6.6104e-6 | `[0.981703, 0.963254, 0.944688, 0.925937, 0.906555, 0.886742, 0.866568, 0.846155, 0.825564, 0.805109]` |
| 2 | 100 ms | 23 997 | 1.5994e-7 | `[0.006475, 0.003674, 0.000886, 0.007637, 0.007495, 0.004987, -0.000963, -0.005913, 0.001134, -0.006571]` |
| 2 | 1 s | 23 988 | 1.7038e-6 | `[0.902783, 0.805432, 0.706260, 0.605538, 0.503992, 0.401841, 0.299386, 0.197223, 0.096761, -0.004146]` |
| 2 | 5 s | 23 948 | 8.9511e-6 | `[0.980848, 0.961412, 0.942075, 0.922829, 0.903595, 0.884332, 0.864874, 0.845565, 0.826647, 0.807624]` |
| 3 | 100 ms | 23 995 | -9.8952e-8 | `[-0.003523, -0.010165, -0.010517, 0.010764, 0.003141, 0.018117, 0.003106, -0.006677, -0.006794, 0.009208]` |
| 3 | 1 s | 23 986 | -9.8169e-7 | `[0.899891, 0.801646, 0.705341, 0.611467, 0.516932, 0.421761, 0.323521, 0.224443, 0.125575, 0.027598]` |
| 3 | 5 s | 23 946 | -4.8771e-6 | `[0.979731, 0.959875, 0.940113, 0.920214, 0.899909, 0.879325, 0.858349, 0.837195, 0.816575, 0.796270]` |

ACF vychází z překrývajících se výnosů, zejména u horizontů 1 s a 5 s; koeficienty nejsou důkazem nezávislé predikční příležitosti. Bloky jsou předem určená časová strata, nikoli klasifikované volatility režimy: prahy režimů nebyly předem specifikovány a dodatečně se neladily. Jde o TRAIN popis bez intervalů nejistoty, anualizace či strategie. Obchodní PnL kritérium proto zůstává nevyhodnocené; žádná výhoda ani unseen výsledek se netvrdí.

Rozhodnutí: analytická část D06.measure dokončena jako popisná evidence; obchodní hypotéza a případná propagace zůstávají neověřené. Další test: na stejné zmrazené train definici porovnat neprokládané 1s/5s výnosy s překrývajícími se řadami a vyčíslit nejistotu blokovým bootstrapem před jakýmkoli použitím jako signálu.
