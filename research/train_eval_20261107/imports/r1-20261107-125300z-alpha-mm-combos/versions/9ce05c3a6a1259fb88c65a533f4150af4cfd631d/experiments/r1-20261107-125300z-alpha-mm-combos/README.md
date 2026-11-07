# r1-20261107-125300z-alpha-mm-combos — Market making s predikcí ceny a kombinace

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · high. Zpětně doplněno v [attribution.json](../attribution.json): Claude Code session a02e3843 on Padias machine: run worktrees in its scratchpad, transcript logs model and effort per reply.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T125746134765Z-f43ec054b9aa](../runs/20261107T125746134765Z-f43ec054b9aa/outcome.json) | r1-20261107-125300z-alpha-mm-combos-C123 | — | 362e8208 / train | Dokončeno | 120936 | 1018 | 0 |
| [20261107T125746134776Z-0f40e9192f74](../runs/20261107T125746134776Z-0f40e9192f74/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A2 | — | 362e8208 / train | Dokončeno | 248473 | 1017 | 0 |
| [20261107T125746134885Z-5c08d7728d52](../runs/20261107T125746134885Z-5c08d7728d52/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A0 | — | 362e8208 / train | Dokončeno | 245851 | 899 | 0 |
| [20261107T125746135253Z-a9f243d9b0aa](../runs/20261107T125746135253Z-a9f243d9b0aa/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A1 | — | 362e8208 / train | Dokončeno | 208096 | 1131 | 0 |
| [20261107T125746135798Z-49f6b63ad270](../runs/20261107T125746135798Z-49f6b63ad270/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A3 | — | 362e8208 / train | Dokončeno | 182801 | 679 | 0 |
| [20261107T125746137134Z-02903c017e20](../runs/20261107T125746137134Z-02903c017e20/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A4 | — | 362e8208 / train | Dokončeno | 246122 | 1119 | 0 |
| [20261107T125746137835Z-53d7468a5387](../runs/20261107T125746137835Z-53d7468a5387/outcome.json) | r1-20261107-125300z-alpha-mm-combos-C12 | — | 362e8208 / train | Dokončeno | 174034 | 1104 | 0 |
| [20261107T125746138017Z-aa97968173c4](../runs/20261107T125746138017Z-aa97968173c4/outcome.json) | r1-20261107-125300z-alpha-mm-combos-C1234 | — | 362e8208 / train | Dokončeno | 121247 | 1018 | 0 |
| [20261107T130010827129Z-f48e9d4fcb81](../runs/20261107T130010827129Z-f48e9d4fcb81/outcome.json) | r1-20261107-125300z-alpha-mm-combos-P03 | — | 362e8208 / train | Dokončeno | 225693 | 951 | 0 |
| [20261107T130010827212Z-a50a817351f2](../runs/20261107T130010827212Z-a50a817351f2/outcome.json) | r1-20261107-125300z-alpha-mm-combos-P05 | — | 362e8208 / train | Dokončeno | 248473 | 1017 | 0 |
| [20261107T130010827791Z-30a022ebeb3b](../runs/20261107T130010827791Z-30a022ebeb3b/outcome.json) | r1-20261107-125300z-alpha-mm-combos-P10 | — | 362e8208 / train | Dokončeno | 246181 | 1041 | 0 |
| [20261107T130010828596Z-1806a587c40d](../runs/20261107T130010828596Z-1806a587c40d/outcome.json) | r1-20261107-125300z-alpha-mm-combos-F05 | — | 362e8208 / train | Dokončeno | 188125 | 1422 | 0 |
| [20261107T130010829022Z-60e73184540f](../runs/20261107T130010829022Z-60e73184540f/outcome.json) | r1-20261107-125300z-alpha-mm-combos-P07 | — | 362e8208 / train | Dokončeno | 246366 | 899 | 0 |
| [20261107T130010829646Z-b6f402401872](../runs/20261107T130010829646Z-b6f402401872/outcome.json) | r1-20261107-125300z-alpha-mm-combos-R05 | — | 362e8208 / train | Dokončeno | 213140 | 1305 | 0 |
| [20261107T131215916157Z-8d575f266205](../runs/20261107T131215916157Z-8d575f266205/outcome.json) | r1-20261107-125300z-alpha-mm-combos-A2 | — | 362e8208 / validation | Dokončeno | 88123 | 678 | 0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo / autor | r1-20261107-125300z-alpha-mm-combos / Round 1 / Matyas + Claude agent |
| Vetva | `experiments/r1-20261107-125300z-alpha-mm-combos` |
| Vytvorené / aktualizované | 2026-11-07 12:53 UTC / 13:10 UTC |
| Parent a zdroje | [inventory-mm-audit](../r1-20261107-123100z-inventory-mm-audit/README.md) C001; predikce z [ridge-mid-signal](../r1-20261107-125300z-ridge-mid-signal/README.md) (koeficienty zmrazené z fit bloku `[0, 80 min)`). Kampaň T21 (imbalance filtr), T22 (OFI filtr), R27 (velikost/ladder), R31 (náhodný filtr) – zde nezávislý pokus, vlastnictví uzlů nepřebírá. |
| Baseline | C001 InventoryMarketMaker, run [`20261107T123523886847Z-e23134dc6c55`](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json), stejný dataset/split/engine/prostředí; no-trade [`…481792756873`](../runs/20261107T123523886770Z-481792756873/outcome.json) |
| Experimentálny / povýšený kód | [strategy.py](strategy.py) (r1), [strategy_r2.py](strategy_r2.py) (r2, + `pull_mode`) / none |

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

- `AlphaMarketMaker`: logika C001 + `FeatureState` doslova z ridge-mid-signal + `pred = INTERCEPT + Σ COEF·x` (literály, fit blok 0–80 min). Všechny mechanismy defaultně vypnuté.
- [test_strategy.py](test_strategy.py): 2 testy – kód příznaků je v obou strategiích doslovně shodný s testovaným `features.py`, koeficienty přesně odpovídají `fit-report.json`. PASS. Strategie bez zakázaných konstrukcí, 10 kB, ~54–61 s na 2.65 M eventů.
- A0 reprodukuje C001 přesně (PnL, fills, objem, DD shodné) → rozdíly ostatních kandidátů patří jejich mechanismu.
- Pozorovaný mechanismus: PnL ≈ objem × edge na lot. Signál zvyšuje edge na lot (A1 markout 0.34 vs 0.13), ale každé stažení/posun ztrácí místo ve frontě a objem (A1 −60 % objemu). Vyplatí se jen řídké, silné stažení (A2, |pred| > 0.5 ≈ 7 % času).
- **Revize 2 (kontrola R31):** stejné časování stažení, jen strana podle signálu / opačná / náhodná (LCG seed 1 po epizodách). Odděluje informaci o směru od samotného snížení aktivity. `strategy_r2.py` je kopie s přidaným `pull_mode`; r1 kandidáti zůstávají reprodukovatelní z uložených `source/`.
- Selhání: ladder (A3) staví druhou úroveň za frontu a ztrácí objem; taker exit (A4) téměř nespouští (pred ≤ −spread je vzácné při spreadu 1 tick); kombinace sčítají ztráty objemu.

## 3. Výsledky po spustení

Dataset `362e8208…`, pouze train `[8661, 7200000000)` µs, engine 5 ms / FIFO / depth 20 / ±100, stejné prostředí jako C001. Bloky = přírůstky sekundové PnL po 20 min; **b5+b6 = 80–120 min = primární metrika mimo fit predikce**. Úplné tabulky: [compare-train.md](compare-train.md), [compare-train-r2.md](compare-train-r2.md), [diagnostics-train.json](diagnostics-train.json), [diagnostics-train-r2.json](diagnostics-train-r2.json).

| Kandidát | Run | Celý train PnL | b5+b6 | Δ b5+b6 vs C001 | Fills / objem | Markout 1 s / 10 s | Penalty |
| --- | --- | ---: | ---: | ---: | --- | --- | ---: |
| C001 (baseline) | [`…e23134dc6c55`](../runs/20261107T123523886847Z-e23134dc6c55/outcome.json) | 245 851 | 85 608 | — | 17 800 / 1 571 277 | 0.128 / 0.145 | 0 |
| A0 parita | [`…5c08d7728d52`](../runs/20261107T125746134885Z-5c08d7728d52/outcome.json) | 245 851 | 85 608 | 0 | 17 800 / 1 571 277 | 0.128 / 0.145 | 0 |
| A1 skew k=1 | [`…a9f243d9b0aa`](../runs/20261107T125746135253Z-a9f243d9b0aa/outcome.json) | 208 096 | 72 806 | −12 802 | 5 202 / 623 802 | 0.336 / 0.325 | 0 |
| **A2 pull θ=0.5** | [`…0f40e9192f74`](../runs/20261107T125746134776Z-0f40e9192f74/outcome.json) | **248 473** | **88 854** | **+3 246** | 16 108 / 1 455 840 | 0.149 / 0.160 | 0 |
| A3 ladder 2×50 | [`…49f6b63ad270`](../runs/20261107T125746135798Z-49f6b63ad270/outcome.json) | 182 801 | 64 496 | −21 112 | 23 981 / 844 171 | 0.219 / 0.204 | 0 |
| A4 taker exit | [`…02903c017e20`](../runs/20261107T125746137134Z-02903c017e20/outcome.json) | 246 122 | 85 372 | −236 | 17 981 / 1 578 520 | 0.128 / 0.144 | 0 |
| C12 | [`…53d7468a5387`](../runs/20261107T125746137835Z-53d7468a5387/outcome.json) | 174 034 | 60 119 | −25 489 | 4 199 / 540 472 | 0.315 / 0.331 | 0 |
| C123 | [`…f43ec054b9aa`](../runs/20261107T125746134765Z-f43ec054b9aa/outcome.json) | 120 936 | 43 782 | −41 826 | 7 015 / 287 168 | 0.415 / 0.416 | 0 |
| C1234 | [`…aa97968173c4`](../runs/20261107T125746138017Z-aa97968173c4/outcome.json) | 121 247 | 43 290 | −42 318 | 7 014 / 288 028 | 0.416 / 0.415 | 0 |
| r2 P05 signál (parita s A2) | [`…a50a817351f2`](../runs/20261107T130010827212Z-a50a817351f2/outcome.json) | 248 473 | 88 854 | +3 246 | 16 108 / 1 455 840 | 0.149 / 0.160 | 0 |
| r2 R05 náhodná strana | [`…b6f402401872`](../runs/20261107T130010829646Z-b6f402401872/outcome.json) | 213 140 | 77 905 | −7 703 | 16 146 / 1 459 100 | 0.116 / 0.128 | 0 |
| r2 F05 opačná strana | [`…1806a587c40d`](../runs/20261107T130010828596Z-1806a587c40d/outcome.json) | 188 125 | 67 629 | −17 979 | 16 095 / 1 457 040 | 0.098 / 0.113 | 0 |
| r2 P03 (post-hoc) | [`…f48e9d4fcb81`](../runs/20261107T130010827129Z-f48e9d4fcb81/outcome.json) | 225 693 | 80 353 | −5 255 | 10 128 / 1 017 720 | 0.216 / 0.214 | 0 |
| r2 P07 (post-hoc) | [`…60e73184540f`](../runs/20261107T130010829022Z-60e73184540f/outcome.json) | 246 366 | 86 083 | +475 | 17 446 / 1 549 100 | 0.131 / 0.147 | 0 |
| r2 P10 (post-hoc) | [`…30a022ebeb3b`](../runs/20261107T130010827791Z-30a022ebeb3b/outcome.json) | 246 181 | 85 736 | +128 | 17 756 / 1 567 830 | 0.129 / 0.145 | 0 |

A2 bloky: 38 374 · 36 782 · 43 095 · 41 368 · 42 378 · 46 476 (C001: 39 934 · 36 907 · 42 619 · 40 783 · 40 757 · 44 851) → nad C001 ve 4/6 blocích, oba hodnoticí bloky nad.

### Záver a rozhodnutie

- r1 podpořeno pouze pro A2: b5+b6 88 854 > 85 608, penalty 0, cap ±100, runtime 59 s. Ostatní mechanismy a všechny kombinace hypotézu vyvrátily.
- r2 podpořeno: P05 přesně reprodukuje A2 a pořadí P05 88 854 > R05 77 905 > F05 67 629 s F05 < C001 → směr predikce nese informaci (~+11 k vs náhodná strana), samotné stahování stojí ~−8 k kvůli ztrátě fronty. Čistý přínos +3.8 % na hodnoticích blocích je malý.
- θ: 0.3 přetahuje, 0.7/1.0 ≈ C001; 0.5 je zatím nejlepší, ale výběr je post-hoc na již použitém bloku.
- Nevíme: zda +3 k přežije validation; rozdíl je v řádu variability mezi bloky (C001 bloky 36.9–44.9 k).
- Rozhodnutí: `pending`. Doporučený validation shortlist: C001 (jednodušší) a A2 (`strategy.py`, `pull_theta=0.5`); při shodě dle pravidla kampaně preferovat jednodušší C001. Nic nepovýšeno do `strategies/`.
- Další pokus: stahovat bez ztráty fronty – `modify` na menší velikost (zachovává prioritu) místo cancel, a predikce pro horizont doby čekání ve frontě; příp. pull jen pro část velikosti.
