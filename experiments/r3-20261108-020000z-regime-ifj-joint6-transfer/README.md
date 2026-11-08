# r3-20261108-020000z-regime-ifj-joint6-transfer — Round 2 regime-switch IFJ na Round 3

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

not run
