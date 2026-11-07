# Společné walk-forward baseline po migraci evaluátoru

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · gpt-6.1-sol · low.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T180408655494Z-2f010072ba0d](../runs/20261107T180408655494Z-2f010072ba0d/outcome.json) | r1-20261107-175800z-walk-forward-baselines-v-5c508959fabe | Dominik Huml · gpt-6.1-sol · low | 362e8208 / train | Dokončeno | 258573 | 676 | 757.62 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=9a6abc09ee82 | Σ 5/5 folds; 74.9999 min; seconds [2700.01,3600); [3600,4500); [4500,5400); [5400,6300); [6300,7200); flat-cold-start-market-history-eof-drain-v1 | 51714.7 | 3447.65 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 49853.0; F2: 51877.73; F3: 53727.0; F4: 52968.19; F5: 50147.46 |
| [20261107T180408655544Z-15d9f81a9993](../runs/20261107T180408655544Z-15d9f81a9993/outcome.json) | r1-20261107-175800z-walk-forward-baselines-hb5-5c508959fabe | Dominik Huml · gpt-6.1-sol · low | 362e8208 / train | Dokončeno | 262916 | 561 | 757.62 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=9a6abc09ee82 | Σ 5/5 folds; 74.9999 min; seconds [2700.01,3600); [3600,4500); [4500,5400); [5400,6300); [6300,7200); flat-cold-start-market-history-eof-drain-v1 | 52583.3 | 3505.56 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 51625.0; F2: 52684.73; F3: 54720.0; F4: 53044.19; F5: 50842.46 |
| [20261107T180532476259Z-9eea1ee67731](../runs/20261107T180532476259Z-9eea1ee67731/outcome.json) | r1-20261107-175800z-walk-forward-baselines-g-5c508959fabe | Dominik Huml · gpt-6.1-sol · low | 362e8208 / train | Dokončeno | 255385 | 663 | 757.62 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=9a6abc09ee82 | Σ 5/5 folds; 74.9999 min; seconds [2700.01,3600); [3600,4500); [4500,5400); [5400,6300); [6300,7200); flat-cold-start-market-history-eof-drain-v1 | 51077.1 | 3405.14 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 48517.0; F2: 51951.73; F3: 53533.0; F4: 51953.19; F5: 49430.46 |
| [20261107T180532911302Z-9c169c56ad9f](../runs/20261107T180532911302Z-9c169c56ad9f/outcome.json) | r1-20261107-175800z-walk-forward-baselines-hb1-5c508959fabe | Dominik Huml · gpt-6.1-sol · low | 362e8208 / train | Dokončeno | 218188 | 699 | 0 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=9a6abc09ee82 | Σ 5/5 folds; 74.9999 min; seconds [2700.01,3600); [3600,4500); [4500,5400); [5400,6300); [6300,7200); flat-cold-start-market-history-eof-drain-v1 | 43637.6 | 2909.18 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 45279.0; F2: 42559.0; F3: 43822.0; F4: 41819.0; F5: 44709.0 |
| [20261107T180652423444Z-e45d1ca3978e](../runs/20261107T180652423444Z-e45d1ca3978e/outcome.json) | r1-20261107-175800z-walk-forward-baselines-queue-mm-5c508959fabe | Dominik Huml · gpt-6.1-sol · low | 362e8208 / train | Dokončeno | 179678 | 779 | 0 | expanding-walk-forward-v1 / fit=fixed / plan=9a6abc09ee82 | Σ 5/5 folds; 74.9999 min; seconds [2700.01,3600); [3600,4500); [4500,5400); [5400,6300); [6300,7200); flat-cold-start-market-history-eof-drain-v1 | 35935.6 | 2395.71 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 38780.0; F2: 31970.0; F3: 36300.0; F4: 32732.0; F5: 39896.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

Při registraci: not run. Nyní dokončeno všech 25/25 oken. [Společné výsledky a párové rozdíly](RESULTS.cs.md) mají přednost před historickým leaderboardem při porovnání nových kandidátů. HB5 vede proti V i G v každém okně. Žádné nastavení nebylo podle výsledků změněno; bez promotion a submission. Historická měření zůstávají zachovaná.
