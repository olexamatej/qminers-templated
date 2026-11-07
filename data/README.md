# Event tapes a tréningové snímky

Pre **Insert/Cancel pásky do simulátora** použi
[`tools.generate_event_tapes`](../tools/event_tapes.md). Vytvorí samostatné
baseline/fast/thin/large-ioc scenáre z tréningového okna vrátane počiatočných
FIFO frontov. Nasledujúci generátor vytvára iba ML snímky.

## Generovanie tréningových snímok

Z vybraného CSV alebo CSV.GZ vytvoríš L2 snímky a ich augmentované kópie:

```bash
uv run python data/generate_snapshots.py \
  --input data/round2.csv.gz \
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
| `--train-end` | `3600` | Exkluzívny koniec tréningových dát v sekundách (koniec Round 2 train) |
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
riadkov. Pre Round 2 nechaj `--train-end 3600`; rezervované časti sa nepoužívajú. Archivovaný Round 1 (`data/archive/…`, train do 7200 s) len na reprodukciu starších výsledkov.
