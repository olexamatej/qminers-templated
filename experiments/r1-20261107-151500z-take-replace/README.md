# r1-20261107-151500z-take-replace — stopa G: spread-1 take-replace IOC nad HB2-fairk

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T161644069347Z-29306c2a21c1](../runs/20261107T161644069347Z-29306c2a21c1/outcome.json) | r1-20261107-151500z-take-replace-C001 | Dominik Huml · claude-opus-5-5 · high | 362e8208 / train | Dokončeno | 400090 | 673 | 634.7 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 3334.09 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T161835176621Z-62874a75e17e](../runs/20261107T161835176621Z-62874a75e17e/outcome.json) | r1-20261107-151500z-take-replace-C001 | Dominik Huml · claude-opus-5-5 · high | 362e8208 / validation | Dokončeno | 133310 | 486 | 262.1 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 3332.75 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T161937283915Z-d8b5c41634e3](../runs/20261107T161937283915Z-d8b5c41634e3/outcome.json) | r1-20261107-151500z-take-replace-HB2F | Dominik Huml · claude-opus-5-5 · high | 362e8208 / train | Dokončeno | 348624 | 732 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2905.2 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162123584797Z-31565485cc76](../runs/20261107T162123584797Z-31565485cc76/outcome.json) | r1-20261107-151500z-take-replace-HB2F | Dominik Huml · claude-opus-5-5 · high | 362e8208 / validation | Dokončeno | 115741 | 621 | 50 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2893.53 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162239543422Z-a77d4596d1b3](../runs/20261107T162239543422Z-a77d4596d1b3/outcome.json) | r1-20261107-151500z-take-replace-HB1 | Dominik Huml · claude-opus-5-5 · high | 362e8208 / train | Dokončeno | 336372 | 773 | 50 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 2803.1 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162418045601Z-82e7a2a08559](../runs/20261107T162418045601Z-82e7a2a08559/outcome.json) | r1-20261107-151500z-take-replace-HB1 | Dominik Huml · claude-opus-5-5 · high | 362e8208 / validation | Dokončeno | 114846 | 567 | 50 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 40 min; seconds [7200,9600); flat-cold-start-market-history-eof-drain-v1 | — | 2871.15 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162514165788Z-bd49ee9c60c1](../runs/20261107T162514165788Z-bd49ee9c60c1/outcome.json) | r1-20261107-151500z-take-replace-C001-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / train | Dokončeno | 137707 | 243 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 47.9156 min; seconds [0.027441,2874.96); flat-cold-start-market-history-eof-drain-v1 | — | 2873.95 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162603696069Z-5e95836cca30](../runs/20261107T162603696069Z-5e95836cca30/outcome.json) | r1-20261107-151500z-take-replace-C001-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / validation | Dokončeno | 70423 | 194 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 23.9578 min; seconds [2874.96,4312.43); flat-cold-start-market-history-eof-drain-v1 | — | 2939.46 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162655357247Z-462b184763af](../runs/20261107T162655357247Z-462b184763af/outcome.json) | r1-20261107-151500z-take-replace-HB2F-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / train | Dokončeno | 139688 | 285 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 47.9156 min; seconds [0.027441,2874.96); flat-cold-start-market-history-eof-drain-v1 | — | 2915.29 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162752627183Z-f9263cdb10e5](../runs/20261107T162752627183Z-f9263cdb10e5/outcome.json) | r1-20261107-151500z-take-replace-HB2F-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / validation | Dokončeno | 70812 | 194 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 23.9578 min; seconds [2874.96,4312.43); flat-cold-start-market-history-eof-drain-v1 | — | 2955.7 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162843973180Z-f7f0f3f14798](../runs/20261107T162843973180Z-f7f0f3f14798/outcome.json) | r1-20261107-151500z-take-replace-HB1-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / train | Dokončeno | 136550 | 205 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 47.9156 min; seconds [0.027441,2874.96); flat-cold-start-market-history-eof-drain-v1 | — | 2849.8 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T162940496714Z-07234ac7d35d](../runs/20261107T162940496714Z-07234ac7d35d/outcome.json) | r1-20261107-151500z-take-replace-HB1-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / validation | Dokončeno | 69283 | 206 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 23.9578 min; seconds [2874.96,4312.43); flat-cold-start-market-history-eof-drain-v1 | — | 2891.88 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T163040359930Z-c8da604e7904](../runs/20261107T163040359930Z-c8da604e7904/outcome.json) | r1-20261107-151500z-take-replace-C001-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / check | Dokončeno | 68798 | 219 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 23.9578 min; seconds [4312.43,5749.9); flat-cold-start-market-history-eof-drain-v1 | — | 2871.63 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T163140465691Z-43538ed0e91d](../runs/20261107T163140465691Z-43538ed0e91d/outcome.json) | r1-20261107-151500z-take-replace-HB2F-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / check | Dokončeno | 70192 | 219 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 23.9578 min; seconds [4312.43,5749.9); flat-cold-start-market-history-eof-drain-v1 | — | 2929.82 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |
| [20261107T163236475980Z-24e5c3b116bb](../runs/20261107T163236475980Z-24e5c3b116bb/outcome.json) | r1-20261107-151500z-take-replace-HB1-old | Dominik Huml · claude-opus-5-5 · high | dd4e00e2 / check | Dokončeno | 67098 | 200 | 0 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 23.9578 min; seconds [4312.43,5749.9); flat-cold-start-market-history-eof-drain-v1 | — | 2800.68 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r1-20261107-151500z-take-replace / Round 1 |
| Člen týmu / model / reasoning effort | Dominik Huml / `claude-opus-5-5` / `high` (registrace, audit, runner běhy); vývoj stopy G: Dominik Huml / `claude-opus-5-5` / `xhigh` (subagent kampaně push-1m) |
| Větev | `experiments/r1-20261107-151500z-take-replace` |
| Vytvořeno / aktualizováno | vývoj 2026-11-07 15:07–15:54 UTC (`/tmp/push1m/G`), registrace na main 2026-11-07 ~16:30 UTC |
| Parent a zdroje | Kampaň `r1-20261107-144000z-push-1m` (větev `experiments/r1-20261107-144000z-push-1m`, worktree `qm-mmpush`, zatím nemergnutá), stopa G; parent kandidát push-1m HB2-fairk (`candidates/hb2.py`, SHA-256 `60cea754…`); HB1 [`strategies/hybrid_market_maker.py`](../../strategies/hybrid_market_maker.py) (`02e34839…`), report [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) |
| Baseline | HB2-fairk ([baseline_hb2_fairk.py](baseline_hb2_fairk.py)) a HB1, stejný runner, data a nastavení |
| Experimentální kód | [strategy.py](strategy.py) (SHA-256 `789af5578a7263c87ea8512d464797de083825e2d17347ae8a1eb5aeee5cd85d`, třída `HybridTakeReplace`) / povýšeno: none |

