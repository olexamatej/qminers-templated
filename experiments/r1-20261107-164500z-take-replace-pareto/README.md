# r1-20261107-164500z-take-replace-pareto — Pareto front take-replace G: zisk × riziko × agresivita

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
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

Navrženo, zatím neověřeno. Mechanismus G je popsaný v parent reportu. Zde se mění jen parametry take a přidávají se výzkumné stresové flagy v kopii.

## 3. Výsledky

not run

### Průběžné pokusy

| UTC / run / commit | Člen / model / effort | Co jsme zkusili | Výsledek |
| --- | --- | --- | --- |
| 16:25–16:40 | Dominik Huml / `claude-opus-5-5` / `high` | Registrace, výzkumná kopie, harness | not run |
