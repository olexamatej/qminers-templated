# r1-20261107-164500z-take-replace-pareto — Pareto front take-replace G: zisk × riziko × agresivita

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · claude-opus-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T164233728085Z-2a537b6b75a5](../runs/20261107T164233728085Z-2a537b6b75a5/outcome.json) | r1-20261107-164500z-take-replace-pareto-GCALM | Dominik Huml · claude-opus-5-5 · high | 362e8208 / train | Dokončeno | 397646 | 685 | 524.3 | legacy-single-window-v1 / fit=unknown / plan=unknown | 1 account; 120 min; seconds [0.008661,7200); flat-cold-start-market-history-eof-drain-v1 | — | 3313.72 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | samostatný replay úseku; PnL celkem ve sloupci vlevo |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r1-20261107-164500z-take-replace-pareto / Round 1 |
| Člen týmu / model / reasoning effort | Dominik Huml / `claude-opus-5-5` / `high` |
| Větev | `experiments/r1-20261107-164500z-take-replace-pareto` |
| Vytvořeno / aktualizováno | registrace 2026-11-07 ~16:40 UTC |
| Parent a zdroje | [r1-20261107-151500z-take-replace](../r1-20261107-151500z-take-replace/README.md) (kandidát G, [strategy.py](../r1-20261107-151500z-take-replace/strategy.py) SHA-256 `789af5578a7263c87ea8512d464797de083825e2d17347ae8a1eb5aeee5cd85d`, třída `HybridTakeReplace`); surová data stopy G [results.jsonl](../r1-20261107-151500z-take-replace/research/track-g/results.jsonl) |
| Baseline | HB2-fairk [baseline_hb2_fairk.py](../r1-20261107-151500z-take-replace/baseline_hb2_fairk.py) (SHA-256 `60cea75457ac10957dd64f1a0b46f2e0eef4f392b17d9cff2494d3b32ae4f6be`), ve stejném scénáři |
| Výzkumný kód | [research/gstress.py](research/gstress.py) (kopie G + stresové flagy, neodevzdává se), sweep [research/pareto.py](research/pareto.py), surové výsledky [research/results.jsonl](research/results.jsonl) |

## 1. Hypotéza

Zapsáno před sweepem. Parametry G (TAKE_TH 0.85, TAKE_MAX 200, cooldown 200 ms, takes i do nové expozice) byly zvoleny čistě na zisk na Round 1 train. **Pokud zvedneme práh take, zmenšíme take nebo povolíme jen takes, které neotevírají novou expozici, pak získáme bod s nižší agresivitou a menší ztrátou proti HB2-fairk ve stresových scénářích, při zisku na train do 1 % pod G, protože okrajové takes těsně nad prahem mají nejmenší očekávaný zisk a nejvíc trpí přeceněnou předpovědí, latencí a jiným režimem trhu.**

- Validation i test Round 1 už jsou pro G viděné (audit parenta). Výběr bodu proto stojí jen na train oknech a stresových scénářích, ne na validation ani testu.
- **Zisk:** součet PnL na Round 1 train oknech a `[0,2400 s)`, b `[2400,4800 s)`, c `[4800,7200 s)`. Každé okno má resetovaný účet i strategii, kniha je přehraná z prefixu bez callbacků.
- **Riziko:** nejhorší rozdíl PnL(konfigurace) − PnL(HB2-fairk) přes stresové scénáře, reportuje se i průměr:
  1. stará páska `dd4e00`, každý registrovaný split train / validation / check zvlášť;
  2. přeceněná předpověď: `pred × 1.3` a `pred × 1.6` **jen v rozhodnutí o take** (`TAKE_PRED_MULT`), kotování beze změny; baseline je HB2-fairk nominálně (takes nemá);
  3. latence 10 ms (baseline HB2-fairk také 10 ms);
  4. tok ×2: podepsané součty toku ×2 před `tanh` (`FLOW_MULT`), baseline HB2-fairk se stejným flagem.
  Stresy 2–4 se měří na Round 1 train a+b+c (stejný horizont jako zisk). Konfigurace „vypnuto“ je HB2-fairk, riziko 0 z definice.
