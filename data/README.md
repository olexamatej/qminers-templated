# Event tapes a tréningové snímky

## Event features and pattern lifecycles

The [tape toolbox](../tools/tape_toolbox.md) builds train-only causal features at
every public callback, scans explicit entry/recovery/timeout rules, and produces
compact agent reports and bounded window queries. Start with
`uv run python -m tools.tape_toolbox build --out-dir data/tape_toolbox/round3-train-v1`.
See the guide for pressure/spread/repricing examples, feature definitions and
separate retrospective outcomes. Candidate responses remain hypotheses.

Screen a feature from this pack against latency-shifted labels on the shared walk-forward folds with `uv run python tools/signal_lab.py --feature <column>` or `--features-file <file.py>` (IC, take edge after the spread, incremental value, causality check; see its docstring).

## Quant parser a prehľad pre agenta

```bash
uv run python -m tools.profile_data --input data/round3.csv.gz
```

Predvolene spracuje iba **Round 3 train [0, 3600) s** a vytvorí
`data/quant/round3-train/`. Začni súborom `AGENT_REPORT.md`, alebo otvor
`overview.html` s interaktívnymi grafmi (funguje aj offline). Parser používa
nativný simulátor bez odosielania objednávok; ak build chýba alebo je zastaraný,
spusť `uv run --extra native python build_native.py`.

- `events.csv.gz`: normalizované udalosti v pôvodnom poradí; celočíselný
  `timestamp_us`, nepriehľadné string ID, tickové ceny, loty; prázdny insert payload
  pri Cancel. Súbor obsahuje prefix od začiatku po `--end` pre rekonštrukciu knihy.
- `grid_1s.csv.gz` a `grid_1s.npz`: sekundové L1/L2 (20 tickových offsetov),
  event OHLC midpointu, spread, imbalance, agresívny a podpísaný objem, OFI,
  trailing 10/60 s volatilita, drawdown a runup. NPZ zachováva numerické typy
  a plnú presnosť bez potreby Parquet závislosti.
- `bars_60s.csv.gz`: minútové OHLC, realizovaná volatilita, likvidita a aktivita;
  čiastočné minúty majú explicitné počty vzoriek.
- `dips.csv.gz`: peak → trough → recovery, veľkosť a trvanie prepadu;
  nezotavené dipy sú označené. Recovery je retrospektívna anotácia.
- `summary.json`, `manifest.json`: kvantily, najväčšie pohyby/dipy, ACF,
  kontrola vstupu, časové okno, typy stĺpcov, vzorce, zdrojové aj výstupné hashe.

Načítanie pre ďalšiu analýzu:

```python
import pandas as pd
import numpy as np
grid = pd.read_csv('data/quant/round3-train/grid_1s.csv.gz')
with np.load('data/quant/round3-train/grid_1s.npz', allow_pickle=False) as pack:
    midpoint = pack['mid']
```

Podporované sú `.csv` aj `.csv.gz` s hlavičkou uvedenou nižšie. Parser odmietne
nezoradený čas, neplatné insert hodnoty a časy jemnejšie než mikrosekundy;
neusporadúva udalosti, pretože by zmenil FIFO. Cancel sa spracuje podľa ID.
Snímka v `t` obsahuje všetky udalosti `<= t`, prírastky pokrývajú `(t-1, t]`.
Za koniec vstupu sa dáta nepredlžujú. Prázdna strana knihy ostáva medzerou,
výnosy a volatilita ju nepreklenujú. Ceny aj volatilita sú v tickoch;
anualizácia ani kalendár sa nepredpokladajú.

`--start 600 --end 1200 --out-dir data/quant/round3-600-1200` vyberie menšie
okno, ale stále prehrá prefix od nuly. `--end` je exkluzívny. Existujúci pack
sa neprepisuje. Iné časové okno samo neautorizuje otvorenie validation/test;
Round 1 je iba historický archív. Dátový prehľad nie je dôkaz prediktívnej
výhody ani náhrada expanding walk-forward experimentu.

