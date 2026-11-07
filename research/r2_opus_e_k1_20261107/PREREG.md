# Opus E — předregistrace: volume-matched placebo pro K1 (HB5 + TSL0 + MAX_IMPROVE 0 + NOFLIP_HI)

Kdo: Dominik Huml (tým) / AI `claude-opus-5-5`, reasoning effort xhigh, role Opus verifier. 2026-11-07.
Scope: R2 train `[67, 3_600_000_000)` µs. Ekonomika jen s kauzálním refitem `hb25-ols-v1`
(WF: `L/experiments/runs/20261107T183344112005Z-a7af836057c5/folds/k/fit.json`; PK bloky: fit z PK běhu
`…d80db8b68069/folds/k/fit.json`). Validation/test zavřené, nic se nesubmituje. `L` (@ 15334b5) jen čten.
Data `L/data/round2.csv` SHA 88ff641e…cfb9f4, native engine assertován. Tento soubor je commitnut **před**
spuštěním jakéhokoli placeba (referenční replaye TSL0/K1/noimp/noflip už běžely kvůli kontrole shody a cílům objemu).

## Otázka
K1 dává vs TSL0 v expanding WF **+37 662.83** (69 160.35 vs 31 497.52). Je to **cílený výběr** (MAX_IMPROVE 0
odstraní improve-inside fills při spreadu ≥2; NOFLIP_HI odstraní flip-excess na redukční straně ve vol>21), nebo jen
**škrcení pasivní účasti ve stejných stavech** (jako Opus D ukázal pro EDGE2 1.5)?

## Nástroje (fixní před měřením)
- `k1p.py` = přesná kopie `L/…/variants/tsl0_noimp_noflip.py` + parametry `PL_*` (diff `k1p.diff`). Výchozí
  `PL_P2 = PL_PV = 0` → kód K1 beze změny. Konfigurace: TSL0 = `MAX_IMPROVE 1, NOFLIP_HI 0` (VOL_HI 21 se jen počítá,
  VOL_EDGE 0); noimp = `NOFLIP_HI 0`; noflip = `MAX_IMPROVE 1`; K1 = výchozí.
- `run.py` = refit replay jednoho okna s read-only instrumentací (fills a book po callbacku). `batch.py` spouští
  procesy jen při < 12 těžkých qminers python procesech celkem.
- **Brána správnosti:** per-fold PnL replaye TSL0/K1/noimp/noflip se musí rovnat WF během `…856547763c07`,
  `…9384d1d9921f`, `…54d732f88709`, `…f76ae8ee306f` na haléř a PK bloky 1–2 TSL0/K1 během `…d80db8b68069`,
  `…b9b484338227`. Jinak stop. (Pozorováno před commitem: shoda ve všech 24 oknech; kontrola se zapíše do výsledků.)

## Definice stavů a objemu (na fill; stav strategie těsně před fill eventem)
- pasivní = kind < 8 (ne take 8, ne unwind 9); spread = a1 − b1 z poslední knihy strategie;
  vhi = trailing 10 s součet |Δmid| > 21 (týž `vsum` jako NOFLIP); redukční = sign · inv_before < 0.
- **M2** = 5-fold WF pasivní loty při spreadu ≥2. **MV** = 5-fold WF pasivní redukční loty ve vhi.
- Referenční (už změřené) cíle: TSL0 M2 89 858 / MV 101 522; **K1 M2 56 469 / MV 42 325**; noimp M2 75 539;
  noflip MV 44 901.

## Placebo (bez výběru podle toho, co K1 cílí)
TSL0 konfigurace + per 1 s blok uniformní `u = splitmix64(blok, seed, stream)` (nezávislé na trhu):
- `PL_P2 = p2`: při spreadu ≥2 a `u2 < p2` stáhni **obě** pasivní kotace (target 0 → cancel).
- `PL_PV = pv`: ve vhi, inv ≠ 0 a `uv < pv` stáhni pasivní kotaci na **redukční** straně.
Take/unwind/fill guard beze změny. Placebo nepoužívá fair, pred, cenu kotace (improve vs touch) ani velikost
přesahu přes flat — to je přesně výběr, který K1 dělá.

**Kalibrace (jen seed 0, jen podle lotů, PnL seedu 0 se pro rozhodnutí nepoužije):**
- P_joint (primární): mřížka p2 ∈ {0.2, 0.3, 0.4} × pv ∈ {0.4, 0.5, 0.6, 0.7, 0.8}; zvolí se (p2, pv) s minimem
  max(|M2/56 469 − 1|, |MV/42 325 − 1|). Pokud nejlepší > 5 %, max. 2 kola zjemnění krokem 0.05 kolem nejlepšího.
- P_imp (sekundární): pv = 0, p2 ∈ {0.10, 0.15, 0.20, 0.25, 0.30}, cíl M2 = 75 539 (noimp).
- P_flip (sekundární): p2 = 0, pv ∈ {0.5, 0.6, 0.7, 0.8, 0.9}, cíl MV = 44 901 (noflip).
Pak se p zmrazí a běží **seedy 1–10**. Validita: pokud medián M2 nebo MV přes seedy 1–10 odchýlí od cíle > 10 %,
test se označí jako „matching invalid“ a verdikt se nevydá.

## Pass/fail (Δ = součet PnL vs TSL0 na stejných oknech, seedy 1–10)
**Primární — WF 5 foldů, K1 vs P_joint:** Δ_K1 = +37 662.83.
- **PASS (K1 má výběrovou hodnotu nad škrcení):** Δ_K1 ≥ max Δ_P **a** Δ_K1 − medián Δ_P ≥ +5 000.
- **FAIL (K1 ≈ škrticí ventil):** Δ_K1 ≤ medián Δ_P. Mezi tím: **nerozhodné**.

**Sekundární (stejné pravidlo):**
- noimp (Δ +25 026.89) vs P_imp a noflip (Δ +17 535.43) vs P_flip, práh +5 000.
- Out-of-discovery F4+F5 z týchž běhů P_joint: Δ_K1(F4+F5) = +11 452.92, práh +2 000.
- PK bloky 1–2 (`[67, 1 440 000 040)`, fit z PK, cold start na blok), P_joint se zmrazenými (p2, pv), seedy 1–10:
  Δ_K1(B1+B2) = +10 501.67, práh +3 200 (≈ 5 000 · 1 440/2 250). Loty se v PK nekalibrují, jen reportují.
- Popisně: počet foldů, kde Δ_K1 > medián Δ_P.

## Úkol 1 (popisný, ne rozhodovací)
Bucket loty a markouty (edge0, mo1s/mo5s/mo30s = sign · (mid(t+h) − cena) · qty) TSL0/K1/noimp/noflip: improve /
touch / behind při spreadu ≥2, vhi redukční / neredukční, flip-excess (seskupeno po (t, sign), přesah přes flat).
Markout ≠ PnL (inventář capnut ±100).

## Předpověď (před měřením)
PASS pro WF primární test, protože odstraněné improve-inside fills mají mo30s −2.99/lot a vhi flip-excess
−2.11/lot, tj. horší než průměr stavu; ale slabší (nerozhodné) na F4+F5, kde je spread ≥2 i vhi vzácný.
Důsledek FAIL: K1 nepovyšovat jako výběrový mechanismus; řídit účast při spreadu ≥2 / vhi explicitně.
