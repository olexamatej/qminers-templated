# Round 1: přehled train a posouzení splitů

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · high (odhad). Zpětně doplněno v [attribution.json](../attribution.json): Commits by Dominik Huml during the Codex campaign; model and effort assumed.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Stav: completed / archive (diagnostická analýza dokončena; žádná strategie nepovýšena).

## 1. Otázka před měřením

Posoudit, zda zamčené 120/40/40min dělení poskytuje použitelné časové kontroly pro horizonty 0,1/1/5 s a zda se dynamika v rámci train mění. Nehledat nové hranice podle výsledků. Deskriptivní benchmark: tři stejně dlouhé train bloky a nulový směrový predictor. Parent: registrovaná kampaň D02 a historický recheck (jiný dataset; výsledky se nepřenášejí).

Dataset: manifest 362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940. Ekonomický přístup jen [8661,7200000000) us. Validation/test neotevírat. Použít hotové train-only artefakty D02 z commitu 947f1fa; žádný další raw scan. D02 integrity summary byla známa při registraci; ekonomické statistiky zatím nespočítány tímto overview.

## 2. Navržená metoda

Reprodukovatelný spotřebitel grid/events: kvalita, časování, insert/cancel/IOC, objemy, spread/depth, midpoint a 1s změny, ACF, tři 40min bloky a 10min podbloky. Předem dané signály imbalance a 1s OFI proti budoucímu midpointu 0,1/1/5s; explorativní train diagnostika bez fitu/optimalizace a bez tvrzení o obchodovatelnosti. Label končí striktně v témže 40min bloku; purge hranic. Závislost: 1s returns ACF a 60s blokové chyby průměru podepsaného pohybu. Počet eventů není počet obchodních cyklů.

Ověření: L1 číselné vztahy, as-of timestamps, known-return příklady, label purge/suffix invariance, input hash a train guard; L0 skutečný HTML consumer. Kritérium dokončení: výsledky doložené soubory, bez otevření rezervy; žádný výběr strategie ani posun splitů.

## 3. Výsledky

Měřeno pouze na odvozených train artefaktech D02. [Úplný report](../../research/round1_overview_20261107/REPORT.cs.md), [HTML](../../research/round1_overview_20261107/overview.html), [skutečné kontroly](../../research/round1_overview_20261107/verification.txt).

- Přesný časový spread 1,0699195 ticku; SD1s změny 0,9269650 ticku, 367,59 eventů/s.
- Imbalance5s signed move +0,157186 / +0,197785 / +0,186084 ticku ve třech 40min train blocích; explorace bez fitu/PnL.
- Train změny ceny +34/+41/−24 ticků mezi prvními/posledními platnými grid body; nejde o součet continuous returns. Spread a intenzita podobné; SD1s 0,9625/0,9120/0,9038.
- 171 516 cancelů bez živého zbytku (13,25 % cancelů); engine no-op, důvod lifecycle nerozlišen. Limit size median14, p99 931, max93 700.
- D02 všech225286 matchů a3646 checkpointů prošlo, bilance0. Consumer všechnyhashe a vlastní součty ověřil.
- 6 cílených testů, 66 projektových testů, 4 browser kombinace prošly; opakovaný consumer výpočet byte-identický.
- První v2 pokus selhal na immutable pandas3 view; opraveno c2e3a45 před výsledkem. Původní results/ zachován; výsledný report používá results-v2/ s chybějícími OFI přechody vyřazenými.
- Splity120/40/40 ponechat; 40min není882tisíc nezávislých sázek, 5s nonoverlap oken nejvýše480. Rezervy a vlastní trading cykly nehodnoceny.
- Devshare ready_for_static=false, transport blocker; bez publikovanéURL. Žádné validation/final/submission.

Vlastní kód/výstupy: research/round1_overview_20261107/. Větev experiments/r1-20261107-122600z-overview-splits. Nezakládá candidate ani trading run v trackeru; external analysis.


### Historie pokusů

| UTC / commit | Pokus | Výsledek |
| --- | --- | --- |
| 12:25 ca7d763 | Registrace před ekonomickými statistikami | Otázky a metoda zmrazeny |
| 12:28 d969f89 | První consumer a5 kontrol | Výsledky results/; nevyřazoval OFI přechodové výpadky |
| 12:29 f40e062 | Zpřísnit missingness | Selhání pandas3 read-only array před outputem |
| 12:29 c2e3a45 | Funkční masking a6. test | results-v2/ úspěch, stejný výsledek při opakování |
| závěrečný commit | HTML/report,4 browser varianty,66 project tests | Kompletní diagnostický artefakt; bez povýšení strategie |
