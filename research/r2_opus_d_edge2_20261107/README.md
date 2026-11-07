# Opus D: proč statické EDGE2 0.5→1.5 zlepšuje HB5/TSL0 na R2

Kdo: Dominik Huml (tým) / AI `claude-opus-5-5`, reasoning effort xhigh, role Opus verifier. 2026-11-07.
Scope: R2 train `[67, 3_600_000_000)` µs, refit `hb25-ols-v1`
(`L/experiments/runs/20261107T183344112005Z-a7af836057c5/folds/k/fit.json`), expanding WF 5 foldů, init 0.375.
Validation/test zavřené, nic se nesubmitovalo. Lead checkout `L` (@ 2fd131d) jen čten.

**Typ důkazu:** diagnostické refit replaye (`replay_logs_refit.py`, `run_plain.py`). PnL replaye = WF fold PnL
přesně ověřeno pro A (`…283e0ac760ad`), MAX_IMPROVE 0 (`…54d732f88709`), EDGE2 1.0 (`…022cc5b6d2f3`),
EDGE2 2.0 (`…d4a9dd8c5bf4`); `d_b0` = TSL0 31 497.52 a `d_e15` = A 54 420.87 na haléř. Všech ~17
diagnostik níže běží na stejných 5 foldech jako ~40 dřívějších variant. Jsou to rozklady mechanismu, ne kandidáti.
**Markout ≠ PnL** (inventář je capnutý na ±100 a strategie u limitu stráví ~60 % času).

## Hlavní závěr
EDGE2 1.5 funguje jako **omezení pasivní účasti při spreadu ≥2**, ne jako lepší výběr fills:
1. A ubírá 69 % pasivních lotů při spreadu ≥2 (89 858 → 27 810). Náhodné stažení obou kotací při spreadu ≥2
   v 70 % 1s bloků (`d_pull70`, 28 951 lotů) dává **+25 812** vs A **+22 923**. Při srovnatelném objemu
   tedy výběr podle fair nepřidává nic měřitelného (1 seed, viz navržený test).
2. Úplné stažení pasivních kotací při spreadu ≥2 (`d_pull100`) dává +46 370 [+2 879, +23 644, +19 636, +1 995, −1 784].
   Pasivní účast při spreadu ≥2 je v TSL0 na R2 train v součtu ztrátová a EDGE2 1.5 ji jen částečně ubírá.
3. Škoda se koncentruje do fills, které **do 2 s po vlastním take redukují čerstvou take pozici**:
   55 % lotů při spreadu ≥2, mo5s −2.72/lot, mo30s −3.61/lot. Ostatní fills mají markout kladný.
   Předregistrovaný test M5 (`PREREG.md`, commit 70e5a9f) ale **FAIL**: guard G +28 588, komplement Ḡ +14 851
   (≥ +8 000 = fail). Post-take unwind tedy vysvětluje největší, ne jedinou část zisku.
4. Robustní složka zisku leží při spreadu ≥3 a v improve-inside fills. EDGE2 1.5 jen při spreadu ≥3 je kladné
   v 5/5 foldech (+16 797). EDGE2 1.5 jen při spreadu 2 je samo −1 352 a je to režimová sázka
   (+ ve F2/F3, − ve F1/F4/F5). Odtud pochází ztráta A ve F5.

## Tabulka hypotéza → důkaz → verdikt
Δ = 5-fold součet vs TSL0 [po foldech]. Soubory jsou relativní k této složce.

