# r1-20261107-131000z-modify-shrink-pull — Stažení ohrožené strany zmenšením objednávky místo zrušení

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T131437533803Z-8cf46b665f5c](../runs/20261107T131437533803Z-8cf46b665f5c/outcome.json) | r1-20261107-131000z-modify-shrink-pull-B1 | — | 362e8208 / train | Dokončeno | 248473 | 1017 | 0 |
| [20261107T131437537553Z-780f6b3e63d1](../runs/20261107T131437537553Z-780f6b3e63d1/outcome.json) | r1-20261107-131000z-modify-shrink-pull-S0 | — | 362e8208 / train | Dokončeno | 247435 | 1069 | 0 |
| [20261107T131437542114Z-f090920f9ade](../runs/20261107T131437542114Z-f090920f9ade/outcome.json) | r1-20261107-131000z-modify-shrink-pull-S50 | — | 362e8208 / train | Dokončeno | 247099 | 993 | 0 |
| [20261107T131437542271Z-e0604f396d7f](../runs/20261107T131437542271Z-e0604f396d7f/outcome.json) | r1-20261107-131000z-modify-shrink-pull-B0 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-131000z-modify-shrink-pull / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-131000z-modify-shrink-pull` |
| Vytvorené | 2026-11-07 13:10 UTC |
| Parent | [alpha-mm-combos](../r1-20261107-125300z-alpha-mm-combos/README.md) A2/P05 (`strategy_r2.py`), predikce z [ridge-mid-signal](../r1-20261107-125300z-ridge-mid-signal/README.md) |
| Baseline | Nově změřené na sloučeném enginu: B0 = C001 chování (všechny flagy vypnuté), B1 = A2 (pull θ 0.5 se zrušením). Staré běhy nejsou porovnatelné, protože se změnil zdroj simulátoru. |

## 1. Hypotéza

**Pokud maker při |pred| > 0.5 ticku ohroženou objednávku pouze zmenší přes `modify` (zachovává prioritu ve frontě), místo aby ji zrušil, pak v posledních 40 min train vydělá víc než B1, protože si ponechá část místa ve frontě a stále sníží toxické fills.**

- Mechanismus: v alpha-mm-combos stálo samotné rušení ~8 k (ztráta fronty), směr predikce přinesl ~11 k.
- Kandidáti (pevné předem): S0 – zmenšit na 1 lot; S50 – zmenšit na polovinu zbytku (min 1). Během signálu se na ohrožené straně neposílají nové objednávky; po jeho skončení se kapacita doplní novou objednávkou jako u C001.
- Kritérium: PnL bloků 5–6 (80–120 min train) S0 nebo S50 > B1; penalty 0; cap ±100; runtime ≤ 900 s. Zároveň B1 − B0 má odpovídat dřívějšímu rozdílu (+3 246) jako kontrola parity enginu.
- Data: Round 1 train, nic dalšího.

## 2. Čo funguje a ako to funguje

- [strategy.py](strategy.py): kopie `strategy_r2.py` z alpha-mm-combos + `pull_action="shrink"` a `shrink_frac`. Při signálu se ohrožené objednávky zmenší přes `modify` na `max(1, floor(zbytek·frac))`; rezervace kapacity drží starou velikost až do `MODIFIED`; během signálu se na ohrožené straně neposílá nic nového.
- Životní cyklus: `REJECTED` po `ACCEPTED` = odmítnutý modify, objednávka zůstává živá se svým zbytkem; `REJECTED` bez `ACCEPTED` = odmítnutý send, objednávka se zahodí. (Původní kód by živou objednávku při odmítnutém modify ztratil ze sledování.)
- [test_strategy.py](test_strategy.py): 4 testy – vynucený signál vede k modify místo cancel, žádný duplicitní modify ani nový send na ohrožené straně, rezervace do potvrzení; režim cancel beze změny; odmítnutý modify vs odmítnutý send; fill během čekajícího modify započten jednou. PASS.
- Engine: sloučený `main` s nativním backendem, ale bez kompilace → Python reference. B0/B1 přesně reprodukují dřívější C001/A2 (245 851 / 248 473) → parita enginu potvrzena.

## 3. Výsledky po spustení

Round 1 train, 13:14 UTC, [compare-train.md](compare-train.md), [diagnostics-train.json](diagnostics-train.json).

| Kandidát | Run | Celý train | b5+b6 | Δ b5+b6 vs B1 | Fills / objem | Markout 1 s / 10 s | Penalty |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: |
| B0 (C001) | [`…e0604f396d7f`](../runs/20261107T131437542271Z-e0604f396d7f/outcome.json) | 245 851 | 85 608 | −3 246 | 17 800 / 1 571 277 | 0.128 / 0.145 | 0 |
| B1 (A2 cancel) | [`…8cf46b665f5c`](../runs/20261107T131437533803Z-8cf46b665f5c/outcome.json) | 248 473 | 88 854 | — | 16 108 / 1 455 840 | 0.149 / 0.160 | 0 |
| S0 shrink na 1 lot | [`…780f6b3e63d1`](../runs/20261107T131437537553Z-780f6b3e63d1/outcome.json) | 247 435 | 88 874 | +20 | 18 029 / 1 447 410 | 0.148 / 0.160 | 0 |
| S50 shrink na polovinu | [`…f090920f9ade`](../runs/20261107T131437542114Z-f090920f9ade/outcome.json) | 247 099 | 88 430 | −424 | 18 064 / 1 451 210 | 0.147 / 0.159 | 0 |

### Záver a rozhodnutie

- Formálně S0 > B1 o 20 (0,02 %), což je v šumu; na celém train je S0 pod B1 a S50 pod B1 v obou metrikách. Hypotéza, že zachování fronty přes modify přidá hodnotu, **není podpořena**: zmenšení ≈ zrušení.
- Vysvětlení (nepotvrzené): zachovaný zbytek stojí na čele fronty právě před predikovaným nepříznivým pohybem, takže priorita, kterou drží, je ta toxická; nová kapacita po signálu jde stejně na konec fronty.
- [Validation](../r1-20261107-131000z-maker-validation-pair/README.md) navíc ukázala, že celá rodina „pull“ (A2) nepřidává nad C001. Rozhodnutí: `archive`. Znovupoužitelné: korektní obsluha `modify`/`REJECTED` a testy.