Pre **Insert/Cancel pásky do simulátora** použi
[`tools.generate_event_tapes`](../tools/event_tapes.md). Vytvorí samostatné
baseline/fast/thin/large-ioc scenáre z tréningového okna vrátane počiatočných
FIFO frontov. Nasledujúci generátor vytvára iba ML snímky.

## Generovanie tréningových snímok

Z vybraného CSV alebo CSV.GZ vytvoríš L2 snímky a ich augmentované kópie:

```bash
uv run python data/generate_snapshots.py \
  --input data/round3.csv.gz \
  --out-dir data/lob_synthetic \
  --train-end 3600 \
  --copies 3 --seed 42
```

`--input` môže byť ľubovoľná cesta. Vstup musí obsahovať hlavičku
`Time,Operation,OrderId,Side,Volume,Price,Lifespan`, numerické ID objednávok
a udalosti zoradené podľa času. Pre rekonštrukciu knihy použi súbor od začiatku
záznamu, aj keď chceš snímky až po warmupe. Podporované sú iba `Insert`/`Cancel`,
strany `B`/`A` a lifespan `G`/`F`.

Výstup v `--out-dir` (opakované spustenie ho prepíše):

- `real_train_snapshots.csv.gz`: pôvodné snímky s budúcou zmenou mid ceny.
- `synthetic_train_snapshots.csv.gz`: bloky s cenovým posunom a voliteľným zrkadlením.
- `generation_report.json`: parametre, počty riadkov a štatistiky rekonštrukcie.

| Parameter | Predvolené | Význam |
| --- | --- | --- |
| `--train-end` | `3600` | Exkluzívny koniec tréningových dát v sekundách (koniec Round 3 train) |
| `--warmup` | `60` | Najskorší čas snímky; prefix sa stále prehráva |
| `--interval` | `1` | Odstup snímok v sekundách, celé mikrosekundy |
| `--horizon` | `5` | Horizont labelu; celočíselný násobok intervalu |
| `--depth` | `20` | Počet tickových offsetov na každej strane od najlepšej ceny |
| `--copies` | `3` | Počet augmentovaných riadkov / počet reálnych riadkov |
| `--block-seconds` | `30` | Maximálna dĺžka bloku, zaokrúhlená na počet snímok |
| `--shift-ticks` | `30` | Náhodný konštantný posun cien bloku v rozsahu ±30 |
| `--mirror-prob` | `0.2` | Pravdepodobnosť zrkadlenia celého bloku; `0` ho vypne |
| `--f-mode` | `ioc` | Qminers používa IOC; `fok` je alternatíva pre iné konvencie |
| `--seed` | `42` | Reprodukovateľný výber blokov a transformácií |

Snímka v čase `t` obsahuje iba udalosti s časom **menším ako `t`**.
Generátor nepredlžuje dáta za poslednú udalosť. Chýbajúce snímky pri prázdnej
strane knihy prerušia epizódu; labely ani syntetické bloky neprechádzajú medzerou.
Labely sa počítajú pred augmentáciou z budúceho midu v rámci tréningového okna;
pri zrkadlení sa ich znamienko obráti. Label na konci bloku môže odkazovať
na budúcu tréningovú snímku mimo vybraného bloku.

`source_time_s` označuje pôvodný čas, `episode_id` oddeľuje nesúvisiace sekvencie,
`episode_step` začína od nuly a `relative_time_s` je čas od začiatku epizódy.
Nepripájaj epizódy do jednej časovej série. Stĺpce pôvodu, času, transformácie
a labelov nie sú modelové vstupy; zoznam cenových/objemových vstupov vracia
`feature_names(depth)`.

Ide o **ML tréningové snímky, nie Insert/Cancel pásku pre simulátor**.
Kópie nevytvárajú nezávislé pozorovania a prínos zrkadlenia treba overiť.
Validation/test oddeľ pred augmentáciou a nepoužívaj náhodné delenie výsledných
riadkov. Pre Round 3 nechaj `--train-end 3600`; rezervované časti sa nepoužívajú. Archivované Round 1 (`data/archive/…`, train do 7200 s) a Round 2 (train do 3600 s) len na reprodukciu starších výsledkov.