> **Pozor na jména.** „HB2“ v kampani push-1m (zde **HB2-fairk** = HB1 s `FAIR_K 0.75`, `FAIR_K_S2 0.3`, stejné koeficienty) **není** HB2 od LufyCZ na main ([`hybrid_mm_hb2.py`](../r1-20261107-135000z-hybrid-mm/hybrid_mm_hb2.py), kubický posun, fit na celé pásce). Kampaň push-1m kandidáta G zmrazila jako `HB4-take`.

## 1. Hypotéza

**Zapsáno po vývoji, ne předem.** Stopa G vznikla poté, co lead kampaně v pokusu E7 ukázal, že pasivní politika HB1 je i s dokonalou 1s předpovědí zastropená zhruba na 2× HB1. Hypotéza zde formalizuje tvrzení stopy G a zároveň zaznamenává už známé výsledky.

**Pokud k HB2-fairk přidáme take-replace IOC při spreadu 1 a |pred| > 0.85, pak PnL vzroste proti HB2-fairk i HB1 na Round 1 train i validation, protože kauzální předpověď je v chvostu kalibrovaná (E[pohyb 1 s | pred 0.75–1.0] ≈ 0.9 ticku) a překročení spreadu 1 stojí jen 0.5 ticku.**

- Predikční cíl: změna midu za 1 s od okamžiku, kdy by náš příkaz dorazil (+5 ms). Lineární model s 25 rysy, koeficienty HB1 fitnuté na Round 1 `[0, 4740 s)`, beze změny.
- Změna proti parentovi: jediný mechanismus, take-replace. Kotování je totožné s HB2-fairk.
- Kritérium (strojově v [hypothesis.json](hypothesis.json)): na runner train i validation PnL(G) > PnL(HB2-fairk) a > PnL(HB1), penalizace < 0.5 % PnL. Na nezávislé staré pásce `dd4e00` musí součet train+validation+check splnit G ≥ 0.98 × HB2-fairk. Jinak `archive`.
- Data a přístup: [Round 1 `362e8208…`](../datasets/362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940.json). TAKE_TH, cooldown a parametry kotování se volily jen na train oknech a/b/c (`Time < 7200 s`). **Validation i celá páska (včetně rezervovaného testu) už byly pro tento přesný soubor přečteny** při auditu 2026-11-07 (viz §3), takže validation není slepý holdout a test není neviděný. Dále [stará páska `dd4e00…`](../datasets/dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08.json) (jiný režim trhu, celá už prozkoumaná).
- Protokol: runner, resetovaný účet i strategie na začátku každého bloku, kniha přehraná z prefixu bez callbacků; `public_depth 20`, latence 5 ms, pásmo ±100, hard limit 1000, penalizace 10 000/s, bez poplatků.

