# Round 1: přehled train a posouzení splitů

Stav: planned / pending; nejde o strategii ani PnL běh.

## 1. Otázka před měřením

Posoudit, zda zamčené 120/40/40min dělení poskytuje použitelné časové kontroly pro horizonty 0,1/1/5 s a zda se dynamika v rámci train mění. Nehledat nové hranice podle výsledků. Deskriptivní benchmark: tři stejně dlouhé train bloky a nulový směrový predictor. Parent: registrovaná kampaň D02 a historický recheck (jiný dataset; výsledky se nepřenášejí).

Dataset: manifest 362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940. Ekonomický přístup jen [8661,7200000000) us. Validation/test neotevírat. Použít hotové train-only artefakty D02 z commitu 947f1fa; žádný další raw scan. D02 integrity summary byla známa při registraci; ekonomické statistiky zatím nespočítány tímto overview.

## 2. Navržená metoda

Reprodukovatelný spotřebitel grid/events: kvalita, časování, insert/cancel/IOC, objemy, spread/depth, midpoint a 1s změny, ACF, tři 40min bloky a 10min podbloky. Předem dané signály imbalance a 1s OFI proti budoucímu midpointu 0,1/1/5s; explorativní train diagnostika bez fitu/optimalizace a bez tvrzení o obchodovatelnosti. Label končí striktně v témže 40min bloku; purge hranic. Závislost: 1s returns ACF a 60s blokové chyby průměru podepsaného pohybu. Počet eventů není počet obchodních cyklů.

Ověření: L1 číselné vztahy, as-of timestamps, known-return příklady, label purge/suffix invariance, input hash a train guard; L0 skutečný HTML consumer. Kritérium dokončení: výsledky doložené soubory, bez otevření rezervy; žádný výběr strategie ani posun splitů.

## 3. Výsledky

not run. Vlastní kód/výstupy: research/round1_overview_20261107/. Větev experiments/r1-20261107-122600z-overview-splits. Nezakládá candidate ani trading run v trackeru; external analysis.
