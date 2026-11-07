# r1-20261107-151500z-take-replace — <názov metódy>

Toto je šablóna, nie vykonaný experiment. Pri kopírovaní túto vetu odstráň a nahraď zástupné hodnoty. Neznáme údaje označ `unknown`, nevykonané meranie `not run`.

Člen tímu, model a reasoning effort sú povinné. Uveď presné ID modelu (napr. `claude-opus-5-5`) a effort, s ktorým session skutočne bežala; človek bez AI asistenta uvedie `none`. Ak experiment preberie iný člen alebo iný model/effort, nedopĺňaj hlavičku, ale zapíš to do tabuľky priebežných pokusov.

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r1-20261107-151500z-take-replace / <round alebo playground> |
| Člen tímu / model / reasoning effort | Dominik Huml / `claude-opus-5-5` / `high` |
| Vetva | `experiments/r1-20261107-151500z-take-replace` |
| Vytvorené / aktualizované | <UTC časy> |
| Parent a zdroje | <odkazy na staršie reporty, konkrétny zdroj a revíziu, prípadne paper + strana> |
| Baseline | TODO: baseline measured under identical conditions |
| Experimentálny / povýšený kód | <cesta k strategy.py na vetve; po merge relatívny odkaz> / none |

## 1. Hypotéza

Napíš pred prvým meraním: **Ak <signál alebo zmena>, potom <merateľný účinok> oproti <baseline>, pretože <mechanizmus>.**

- Predikčný cieľ a horizont: <napr. zmena ceny po konkrétnom čase; alebo „bez predikčného modelu“>.
- Čo sa oproti parent/baseline mení: <jedna hlavná zmena; pri viacerých navrhni abláciu>.
- Kritérium úspechu: <vopred určený PnL delta / konzistencia okien / limity risku a runtime; čo hypotézu vyvráti>.
- Dáta a prístup: [locked dataset](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json); Round 1 public input supplied by Matyas, imported in team commit 68ec02f from ~/Downloads/round1.csv; dashboard download origin not independently verified. Import and split registration used schema, row count, Time, integrity hashes only; no prices, LOB, features or strategy evaluation inspected here. Initial uninspected is the economic-access status supported by available records, not a team-wide access audit. Last 40 minutes reserved for one frozen final candidate; report any prior external exploration before opening. Time boundaries fixed before economic analysis..
- Protokol: <časové train/validation/holdout okná; label purge podľa horizontu; warm-up knihy a stav stratégie na hraniciach; čo sa smie tunovať a koľko variantov>.

Zmeny hypotézy po prvých výsledkoch zapíš ako nové pozorovanie alebo nadväzujúci experiment. Už prehliadnuté dáta nepremenúvaj na unseen holdout.

## 2. Čo funguje a ako to funguje

Pred spustením označ mechanizmus ako **navrhnutý, zatiaľ neoverený**. Po spustení oddeľ overené pozorovania od vysvetľujúcich hypotéz.

- Vstupy → feature → predikcia/signál → príkaz: <konkrétny tok, vzorce/algoritmus a jednotky>.
- Kauzalita: <aké dáta sú k dispozícii v čase rozhodnutia; tréning/scaling bez budúcnosti; online aktualizácie>.
- Parametre: <presné hodnoty, rozsahy sweepu, seed; kde ich prepnúť>.
- Execution a risk: <IOC/LIMIT, spread/latencia/fronta, fills, pending cancel/reject, inventory budget>.
- Overené súčasti: <zdroj alebo konkrétny test/run; bez dôkazu napíš „zatiaľ neoverené“>.
- Ablácia / kontrola: <čo ukáže, či prispieva samotný signál, execution alebo náhodná expozícia>.
- Znovupoužiteľné časti: <presné súbory/funkcie/flagy a parent väzby>.
- Kedy zlyháva a obmedzenia: <napr. režim trhu, spread, málo fillov, model mismatch>.

## 3. Výsledky po spustení

Běhy a metriky zobrazí generovaná část po `python experiment.py catalog --write`. Zde vysvětli, co skutečný výsledek znamená a co se nepodařilo ověřit.

### Reprodukcia a dôkazy

Pre candidate aj baseline vytvor samostatné `runs/<run-id>/` podľa centrálneho indexu `experiments/README.md`. Odkazy z tohto reportu používajú relatívne cesty príslušného experimentu.

Při použití [runneru](../WORKFLOW.cs.md) odkazuj na společné `../runs/<run-id>/request.json`, `source/`, `result.json`, `metadata.json` a `outcome.json`; důkazy nekopíruj podruhé. ID reportu použij jako ID hypotézy. Uveď zamknutý dataset manifest, revizi hypotézy, kandidáta, run ID baseline a důvody následných revizí. Původní tvrzení a strojové záznamy nepřepisuj; přidávej nové revize/poznámky.

| Run / rola | Zdroj + SHA-256 / commit | Dáta + SHA-256 / okno | Parametre / konfigurácia / prostredie | Príkaz / dôkazy / čas / runtime / exit status |
| --- | --- | --- | --- | --- |
| <run-id> / baseline | <snapshot> | <vstup, pôvod a rozsah> | <provenance.md> | <command.txt, result.json, metadata.json alebo chyba> |
| <run-id> / candidate | <snapshot> | <identický vstup a rozsah> | <provenance.md> | <command.txt, result.json, metadata.json alebo chyba> |

Nespoliehaj sa na to, že `HEAD` alebo `strategy.py` stále ukazuje na meranú verziu. Zdrojový snapshot a hashe identifikujú skutočne spustený kód; code commit identifikuje simulátor a zvyšok prostredia. Ak simulátor alebo závislosti mali lokálne zmeny, uchovaj ich presný diff alebo ich najprv commitni.

### Merania

Pri predikcii navyše uveď metriky cieľa podľa horizontu (napr. MAE, koreláciu či kalibráciu), počet príkladov a jednoduchý naivný predictor. Vždy ukáž aj výsledok obchodnej politiky; lepšia predikcia sama nepotvrdzuje lepší PnL. `pnl_se` z lokálneho simulátora nie je dôkaz významnosti. Nevykonané/nepodporované metriky označ, nevymýšľaj ich.

### Záver a rozhodnutie

- Čo meranie podporilo/vyvrátilo: <konkrétne pozorovanie, oddelene od jeho možného vysvetlenia>.
- Čo nevieme: <miera expozície dát, robustnosť, dostupnosť dát a ďalšie obmedzenia>.
- Rozhodnutie: `pending` / `promote` / `archive`; <porovnanie s vopred určeným kritériom>.
- Pri `promote`: <povýšený súbor, presný validačný run/hash, overenie preneseného artefaktu, rozsah platnosti>.
- Pri `archive`: <prečo, čo má zmysel znovu použiť a za akých podmienok pokus zopakovať>.
- Ďalší pokus: <odkaz alebo konkrétna otázka, nie dodatočne prepísaná pôvodná hypotéza>.

### Priebežné pokusy

| UTC / run / commit | Člen / model / effort | Čo sme skúsili | Výsledok / chyba / poučenie |
| --- | --- | --- | --- |
| <čas> | <člen> / <model> / <effort> | <pokus vrátane neúspešného> | <pozorovanie alebo not run> |

Aktualizuj pri checkpoint commitoch najmenej každých 30 minút aktívneho výskumu. Uzavretý report a run artefakty zachovaj; opravu záveru označ dátumom a novým dôkazom.
