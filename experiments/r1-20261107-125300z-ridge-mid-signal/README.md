# r1-20261107-125300z-ridge-mid-signal — Kauzální ridge predikce mid z L1/L3 knihy a toku

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-125300z-ridge-mid-signal / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-125300z-ridge-mid-signal` |
| Stav / rozhodnutie | `planned` / `pending` |
| Vytvorené / aktualizované | 2026-11-07 12:53 UTC |
| Parent a zdroje | Kampaň S09 (QI touch), S10 (více cen), S11 (event OFI), S12 (agresivní objem), S13/S14 (momentum/návrat) – zde jako jeden společný lineární model, ne jejich samostatné scany. Vstupy pro [alpha-mm-combos](../r1-20261107-125300z-alpha-mm-combos/README.md). |
| Baseline | Nulový prediktor; jednorozměrné OLS jen na `qi1` (fit na stejném fit bloku) |
| Experimentálny / povýšený kód | `record.py`, `fit.py` na větvi / none |

## 1. Hypotéza

**Pokud lineární ridge model z kauzálních příznaků knihy a toku předpovídá změnu mid za h, pak na pozdějším bloku train dosáhne out-of-sample R² > 0 a vyšší korelace než samotné `qi1`, protože OFI, multi-level imbalance a tok nesou informaci nad rámec L1 imbalance.**

- Cíl: `y_h = mid(t+h) − mid(t)` v tickách, mid = (best market bid + best market ask)/2 as-of (poslední stav ≤ čas), h ∈ {0.2 s, 1 s, 5 s}. Mřížka 100 ms. Primární horizont pro obchodování: **1 s**.
- Příznaky v čase t (pouze stav ≤ t, vypočtené online stejným kódem, jaký použije strategie): `qi1` L1 queue imbalance; `qi3` imbalance přes 3 nejlepší ceny na stranu; `spread`; `micro` = `qi1·spread/2`; `ofi` event L1 OFI (správná znaménka podle CORE §OFI) exponenciálně tlumené, poločas 1 s, děleno průměrnou L1 hloubkou; `flow` znaménkový market–market objem (ask maker = agresivní buy), tlumený 1 s, stejně normalizovaný; `ret1`, `ret5` = mid(t) − mid(t−1 s / t−5 s).
- Protokol: pouze Round 1 train. Fit na `[start, 80 min)` od začátku train, hodnocení na `[80 min, 120 min)`. Purge: vzorky fitu, jejichž `t+h` ≥ 80 min, se vyřadí. Standardizace a ridge (alpha = 1.0 na standardizovaných příznacích, bez gridu) pouze na fit bloku. Validation/test zavřené.
- Kritérium: na hodnoticím bloku pro h = 1 s ridge OOS R² > 0 **a** korelace(pred, y) > korelace OLS-`qi1`. Reportovat všechny tři horizonty, počty vzorků a koeficienty. Jinak hypotéza vyvrácena; koeficienty se i tak předají do alpha-mm-combos jako předem zmrazené.

## 2. Čo funguje a ako to funguje

planned; not run.

## 3. Výsledky po spustení

not run