- **Agresivita** (vedlejší osa): počet takes, objem takes (vyplněné loty) a podíl objemu takes na celkovém objemu, na train a+b+c nominálně.
- **Mřížka:** `TAKE_TH` ∈ {0.85, 0.95, 1.05, 1.2, 1.4, 1.7} × `TAKE_MAX` ∈ {100, 200} × `TAKE_TH_INC` ∈ {0, 9} + vypnuto. `TAKE_TH_INC 9` = take jen když zmenší |inventory| nebo ji přetočí. Navíc explicitně **G-calm** = TH 0.9 + INC 9 + cooldown 500 ms a G-calm s TAKE_MAX 100. Pokud zbude čas, osa cooldown {200, 500 ms} jen kolem bodu zlomu.
- **Pruning (stanoveno předem):** fáze 1 pro všechny konfigurace = Round 1 okno c + `old_check`. Konfigurace X vypadne, pokud existuje Y s PnL_c(Y) ≥ PnL_c(X) + 1 000, Δold_check(Y) ≥ Δold_check(X) a objemem takes na c ≤ objem X. Vždy zůstává G, G-calm (obě) a vypnuto. Fáze 2 pro přeživší = stresy na oknu c (pm13, pm16, lat10, flow2); stejné pravidlo dominance s nejhorším Δ přes c-stresy a old_check místo Δold_check. Fáze 3 pro přeživší = zbytek (okna a, b ve všech scénářích, old_train, old_val).
- **Výběr bodu zlomu (stanoveno předem):** z Pareto frontu (zisk × nejhorší Δ) vyber bod s nejnižším objemem takes, jehož zisk ≥ zisk(G) − 1 % a nejhorší Δ ≥ nejhorší Δ(G). Pokud žádný není, zůstává G. Pro kontrolu reportuji i geometrický knee (největší vzdálenost od úsečky vypnuto → nejziskovější bod v normalizovaných osách).
- **Validation:** nejvýš 1–2 vybrané body přes runner (týmový limit 12 unikátních konfigurací na validation). Validation slouží jen jako potvrzení, ne k výběru, a pro G není slepá.
- Nastavení: nativní engine, `public_depth 20`, latence 5 ms (stres 10 ms), `max_position 100`, `max_potential_position 1000`, penalizace 10 000/s, bez poplatků, sweep bez logů.
- **Parita (podmínka platnosti):** `gstress.py` s vypnutými flagy musí dát G přesně c = 137 110 a b = 131 521 (stopa G) a s `TAKE_TH 0` přesně PnL `baseline_hb2_fairk.py`.

## 2. Co funguje a jak

- G-calm mění jen tři defaulty G: `TAKE_TH` 0.85 → **0.9**, `TAKE_TH_INC` 0 → **9** (take jen když zmenší |inventory| nebo ji přetočí) a `TAKE_COOLDOWN_US` 200 → **500 ms**. Kotování, předpověď a `TAKE_MAX 200` zůstávají. Soubor [strategy_gcalm.py](strategy_gcalm.py) (SHA-256 `6b982caf7c723445e1144a92f5cd9fb10a9492b0bc55a267402555df548af8d3`, třída `HybridTakeReplace`) vznikl skriptem [make_variant.py](research/make_variant.py), který ověřuje, že diff proti G obsahuje jen tyto řádky.
- Stresové flagy jsou jen ve výzkumné kopii [gstress.py](research/gstress.py): `TAKE_PRED_MULT` násobí `pred` pouze v rozhodnutí o take, `FLOW_MULT` násobí podepsané součty toku před `tanh` (`log1p(vol1s)` beze změny).
- **Parita (ověřeno):** `gstress.py` s vypnutými flagy = G přesně (okno c 137 109.97, b 131 521); s `TAKE_TH 0` = `baseline_hb2_fairk.py` přesně (c 122 593, old_check 70 192, stejný objem). `strategy_gcalm.py` = výzkumná kopie s parametry G-calm přesně (c 135 889.37, b 132 142). Zisk G (399 905 / 1 835 takes / 224 132 lotů) a flip-only (400 019 / 1 665 / 217 367, penalizace 574) přesně odpovídají stopě G.
- Proč to funguje (vysvětlení, neověřené kauzálně): nejhorší scénář je vždy přeceněná předpověď `pred × 1.6`. Efektivní práh G pak klesne na 0.53, v pásmu, kde stopa G viděla ztrátový chvost take. Vyšší práh a takes jen proti pozici tuto ztrátu zhruba půlí, nominálně ubírají okrajové takes s malým ziskem.

