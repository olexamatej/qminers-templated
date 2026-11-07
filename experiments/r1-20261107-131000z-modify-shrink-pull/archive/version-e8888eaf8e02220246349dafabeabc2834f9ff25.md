# r1-20261107-131000z-modify-shrink-pull — Stažení ohrožené strany zmenšením objednávky místo zrušení

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-131000z-modify-shrink-pull / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-131000z-modify-shrink-pull` |
| Stav / rozhodnutie | `planned` / `pending` |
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

planned; not run.

## 3. Výsledky po spustení

not run