| # | Hypotéza (mechanismus) | Důkaz (čísla, cesty) | Verdikt |
|---|---|---|---|
| H1 | Zisk = nezlepšovat kotaci dovnitř širokého spreadu (improve-inside je adverzní) | MAX_IMPROVE 0: +25 027 [−2 453, +4 483, +11 126, +8 197, +3 674] (lead run `…54d732f88709`, logy `logs/tsl0_noimp-f*`). Improve fills TSL0: 30 866 lotů, mo1s −1.22/lot, mo30s −3.00/lot (`shadow_tsl0_cf15.txt` [pos]). EDGE2 1.5 + MAX_IMPROVE 0: +26 610, tj. substituty, ne aditivní (`plain_table.txt`) | **Částečně potvrzeno.** Improve-inside je nejhorší podle markoutu na lot a noimp dá samo tolik co A. Je to ale jiná cesta k témuž (jiný profil po foldech) a nevysvětluje, proč pull100 dává dvojnásobek |
| H2 | Zisk = menší objem/účast při spreadu ≥2 bez ohledu na výběr | pull70 +25 812 při 28 951 lotech ≈ A +22 923 při 27 810. pull40 +10 706, pull100 +46 370 (monotónně, mírně konvexně). G vs Ḡ při stejném objemu (38 388 vs 37 458 lotů): +28 588 vs +14 851 (`summary_table.txt`) | **Hlavní vysvětlení pro EDGE2.** Objem je hlavní páka. Výběr má hodnotu jen tehdy, když cílí na post-take unwind (G); výběr podle EDGE2/fair hodnotu nemá |
| H3 | Interakce s FAIR_K_S2 / QI adj (EDGE2 jen kompenzuje špatně kalibrovaný fair) | Zisk EDGE2 0.5→1.5 při FAIR_K_S2=0: +20 448 (25 279→45 727); bez QI adj při spreadu ≥2: +11 312 (34 627→45 939); baseline +22 923. FAIR_K_S2 0.75: −4 516, FAIR_K_S2 0: −6 218 | **Vyvráceno jako hlavní mechanismus.** Na FAIR_K_S2 zisk nezávisí. QI adj s EDGE2 1.5 spolupracuje (asi +8.5k: vybírá, kterou stranu nechat na touch) |
| H4 | Odstraněné fills jsou at-touch při spreadu 2 („sweep“ kontinuace) | Counterfactual na stejném fair (`shadow.py`): A posune 93 % fills TSL0 při spreadu ≥2 o ≥1 tick zpět, jen 6.5 % lotů zůstane. Touch fills: 56 808 lotů, jump −0.66, mo1s −0.56, mo30s +0.77/lot. Spread 2: mo5s −0.25, mo30s +0.03/lot; spread ≥3: mo5s −1.16, mo30s −1.63/lot. EDGE2 jen při spreadu 2: −1 352 [−1 754, +4 087, +3 776, −3 624, −3 837]; jen ≥3: +16 797 [+2 554, +4 506, +2 506, +6 203, +1 028] | **Vyvráceno pro spread 2** (sám škodí ve 3/5 foldech). Hodnota leží při spreadu ≥3. Touch fills při spreadu 2 nejsou v průměru adverzní na 30 s |
| H5 (M5) | Pasivní fills při spreadu ≥2 rozpouštějí čerstvou informovanou take pozici | TSL0 fills při spreadu ≥2 do 2 s po opačném take: 49 375 lotů (55 %), mo5s −2.72, mo30s −3.61/lot. Stejný směr jako take: +4.08/+4.51. Bez take: +0.46/+2.22 (`shadow_tsl0_cf15.txt` [take]). Předregistrovaný G: +28 588 [+3 369, +19 376, +9 882, −1 930, −2 110]; Ḡ: +14 851 [−14 920, +4 901, +14 518, +10 500, −148] | **Největší jednotlivá složka, ale předreg. FAIL** (Ḡ ≥ +8 000; G−Ḡ = 13 737 < 15 000). Ḡ má nekonzistentní profil (F1 −14.9k), takže zbytek je spíš režim nebo šum |
| H6 | Riziko: EDGE2 něco zhoršuje (F5) | F5 Δ: A −1 482, E2 2.0 −3 516, pull100 −1 784, G −2 110, e15s2 −3 837, ale e15s3 +1 028 a noimp +3 674. Ve F5 mají fills při spreadu ≥2 kladný mo5s (+13 916) a i post-take unwind fills jsou kladné (+11 094) | **Potvrzeno.** Ztrátu ve F5/F4 dělá složka spreadu 2 a obecné stažení účasti. Ve klidném režimu (F4/F5: spread ≥2 jen 8 % času) jsou tyto fills ziskové |

Otázka 3 (proč nejvíc F2): podíl času se spreadem ≥2 (TSL0 book) je
F1 12.6 %, **F2 24.0 %**, F3 13.8 %, F4 8.2 %, F5 7.9 %. Spread ≥3 zvlášť: 2.4 / 5.9 / 3.7 / 1.6 / 1.4 %.
Ve F2 je také nejvíc lotů post-take unwind (9 716 / **21 209** / 13 847 / 2 036 / 2 567)
a nejhorší mo5s fills při spreadu ≥2 (−40 302 ve F2). EDGE2 tedy pomáhá úměrně tomu, kolik času
a take aktivity připadá na široký spread.