## 2. Co funguje a jak

- **Tok:** snapshot + obchody → 25 kauzálních rysů (imbalance front, L2, podepsaný agresivní tok 100 ms–10 s, změny midu, čas od poslední změny) → `pred` (ticky za 1 s) → (a) kotování HB2-fairk: fair = mid + 0.75·pred (0.3 při spreadu ≥ 2), hrany EDGE 0.15 / EDGE2 0.5, INC 0.2 / RED 0.1, velikost 200, pásmo ±100; (b) **take-replace:** pokud spread == 1, |pred| > `TAKE_TH` 0.85 a od posledního take uplynulo ≥ `TAKE_COOLDOWN_US` 200 ms: zrušit naše pasivní kotace na straně take (`TAKE_OVERSUB`) a poslat IOC na touch s objemem min(200, volná kapacita pásma).
- **Kauzalita:** pouze snapshot, `trades` od posledního callbacku a vlastní historie. Výzkumná kopie [gpol.py](research/track-g/gpol.py) obsahuje navíc `MIX` (přimíchání skutečného budoucího pohybu z observer pásky) jen pro měření stropu. Vítězný [strategy.py](strategy.py) MIX ani čtení souborů neobsahuje; importuje pouze `math`, `simulator.models` a `simulator.strategy`.
- **Proč dřívější takes selhávaly (E7, stopa G G2–G4):** střílely i při spreadu ≥ 2 (IOC stojí ≥ 1 tick) a vlastní pasivní kotace na stejné straně blokovaly kapacitu, takže IOC byl malý.
- **Ablace (stopa G, train c/b, MIX 0):** HB1 117 003 / 113 042 → jen parametry E4 (= HB2-fairk) 122 593 / 115 809 → + take-replace 137 110 / 131 521. Na celé pásce je G = HB2-fairk + jediný mechanismus.
- **Citlivost (stopa G, train a+b+c):** TAKE_TH 0.80 / 0.85 / 0.90 → 399 736 / 399 905 / 396 742. FAIR_K 0.6 / 0.9 → 398 173 / 401 013. Latence 3 ms c 139 751, 10 ms c 133 337 (HB1 při 10 ms 112 798).
- **Neúspěšné varianty stopy G** (flip controller −53 %, limity zásob −10 %, takes při spreadu 2, posunutý IOC, ponechání kotace na čele fronty místo take a další) jsou v [ledger.md](research/track-g/ledger.md) a [SUMMARY.md](research/track-g/SUMMARY.md). Surové výsledky jsou v [results.jsonl](research/track-g/results.jsonl). Harness stopy ([run.py](research/track-g/run.py)) importuje `research/harness.py` z větve push-1m a z main samostatně neběží.
- **Kdy selhává:** zisk z take stojí na kalibraci chvostu předpovědi. Na staré pásce (jiný režim) take skoro nestřílí (296 IOC za 5 750 s proti ~900/h na Round 1) a výsledek je mírně horší než HB2-fairk. Práh je nutné přeladit pro každou novou předpověď. Lokální simulátor nemodeluje reakci trhu na naše takes; PDF tvrdí shodu se skórovacím simulátorem, ale shoda s nasazeným serverem není ověřená.

