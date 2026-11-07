# r1-20261107-125300z-ridge-mid-signal — Kauzální ridge predikce mid z L1/L3 knihy a toku

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-125300z-ridge-mid-signal / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-125300z-ridge-mid-signal` |
| Vytvorené / aktualizované | 2026-11-07 12:53 UTC / 13:05 UTC |
| Parent a zdroje | Kampaň S09 (QI touch), S10 (více cen), S11 (event OFI), S12 (agresivní objem), S13/S14 (momentum/návrat) – zde jako jeden společný lineární model, ne jejich samostatné scany. Vstupy pro [alpha-mm-combos](../r1-20261107-125300z-alpha-mm-combos/README.md). |
| Baseline | Nulový prediktor; jednorozměrné OLS jen na `qi1` (fit na stejném fit bloku) |
| Experimentálny / povýšený kód | [features.py](features.py), [record.py](record.py), [fit.py](fit.py), [test_features.py](test_features.py) / none |

## 1. Hypotéza

**Pokud lineární ridge model z kauzálních příznaků knihy a toku předpovídá změnu mid za h, pak na pozdějším bloku train dosáhne out-of-sample R² > 0 a vyšší korelace než samotné `qi1`, protože OFI, multi-level imbalance a tok nesou informaci nad rámec L1 imbalance.**

- Cíl: `y_h = mid(t+h) − mid(t)` v tickách, mid = (best market bid + best market ask)/2 as-of (poslední stav ≤ čas), h ∈ {0.2 s, 1 s, 5 s}. Mřížka 100 ms. Primární horizont pro obchodování: **1 s**.
- Příznaky v čase t (pouze stav ≤ t, vypočtené online stejným kódem, jaký použije strategie): `qi1` L1 queue imbalance; `qi3` imbalance přes 3 nejlepší ceny na stranu; `spread`; `micro` = `qi1·spread/2`; `ofi` event L1 OFI (správná znaménka podle CORE §OFI) exponenciálně tlumené, poločas 1 s, děleno průměrnou L1 hloubkou; `flow` znaménkový market–market objem (ask maker = agresivní buy), tlumený 1 s, stejně normalizovaný; `ret1`, `ret5` = mid(t) − mid(t−1 s / t−5 s).
- Protokol: pouze Round 1 train. Fit na `[start, 80 min)` od začátku train, hodnocení na `[80 min, 120 min)`. Purge: vzorky fitu, jejichž `t+h` ≥ 80 min, se vyřadí. Standardizace a ridge (alpha = 1.0 na standardizovaných příznacích, bez gridu) pouze na fit bloku. Validation/test zavřené.
- Kritérium: na hodnoticím bloku pro h = 1 s ridge OOS R² > 0 **a** korelace(pred, y) > korelace OLS-`qi1`. Reportovat všechny tři horizonty, počty vzorků a koeficienty. Jinak hypotéza vyvrácena; koeficienty se i tak předají do alpha-mm-combos jako předem zmrazené.

## 2. Čo funguje a ako to funguje

- `features.py`: `FeatureState.update(ts, snapshot, trades)` po každém public callbacku, O(1); `vector(ts)` vrátí příznaky as-of `ts` s rozpadem toků bez mutace. Stejná třída se vkládá doslova do strategie (parita offline/online). Vlastní ordery se vylučují z knihy i toku.
- [test_features.py](test_features.py): 4 testy – agregace po cenách a vyloučení `user`, všech 6 OFI případů podle Cont, znaménko toku (ask maker = buy), poločas rozpadu. PASS.
- `record.py` přehraje train enginem (kniha z prefixu, `end_us` = konec train, žádné příkazy) a vzorkuje mřížku 100 ms: bod g dostane stav po posledním eventu s časem ≤ g. 71 999 bodů, 34 s.
- **Odchylka od registrace:** hypotéza uvádí `ret1`, `ret5` = mid(t) − mid(t−1 s / 5 s). Implementace místo toho používá `dev1`, `dev5` = mid(t) − časově vážená EMA mid (τ 1 s / 5 s), kvůli O(1) online výpočtu bez historie. Jde o jiný (vyhlazený) momentum příznak; změna proběhla před fitem a výsledky se vztahují k `dev1`/`dev5`.
- `fit.py`: purge fit řádků s labelem přes hranici 80 min, standardizace a ridge jen na fit bloku, export koeficientů v surových jednotkách (`pred = intercept + Σ coef·x`).
- Struktura trhu z train mřížky: spread 1 tick v 93.0 %, 2 ticky 6.9 %, ≥3 jen 0.07 % → jednotickové zlepšení C001 se téměř neuplatní; C001 v praxi kotuje na touch ve frontě. Mid 9 997.5–10 094.5.

## 3. Výsledky po spustení

Vstup: zamknutý dataset `362e8208…` (snapshot ověřený runnerem), pouze train. Kód commit `86674ea`. Vzorky `samples-train.npz` (ignorovaný, SHA-256 `0daa40a4…a3640dcc`, reprodukce `python record.py <csv> <out>`). Úplný výstup [fit-report.json](fit-report.json).

| h | n fit / test | std y (ticky) / podíl 0 | Ridge OOS R² | Ridge corr | OLS-qi1 R² / corr | Nulový R² | Znaménko trefa (y≠0) |
| --- | --- | --- | ---: | ---: | --- | ---: | ---: |
| 0.2 s | 47 998 / 23 997 | 0.415 / 0.77 | **0.178** | 0.422 | 0.137 / 0.371 | −0.000 | 0.835 |
| **1 s** | 47 990 / 23 989 | 0.925 / 0.42 | **0.096** | **0.311** | 0.058 / 0.243 | −0.000 | 0.665 |
| 5 s | 47 950 / 23 949 | 2.070 / 0.16 | **0.016** | 0.143 | 0.009 / 0.114 | −0.000 | 0.554 |

Standardizované β pro 1 s: `flow` +0.31, `qi1` +0.28, `dev1` −0.13, `dev5` −0.10, `micro` −0.10, `qi3` −0.04, `ofi` +0.03, `spread` −0.00. Fit R² 0.104 ≈ OOS 0.096 → bez známek přeučení. Kvantily predikce na test bloku (1 s) 1/10/50/90/99 %: −0.65 / −0.35 / 0.02 / 0.39 / 0.70 ticku; |pred| > 0.5 v 7.2 % času.

### Záver a rozhodnutie

- Podpořeno: pro h = 1 s OOS R² 0.096 > 0 a corr 0.311 > 0.243 (qi1). Kritérium splněno; platí i pro 0.2 s a 5 s.
- Pozorování: nejsilnější je znaménkový market–market tok (krátkodobé pokračování) a L1 imbalance; odchylky od EMA mid mají záporné β (krátký návrat). OFI po kontrole toku a qi1 přidává málo.
- Nevíme: zda se přesnost převede na PnL – predikovaný pohyb (p90 0.39 ticku) je menší než jeden tick spreadu, takže čistý taker na tom nevydělá; využití je pro maker (výběr strany/stažení). Hodnoticí blok je stále uvnitř train.
- Rozhodnutí: `archive` jako analytický experiment (není strategie); koeficienty 1 s z `fit-report.json` jsou zmrazený vstup pro [alpha-mm-combos](../r1-20261107-125300z-alpha-mm-combos/README.md).