## 3. Výsledky

### Změna protokolu (časový limit)

Po fázi 1 uživatel uvolnil CPU, takže jsem pustil plný grid na 8 workerech. Kvůli termínu (~21 min) jsem ho po 119/484 bězích zastavil. **Zisk a+b+c a old_check jsou spočítané pro všech 27 konfigurací mřížky.** Plné stresy jsem dopočítal jen pro 7 klíčových bodů (vypnuto, G, flip-only, G-calm 200/100, TH 0.95, TH 1.05; ostatní jsou buď identické s HB2-fairk — TH ≥ 1.4 nominálně nestřílí — nebo zřetelně dominované už na zisku a old_check, např. všechny `TAKE_MAX 100`). **Stresy Round 1 (pred ×1.3/×1.6, latence 10 ms, tok ×2) jsou jen na oknu c, ne na a+b+c**; stará páska na všech třech splitech. Osa cooldown kolem bodu zlomu ani rozšíření TH 0.9/1.0 nedoběhly ([cfg_ext_th.json](research/cfg_ext_th.json), not run).

### Pareto front (riziko = nejhorší Δ vs HB2-fairk přes 7 stresů, ● = na frontu)

| Bod | Front | Zisk a+b+c | Δ vs G | Nejhorší Δ (scénář) | Průměr Δ | Δ old tr/val/chk | Δ pm1.3 / pm1.6 | Δ lat10 | Δ flow×2 | Takes | Objem takes | Podíl | Penalizace |
| --- | :-: | ---: | ---: | --- | ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| TH 0.85 · MAX 200 · INC 9 | ● | 400 019 | +113 | -29 880 (pm16_c) | -1 384 | -1 297 / -281 / -1 366 | +762 / -29 880 | +15 625 | +6 752 | 1 665 | 217 367 | 15.3% | 574 |
| TH 0.85 · MAX 200 · INC 0 **(G)** |  | 399 905 | +0 | -33 992 (pm16_c) | -2 369 | -1 981 / -389 / -1 394 | -701 / -33 992 | +14 896 | +6 976 | 1 835 | 224 132 | 15.7% | 635 |
| TH 0.9 · MAX 200 · INC 9 · CD 500 ms **G-calm** | ● | 397 381 | -2 525 | -14 959 (pm16_c) | +1 818 | -370 / -128 / -1 039 | +6 866 / -14 959 | +13 459 | +8 897 | 1 224 | 157 508 | 11.4% | 524 |
| TH 0.95 · MAX 200 · INC 0 | ● | 388 945 | -10 961 | -13 319 (pm16_c) | +2 046 | -695 / -89 / -181 | +7 879 / -13 319 | +11 138 | +9 588 | 945 | 109 483 | 8.2% | 524 |
| TH 0.9 · MAX 100 · INC 9 · CD 500 ms **G-calm** |  | 374 063 | -25 842 | -15 136 (pm16_c) | -1 132 | -716 / -165 / -1 188 | +105 / -15 136 | +7 054 | +2 124 | 1 208 | 91 399 | 7.0% | 100 |
| TH 1.05 · MAX 200 · INC 0 | ● | 370 518 | -29 387 | -678 (pm16_c) | +3 888 | +82 / +9 / -100 | +11 576 / -678 | +6 726 | +9 599 | 369 | 42 400 | 3.3% | 50 |
| vypnuto (HB2-fairk) | ● | 348 302 | -51 603 | +0 (-) | +0 | +0 / +0 / +0 | +0 / +0 | +0 | +0 | 0 | 0 | 0.0% | 0 |

Graf: [pareto.svg](pareto.svg). Surová data: [research/results.jsonl](research/results.jsonl), souhrn [pareto_summary.json](research/pareto_summary.json).

Zisk a old_check celé mřížky (27 konfigurací): TAKE_MAX 100 stojí 19–29k zisku bez zlepšení old_check; TH 1.2 dává ~351k (35–39 takes); TH 1.4 a 1.7 na Round 1 train nevystřelí ani jednou (= HB2-fairk 348 302). INC 9 proti INC 0 při stejném TH a MAX mění zisk o ±1k a snižuje takes o 7–10 %.