## 3. Výsledky

### Evidence mimo runner (audit 2026-11-07, větev `t3/round1-pnl-validation-audit`)

Audit `r1-20261107-154000z-pnl-validation-audit` přehrál zmrazené soubory nativním enginem s resetem stavu na začátku každého úseku (`evaluate.py` na té větvi). Jde o stejná nastavení jako runner, ale ne o runner záznam. Celá páska **zahrnuje rezervovaný test `[9600 s, konec)`**, takže test je pro G i HB2-fairk otevřený (viz hlášená expozice v [ROUND1_SPLITS](../ROUND1_SPLITS.cs.md)).

| Kandidát | Celá páska | Train (souvislý) | Validation | Penalizace celá | Fills / objem celá |
| --- | ---: | ---: | ---: | ---: | --- |
| **G** | **660 744.45** | **400 090.30** | **133 309.90** | 1 252.55 | 23 843 / 2 374 740 |
| HB2-fairk | 576 857 | 348 624 | 115 741 | 150 | 20 926 / 2 056 558 |
| HB1 | 559 974 | 336 372 | 114 846 | 150 | 23 548 / 2 220 788 |

- **Nezávislá kontrola enginu:** celá páska G na Python referenci (`QMINERS_PYTHON=1`) dala PnL 660 744.45, cash −340 903, inventář 100, 23 843 fills, objem 2 374 740, 3 014 IOC takes. To je přesně shodné s nativním během. Účetnictví sedí: −340 903 + 100 × 10 029 − 1 252.55. Úsek 7200–7800 s se také shoduje přesně (32 106).
- **Stabilita:** G porazila HB1 ve všech 10 dvacetiminutových blocích celé pásky (poměr 1.10–1.31). Validation 7200–8400 / 8400–9600 s: G 65 603 / 67 707, HB1 56 189 / 58 657.
- **Stará páska `dd4e00` (celá, 5 750 s, nativně):** G 273 555 (296 takes, 14 052 lotů), HB2-fairk 276 670, HB1 270 020. **G je −1.1 % proti HB2-fairk.**

### Runner běhy (2026-11-07 16:16–16:33 UTC, nativní engine, `claude-opus-5-5` / `high`)

Runner reprodukoval audit na Round 1 přesně.

| Kandidát | R1 train | R1 validation | DD val (vzork.) | Penalizace train / val | Stará páska train / validation / check | Stará páska součet |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| **G (C001)** | **400 090.3** ([run](../runs/20261107T161644069347Z-29306c2a21c1/outcome.json)) | **133 309.9** ([run](../runs/20261107T161835176621Z-62874a75e17e/outcome.json)) | 486 | 634.7 / 262.1 | 137 707 / 70 423 / 68 798 | 276 928 |
| HB2-fairk | 348 624 ([run](../runs/20261107T161937283915Z-d8b5c41634e3/outcome.json)) | 115 741 ([run](../runs/20261107T162123584797Z-31565485cc76/outcome.json)) | 621 | 0 / 50 | 139 688 / 70 812 / 70 192 | **280 692** |
| HB1 | 336 372 ([run](../runs/20261107T162239543422Z-a77d4596d1b3/outcome.json)) | 114 846 ([run](../runs/20261107T162418045601Z-82e7a2a08559/outcome.json)) | 567 | 50 / 50 | 136 550 / 69 283 / 67 098 | 272 931 |

