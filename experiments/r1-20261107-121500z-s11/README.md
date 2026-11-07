# r1-20261107-121500z-s11 — Event OFI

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

Ekonomické měření: **not run / pending**. Dataset nebyl skenován; validation ani
test nebyly otevřeny. Žádné PnL, kandidátní registrace ani falešné tracker běhy.

Chybí ověřený train artefakt D02 s kumulativním event OFI a source/hash/provenance,
potvrzení mapování jeho schématu a párování se S09. Koordinátor také vlastní
přijetí návazné evidence D04/D05/D06 a autorizaci S11.measure. Následující test:
po dodání D02 porovnat jeho kumulativní OFI s touto referencí na řízeném fixture,
včetně zpřesnění ceny a následného návratu uvnitř jednoho grid intervalu.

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
Economic measurement remains **not run**. No original tape or real artifact
payload was read; the coordinator must reserve a slot and dispatch S11.measure.