### Bod zlomu

- **Zvoleno: G-calm (TH 0.9 · INC 9 · cooldown 500 ms · MAX 200).** Vybralo ho předem stanovené pravidlo (nejnižší objem takes na frontu se ziskem ≥ 99 % G a nejhorší Δ ≥ G) i geometrický knee.
- Proti G: zisk **−2 525 (−0.6 %)**, nejhorší Δ **−14 959 místo −33 992** (pm16 na c), průměrné Δ přes stresy **+1 818 místo −2 369**, objem takes **157 508 místo 224 132 (−30 %)**, takes 1 224 místo 1 835, podíl takes 11.4 % místo 15.7 %, penalizace 524 místo 635, old tape všechny tři splity lepší než G.
- Flip-only TH 0.85 (bez delšího cooldownu) je nejziskovější bod frontu (+113 vs G) s lepším worst (−29.9k), ale skoro stejnou agresivitou jako G. TH 0.95 má podobné riziko jako G-calm za −11k zisku. TH 1.05 je skoro bez rizika (worst −678), stojí ale 29k zisku.

### Validation (runner, není slepá)

Validation `[7200,9600 s)` Round 1 **už pro G ani HB2-fairk není slepá**; slouží jen k potvrzení, výběr na ní nestál. Jeden bod (G-calm) = 1 nová unikátní konfigurace do týmového limitu 12.

| Bod | Validation PnL | vs G | vs HB2-fairk | Penalizace | Takes / objem takes | Zdroj |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| G-calm `strategy_gcalm.py` | **128 410.90** | **−3.7 %** (−4 899) | +10.9 % | 312.10 | 416 / 52 747 | in-process nativní engine, stejné nastavení, reset na začátku úseku ([validation_inprocess.jsonl](research/validation_inprocess.jsonl)) |
| G | 133 309.90 | — | +15.2 % | — | — | audit parenta |
| HB2-fairk | 115 741 | −13.2 % | — | — | — | audit parenta |

Runner záznam (candidate `r1-20261107-164500z-take-replace-pareto-GCALM`, train → `--from` validation) byl v okamžiku uzavření reportu ještě spuštěný; jeho výsledek se objeví v generované části po `catalog --write` a má přednost před in-process číslem. **G-calm na validation ztrácí proti G víc (−3.7 %) než na train (−0.6 %).** Nominální zisk tedy G-calm stojí víc, než ukázal train; výhoda je v riziku a agresivitě, ne v PnL.

### Závěr a rozhodnutí

- Hypotéza **podpořena** na train + stresech: existuje bod s ≤ 1 % ztrátou zisku, lepším nejhorším případem a nižší agresivitou než G.
- **Doporučení:** G-calm [strategy_gcalm.py](strategy_gcalm.py), pokud tým preferuje nižší agresivitu a zhruba poloviční ztrátu při přeceněné předpovědi; za cenu −0.6 % zisku na train a −3.7 % na (neslepé) validation. Pokud rozhoduje čistě nominální PnL, zůstává G. Žádný submit nebyl proveden.
- Neověřeno: stresy Round 1 na oknech a, b; cooldown osa; jemnější TH 0.9/1.0 v kombinaci INC 0/9; validation není slepá (G i HB2-fairk na ní byly přečteny); výsledky jsou z jednoho dne Round 1 a jedné staré pásky.

### Průběžné pokusy

| UTC / run / commit | Člen / model / effort | Co jsme zkusili | Výsledek |
| --- | --- | --- | --- |
| 16:25–16:40 | Dominik Huml / `claude-opus-5-5` / `high` | Registrace, výzkumná kopie, harness, parita | Parita přesná |
| 16:32–16:41 | Dominik Huml / `claude-opus-5-5` / `high` | Grid 27 konfigurací: zisk a+b+c + old_check (zastaveno 119/484) | Tabulka výše |
| 16:42–16:46 | Dominik Huml / `claude-opus-5-5` / `high` | Stresy 7 klíčových bodů (c-only), G-calm soubor + parita, runner train/validation | G-calm zvolen |