Běhy na staré pásce: G [train](../runs/20261107T162514165788Z-bd49ee9c60c1/outcome.json) · [validation](../runs/20261107T162603696069Z-5e95836cca30/outcome.json) · [check](../runs/20261107T163040359930Z-c8da604e7904/outcome.json); HB2-fairk [train](../runs/20261107T162655357247Z-462b184763af/outcome.json) · [validation](../runs/20261107T162752627183Z-f9263cdb10e5/outcome.json) · [check](../runs/20261107T163140465691Z-43538ed0e91d/outcome.json); HB1 [train](../runs/20261107T162843973180Z-f7f0f3f14798/outcome.json) · [validation](../runs/20261107T162940496714Z-07234ac7d35d/outcome.json) · [check](../runs/20261107T163236475980Z-24e5c3b116bb/outcome.json).

První pokus o `check` z train běhu runner odmítl (`Proceed train -> validation -> check`) a nezaložil žádný záznam. Check se pak spustil správně `--from` validation běhu.

- **Round 1:** G vede na train (+51 466 vs HB2-fairk, +14.8 %) i validation (+17 569, +15.2 %). Penalizace je < 0.5 % PnL a vzorkovaný propad na validation je nejnižší ze tří.
- **Stará páska:** G prohrává s HB2-fairk na všech třech splitech (−1 981 / −389 / −1 394, součet −1.34 %, poměr 0.9866) a vyhrává nad HB1 na všech třech. Kritérium ≥ 0.98 je splněné těsně.

### Závěr a rozhodnutí

- **Kritérium hypotézy je splněné** na obou Round 1 splitech i na staré pásce (0.9866 ≥ 0.98). Hypotéza byla zapsána až po známých výsledcích, takže splnění je slabší důkaz než předregistrovaný test.
- **Rozhodnutí: `pending`, povýšení do `strategies/` odloženo.** Navazující experiment `r1-20261107-164500z-take-replace-pareto` hledá na stejné ose riziko vs PnL méně agresivní nastavení (vyšší práh, take jen při flipu, delší cooldown). Povýšit se má až vybraný bod, ne nutně tento soubor.
- Podpořeno: na jednom dni Round 1 zisk na neladěné validation (+16 % vs HB1, +15 % vs HB2-fairk), rovnoměrně v čase. Číslo 660k není artefakt enginu.
- Nepodpořeno: přenos na jiný režim trhu. Na staré pásce je efekt neutrální až mírně záporný, protože předpověď fitnutá na Round 1 tam nemá dost silný chvost.
- Další pokus: práh take odvozený online z průběžné kalibrace předpovědi (např. realizovaný 1s pohyb v binech `pred` za posledních N minut), aby se take sám vypínal tam, kde předpověď nefunguje. Ověřit na `dd4e00` a Round 1 train.

### Průběžné pokusy

| UTC / run / commit | Člen / model / effort | Co jsme zkusili | Výsledek |
| --- | --- | --- | --- |
| 15:07–15:54 / `/tmp/push1m/G` | Dominik Huml / `claude-opus-5-5` / `xhigh` | Stopa G: G0–G18, třídy politik při MIX 0 / 0.2 / 1 | Vítěz take-replace s1 TH 0.85 + E4, train 399 905 (+19 % vs HB1); viz [ledger](research/track-g/ledger.md) |
| 15:50–15:57 / audit | Codex `gpt-6.1-sol` (auditní vlákno) | Full / validation / train G, HB2-fairk, HB1 | Tabulka výše |
| 16:05–16:20 / `/tmp/g-audit` | Dominik Huml / `claude-opus-5-5` / `high` | Python parita, 20min bloky, stará páska | Parita přesná, 10/10 bloků, stará páska −1.1 % vs HB2-fairk |
| 16:16–16:33 / runner (15 běhů; 3 odmítnuté pokusy bez záznamu) | Dominik Huml / `claude-opus-5-5` / `high` | G, HB2-fairk, HB1: R1 train/validation, stará páska train/validation/check | Viz Runner běhy; kritérium splněno |
