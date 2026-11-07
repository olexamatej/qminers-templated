# r1-20261107-125300z-alpha-mm-combos — Market making s predikcí ceny a kombinace

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-125300z-alpha-mm-combos / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-125300z-alpha-mm-combos` |
| Stav / rozhodnutie | `planned` / `pending` |
| Vytvorené / aktualizované | 2026-11-07 12:53 UTC |
| Parent a zdroje | [inventory-mm-audit](../r1-20261107-123100z-inventory-mm-audit/README.md) C001; predikce z [ridge-mid-signal](../r1-20261107-125300z-ridge-mid-signal/README.md) (koeficienty zmrazené z fit bloku `[0, 80 min)`). Kampaň T21 (imbalance filtr), T22 (OFI filtr), R27 (velikost/ladder), R31 (náhodný filtr) – zde nezávislý pokus, vlastnictví uzlů nepřebírá. |
| Baseline | C001 InventoryMarketMaker, run [`20261107T123523886847Z-e23134dc6c55`](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json), stejný dataset/split/engine/prostředí; no-trade [`…481792756873`](../runs/20261107T123523886770Z-481792756873/outcome.json) |
| Experimentálny / povýšený kód | `strategy.py` na větvi / none |

## 1. Hypotéza

**Pokud C001 maker použije kauzální predikci mid za 1 s k posunu kotací, stažení ohrožené strany nebo k IOC výstupu z pozice, pak na posledních 40 min train (mimo fit predikce) vydělá víc než C001 se stejným risk capem ±100, protože se vyhne fillům těsně před nepříznivým pohybem.**

Jedna standalone strategie `AlphaMarketMaker` s flagy; `pred` = ridge predikce z ridge-mid-signal vložená jako literály. Kandidáti (parametry předem pevné, žádné ladění podle výsledků):

| Kandidát | Mechanismus | Parametry |
| --- | --- | --- |
| A0 | Reimplementace C001 v nové třídě (kontrola parity) | lot 200, cap 100, improve 1, edge 0.5 |
| A1 alpha-skew | fair = mid + `k`·pred | k = 1.0 |
| A2 alpha-pull | nekotovat/zrušit bid při pred < −θ, ask při pred > +θ | θ = 0.5 ticku |
| A3 ladder | kapacita rozdělená: 50 lotů na ceně kotace + 50 lotů o 1 tick hlouběji | lot 50, 2 úrovně |
| A4 taker exit | při \|inv\| ≥ 50 a pred proti pozici ≥ spread: IOC na protější touch, max \|inv\| | — |
| C12 | A1 + A2 | |
| C123 | A1 + A2 + A3 | |
| C1234 | A1 + A2 + A3 + A4 | |

- Kritérium (primární): součet PnL bloků 5–6 (80–120 min train, mark-to-market z `pnl.csv`) > C001 (40 757 + 44 851 = **85 608**), penalty 0, cap ±100 zachován, runtime ≤ 900 s. Sekundárně celý train (obsahuje fit blok predikce → in-sample, jen informativně), 1s/10s markout, objem.
- Ablace: A0 vs C001 ověří parity; A1/A2/A3/A4 samostatně oddělují efekt; pokud A2 projde, doplní se náhodný pull se stejnou mírou stažení (R31) jako nový kandidát s odkazem na tento výsledek.
- Data: Round 1 train only, validation/test zavřené.

## 2. Čo funguje a ako to funguje

planned; not run.

## 3. Výsledky po spustení

not run
