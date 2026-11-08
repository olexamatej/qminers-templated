# r3-20261108-020000z-regime-ifj-joint6-transfer — Round 2 regime-switch IFJ na Round 3

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-sonnet-5-5 · high.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261108T004901115046Z-62e7e4d6021b](../runs/20261108T004901115046Z-62e7e4d6021b/outcome.json) | r3-20261108-020000z-regime-ifj-joint6-transfer-C001 | Padias · claude-sonnet-5-5 · high | 1021586b / train | Dokončeno | 165590 | 6598 | 500 | expanding-walk-forward-v1 / fit=fixed / plan=4027adf632f2 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 33118 | 4415.73 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 14569.0; F2: 33737.0; F3: 62276.0; F4: 17996.0; F5: 37012.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r3-20261108-020000z-regime-ifj-joint6-transfer / Round 3 |
| Člen tímu / model / reasoning effort | Padias / `claude-sonnet-5-5` / `high` |
| Vetva | `main` (bez změny kódu; jen registrace a měření zmrazeného souboru) |
| Vytvořeno | 2026-11-08 |
| Parent a zdroje | [r2-20261107-211600z-regime-switch](../r2-20261107-211600z-regime-switch/README.md), [final/regime_ifj_joint6.py](../r2-20261107-211600z-regime-switch/final/regime_ifj_joint6.py) |
| Baseline | žádná; měří se jediný zmrazený soubor, bez variant |
| Experimentální kód | [strategy.py](strategy.py), SHA-256 `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`, bajtově shodný s Round 2 arena submission `48e3a0ce-3e9e-4fae-9919-71066459e741` |

## 1. Hypotéza

**Pokud se Round 2 regime-switch IFJ (`joint6`) přenáší, pak má na Round 3 train kladné agregované PnL alespoň ve 4 z 5 expanding foldů a breach penalty ≤ 1 % PnL, protože insert-price fair value s ochranou proti skokům/volatilitě je tržní mechanismus, ne fit na jedno kolo.**

- Bez predikčního modelu; zmrazený soubor je fixní politika (bez per-prefix refitu).
- Nic se nemění oproti parentu. Konstanty z Round 2 jsou na Round 3 hypotézy.
- Kritérium: agregované WF PnL > 0 a ≥ 4/5 kladných foldů; vyvráceno při záporném součtu nebo ≤ 2 kladných foldech.
- Data: [locked dataset](../datasets/1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15.json), jen train `[1095, 3600000000)` µs, výchozí plán 5 foldů, initial fraction 0.375.

## 2. Čo funguje a ako to funguje

Mechanismus je zděděn z parentu a zde zatím **neověřen na Round 3**. Viz [parent README](../r2-20261107-211600z-regime-switch/README.md). Žádný nový kód.

## 3. Výsledky po spustení

Běh `20261108T004901115046Z-62e7e4d6021b` (Padias / `claude-sonnet-5-5` / `high`; zdroj `1d9c33c2…`, native backend, 33.7 s). Round 3 train, 5 expanding foldů, fixní politika, bez variant a bez baseline.

| Fold | PnL | Penalty |
| --- | ---: | ---: |
| 1 | 14569 | 50 |
| 2 | 33737 | 150 |
| 3 | 62276 | 150 |
| 4 | 17996 | 150 |
| 5 | 37012 | 0 |
| **Σ** | **165590** | **500** |

Fills 3873, objem 431012, sampled drawdown 6598. Kritérium splněno: Σ > 0, 5/5 kladných foldů, penalty 0.3 % PnL. Je to jeden měřený soubor na jednom kole; nejde o srovnání s baseline ani o důkaz robustnosti. Round 2 konstanty se zde neladěly. Celá páska (validation/test) **neotevřena**; vyžaduje výslovné povolení uživatele.

### Celá páska Round 3 (výslovně povolená uživatelem, 2026-11-08)

Na otázku, zda otevřít celou pásku, uživatel odpověděl „yes“ (původní zadání: „with all tape data“). Tím jsou **validation a test Round 3 prozkoumané** pro tuto strategii a nejsou už nedotčeným holdoutem. Souvislý replay zmrazeného `strategy.py` (`1d9c33c2…`) na `data/round3.csv` (SHA-256 `1021586b…`, shodný s datasetem), `exchange-simulator --public-depth 20`, native backend, 65 s, bez `--after`: **PnL 429023.64**, penalty 1409.36, fills 10391, objem 1168148, pnl_se 29548.8. Důkazy: [full-tape/result.json](full-tape/result.json), [metadata.json](full-tape/metadata.json), záznam pro dashboard [whole-dataset-results.json](whole-dataset-results.json). Součet foldů (165590) a souvislý replay jsou různé účty a nesčítají se.

| UTC / pokus | Člen / model / effort | Akce | Výsledek |
| --- | --- | --- | --- |
| 2026-11-08 / WF train | Padias / claude-sonnet-5-5 / high | 5 expanding foldů | 165590, 5/5 kladných |
| 2026-11-08 / celá páska | Padias / claude-sonnet-5-5 / high | souvislý replay, povoleno uživatelem | 429023.64 |
