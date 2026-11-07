# Společné walk-forward baseline po migraci evaluátoru

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

Člen / model / effort: Dominik Huml / gpt-6.1-sol / low.

## 1. Hypotéza a účel před měřením

Nejde o nový signál ani hledání parametrů. Přeměříme HB5, V, G, HB1 a queue-mm v jednom novém protokolu, aby budoucí kandidáti měli porovnatelné reference. Pořadí nepředjímáme a podle výsledků neměníme žádné obchodní konstanty.

Parent: [HB5](../r1-20261107-164500z-hb5-promotion/README.md), [G](../r1-20261107-151500z-take-replace/README.md), [HB1](../r1-20261107-135000z-hybrid-mm/README.md) a [queue-mm](../r1-20261107-130600z-queue-mm/README.md).

Úspěch migrace znamená pět dokončených oken pro každý model, shodnou identitu plánu a execution prostředí, reálné párové srovnání a žádné otevření validation/test. Není vyžadovaný růst PnL proti historickému odlišnému protokolu.

## 2. Metoda

Dataset `362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940`, pouze původní train `[0.008661,7200)` s. Pět expanding oken, první fit po 37,5 % train času. Každý fold má nový účet a market-only prefix. Online kalibrace se resetuje s novou strategií. Native engine, 5 ms, depth 20, pásmo ±100, hard risk 1000, pokuta 10000/s, bez poplatků.

HB1/G/V/HB5 používají shodný HB25 train-only OLS adapter. queue-mm se hodnotí jako fixed policy. V je přesná ablace HB5 s vypnutým ENTRY_U; odvozený standalone zdroj je uložen v `v.py`. Původní modely se nepřepisují. Všechny varianty mají nové candidate ID a společný zachycený evaluator. Frozen zdroje a jednotlivé fit receipt jsou v centrálních runner records.

Public R1 je dříve prozkoumaná. Výsledky budou společná vývojová reference, nikoli čisté unseen skóre ani nové měření private submission. Žádný k-fold, rolling search, nová syntetická data nebo submission se v tomto experimentu neprovádí.

## 3. Výsledky

Not run at registration. Po dokončení budou připojena všechna run ID, párové fold výsledky a skutečné chyby. Historické výsledky zůstanou nezměněné. Stav runneru zobrazí generovaný katalog.
