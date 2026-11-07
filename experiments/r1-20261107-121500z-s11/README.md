# r1-20261107-121500z-s11 — Změny nabídky a poptávky v knize (OFI)

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6-luna · xhigh; Dominik Huml · gpt-6.1-sol · high. Zpětně doplněno v [attribution.json](../attribution.json): Codex delegates recorded in research/round1_execution_20261107/delegations.*.json.

Stav práce přebíráme z [evidence kampaně](../../research/round1_execution_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](handoff.json) |
| Měření | [Hotovo](analysis-d02-train-v1.json) |
| Vyhodnocení | [Hotovo](analysis-d02-train-v1.json) |
| Začlenění | [Začleněno](analysis-d02-train-v1.json) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

## 1. Hypotéza

Změna poptávky/nabídky nese více informace než její stav.

Mechanismus: Round 1 campaign S11: Event OFI. Mechanism and dependencies: D04, D05, D06. Prior sample conclusions are not transferred.

Kritérium před měřením: Přesně definovaný event OFI, kauzální agregace; srovnání se S09 na stejném targetu. Trading: penalty=0, declared cap <=20 except explicit size/risk experiment; train PnL delta >0 versus corresponding baseline and no-trade for promotion, runtime <=900 s. Analytical: disclose all horizons/blocks and missingness; no trading PnL claim.

Dataset: [362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). Pouze train [8661,7200000000) us; prefix kauzální, pořadí zachovat. Validation/test nepovoleny workerům. Baseline: independent reconstruction / naive zero predictor as appropriate.

DAG: S11; tracking: external_analysis; parent: research/next_round_campaign_20261107. Jediný vlastník kódu, centrální katalog a registry spravuje koordinátor.

## 2. Mechanismus a ověření

S11.prepare: implementované čisté funkce v [ofi.py](ofi.py) a analytický
konzument v [consumer.py](consumer.py). Přesná event formule, prázdné strany,
agregace jednotlivých příkazů na touch, očekávané D02 sloupce a společný mask/target
pro S09 jsou v [ARTIFACT_CONTRACT.md](ARTIFACT_CONTRACT.md).

Feature je kumulativní event OFI za `(t−100ms,t]`, ne OFI vypočtené pouze ze dvou
vzorkovaných BBO. Hodnotíme horizonty 100ms/1s/5s na třech pevných 40min train
blocích. Konzument vypočítá counts, mean signed target, korelaci a párové rozdíly
proti touch imbalance na totožných příkladech. Bootstrap používá 60s časové bloky,
2 000 replikací, seed 20261107, s purge labelů na každé hranici bloku.