Otázka 1 (které fills A odstraní; TSL0, stav knihy těsně před fillem, 5 foldů, `shadow_tsl0_cf15.txt`):

| Skupina | Loty | edge0/lot | jump/lot | mo1s | mo5s | mo30s |
|---|---:|---:|---:|---:|---:|---:|
| vše spread ≥2 pasivní | 89 858 | +1.07 | −0.69 | −0.72 | −0.55 | −0.51 |
| improve-inside | 30 866 | +1.01 | −0.66 | −1.22 | −0.84 | −3.00 |
| at-touch | 56 808 | +1.07 | −0.66 | −0.56 | −0.33 | +0.77 |
| spread = 2 | 60 278 | +0.89 | −0.52 | −0.71 | −0.25 | +0.03 |
| spread ≥ 3 | 29 580 | +1.44 | −1.02 | −0.74 | −1.16 | −1.63 |
| ≤2 s po opačném take | 49 375 | +1.09 | −0.70 | −0.92 | −2.72 | −3.61 |
| ≤2 s po take stejného směru | 18 344 | +0.73 | −0.45 | −0.63 | +4.08 | +4.51 |
| bez take ≤2 s | 22 139 | +1.33 | −0.86 | −0.36 | +0.46 | +2.22 |

A ve výsledku nemá jen méně fills. Edge na fill klesne o 50 951 a inventory MTM se zlepší o 70 222
(`summary_table.txt`). Zbylé fills A při spreadu ≥2 jsou z velké části trade-through fills
o tick hlouběji (behind: 14 613 lotů).

## Rozhodující další test (návrh pro leada; spec a pass/fail stanoveny teď, před měřením)
**Matched-volume placebo pro EDGE2.** Rozhoduje, zda EDGE2 vybírá fills, nebo jen škrtí účast:
- Varianta: `d_base.py` (TSL0, EDGE2 0.5) se `S2_PULL_P = p*` a přidaným `S2_PULL_SEED` ∈ {1..10}
  (hash `((blk*2654435761) + 12345 + seed*97531) % 2**32`, blok 1 s). Při spreadu ≥2 stáhne obě kotace.
- p* se zvolí na seedu 0 jen tak, aby 5-fold pasivní loty při spreadu ≥2 padly do 27 810 ± 5 %
  ([26 420, 29 200]). Pak se p* zmrazí a pustí se seedy 1–10. Expanding WF refit, 5 foldů, init 0.375.
- **PASS (EDGE2 má výběrovou hodnotu):** ΔA (+22 923) ≥ max Δ placebo **a** ΔA − medián ≥ +5 000.
- **FAIL (EDGE2 = škrticí ventil účasti):** ΔA ≤ medián Δ placebo. Mezi tím: nerozhodné.
- Moje předpověď: FAIL (seed 0 s p = 0.7: +25 812 při 28 951 lotech).
- Důsledek při FAIL: EDGE2 1.5 nepovyšovat jako „edge“ mechanismus. Účast při spreadu ≥2 pak řídit
  explicitně a cíleně (G post-take guard porazil svůj komplement o +13.7k při stejném objemu). Robustní
  část (spread ≥3 / improve-inside) ověřit zvlášť, protože e15s3 je kladné v 5/5 foldech a noimp ve 4/5.

## Soubory
- `d_base.py`: TSL0 + vypnuté diagnostické parametry (EDGE2_S3, QI_S2, S2_PULL_P, G_US/G_MODE). Ve výchozím
  nastavení dává PnL shodné s TSL0. `variants/d_*.py` jsou generované varianty.
- `replay_logs_refit.py` (kopie ze Sol8), `run_one.sh` (logy; velké engine logy se mažou), `run_plain.py` (jen PnL),
  `replay_fair.py` (fair na callback), `analyze.py` + `summary_table.py` + `report_buckets.py` (bucket markouty),
  `shadow.py` (counterfactual EDGE2 1.5 na stejném fair + klasifikace take/side).
- Výsledky: `plain_table.txt`, `plain_all.jsonl`, `summary_table.txt`, `buckets3.json`, `rep_A_noimp.txt`,
  `shadow_tsl0_cf15.{txt,json}`, `shadow_A.{txt,json}`. Logy jsou v `logs/` (gitignored, ~0.7 GB).
- Data: `L/data/round2.csv` (SHA 88ff641e…cfb9f4), native engine (`simulator._engine_native`) ověřen assertem.