Ověření: syntetické příklady a generované vztahy proti indikátorové referenci,
cenová reflexe, kauzalita a timestamp ties, rozdíl event/sample OFI, známé targety
na celé syntetické mřížce, missingness a bootstrap proti přímému resamplování.
Příkaz: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 /home/dev/projects/personal/qminers-templated/.venv/bin/python -m unittest discover -s experiments/r1-20261107-121500z-s11 -p 'test_*.py' -v`.
Výsledek: **10/10 passed**; projektový `-m unittest discover -s tests -v`:
**37/37 passed**. Přesné příkazy a omezení jsou ve [verification.json](verification.json).

Engine ani runner se nemění: 5 ms, FIFO, fees 0, public depth 20;
flat-cold-start-market-history-eof-drain-v1. Původní strategy.py je nedotčený
starter, nikoli kandidát tohoto analytického experimentu.

## 3. Výsledky a rozhodnutí

Analytické měření S11.measure bylo provedeno pouze na train artefaktu D02;
validation ani test nebyly otevřeny. Výstup a úplné bootstrap statistiky jsou v
[analysis-d02-train-v1.json](analysis-d02-train-v1.json), s příkazy a hashi v
[handoff.measure.json](handoff.measure.json). Nejde o PnL ani tracker běh.

Event OFI bylo porovnáno se S09 touch imbalance na totožné masce a cílech.
S09 mělo vyšší průměr znaménkovaného cíle i korelaci ve všech devíti buňkách.
Rozdíl S11−S09 v průměru znaménkovaného cíle byl záporný ve všech buňkách;
95% párový interval obsahoval nulu pouze pro 5s horizont v bloku 1. Rozdíl
korelace byl záporný ve všech buňkách. Výsledek nepodporuje tvrzení, že event OFI
má na tomto train úseku více prediktivní informace než S09. Překrývající se
horizonty a blokový bootstrap nejsou důkazem nezávislé ani out-of-sample výhody.

| Blok | Horizont | Párové N | S11 mean (corr) | S09 mean (corr) | Δ mean | Δ corr |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 100 ms | 23 960 | 0.0362 (0.0862) | 0.0658 (0.2971) | −0.0296 | −0.2110 |
| 1 | 1 s | 23 951 | 0.1508 (0.1066) | 0.1812 (0.2369) | −0.0303 | −0.1303 |
| 1 | 5 s | 23 912 | 0.1492 (0.0470) | 0.1572 (0.0883) | −0.0079 | −0.0413 |
| 2 | 100 ms | 23 979 | 0.0320 (0.0696) | 0.0669 (0.3027) | −0.0348 | −0.2331 |
| 2 | 1 s | 23 970 | 0.1381 (0.0840) | 0.1886 (0.2513) | −0.0505 | −0.1673 |
| 2 | 5 s | 23 930 | 0.1310 (0.0358) | 0.1977 (0.1127) | −0.0668 | −0.0769 |
| 3 | 100 ms | 23 963 | 0.0341 (0.0708) | 0.0690 (0.3083) | −0.0349 | −0.2374 |
| 3 | 1 s | 23 954 | 0.1390 (0.0895) | 0.1794 (0.2432) | −0.0403 | −0.1537 |
| 3 | 5 s | 23 914 | 0.1275 (0.0384) | 0.1869 (0.1145) | −0.0594 | −0.0761 |

D02 neplatná okna OFI: blok 1 **33/23 998**, blok 2 **18/23 999**, blok 3
**33/23 999** způsobilých 100ms oken. `missing_feature_window_count` v JSON navíc
zahrnuje první okno bloku a případný nedostupný předchozí zdroj; počty důvodů
se nepřičítají jako disjunktní. Počty párových řádků jsou totožné pro S11 a S09.

Závěr: analytická implementace splnila požadavek na porovnání a zveřejnění
missingness, ale neprokázala výhodu vůči S09. Nevyvozujeme tradingový přínos ani
povýšení. Další test: pokud koordinátor přijme návazné D04/D05/D06 důkazy a
rozhodne pokračovat, předem zmrazit jednu exekuční politiku s limitem nejvýše
20 lotů a porovnat její train PnL se S09 odpovídajícím baseline a no-trade.

## S11.adapter checkpoint (after prepare, before economic measurement)

Verified D02 provenance is now available in D02's `summary.json` and
`coordinator-verification.json`. The original prepare handoff and verification
remain immutable history. The new [adapter contract](ADAPTER_CONTRACT.md)
reconciles D02's consecutive-two-sided convention with the preserved empty-side
reference via an explicit policy. [d02_adapter.py](d02_adapter.py) verifies the
published hashes and complete 71,999-row epoch grid, maps missing cells and
cumulative OFI, and uses supplemental event sequence/time to exclude windows
containing omitted transitions. Quiet windows remain measured zero.

S09 imbalance is recomputed on the identical S11 mask and target. Synthetic
producer fixtures verify the `100@10 -> 101@7 -> 100@20` reversal, initialization,
intra-window empty sides, timestamp ties and exact block-end label purge.
The current checkpoint is [handoff.adapter.json](handoff.adapter.json).
Při předání této přípravy ještě neproběhlo měření na trhu. Aktuální stav je v generované části nahoře. No original tape or real artifact
payload was read; the coordinator must reserve a slot and dispatch S11.measure.
