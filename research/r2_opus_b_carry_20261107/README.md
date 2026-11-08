# R2 carry vs selection vs objem: HB5 → TSL0 → TSL0+VOL21 (diagnostika, ne benchmark)

Ověřovatel: Dominik Huml / claude-opus-5-5 / reasoning effort high. 2026-11-07.
Zdroj: lead checkout `research/r2-information-first` @ e10c493 (jen čtení). Data SHA 88ff641e…f9f4, pouze R2 train.

## Protokol a původ dat

- **Refit (platný pro rozhodování):** okenní replaye F1–F3 s koeficienty `hb25-ols-v1` z
  `experiments/runs/20261107T200419379116Z-856547763c07/folds/<k>/fit.json` (`refit_replay.py`). Replaye
  přesně reprodukují fold PnL refit WF: TSL0 18230.16 / −16090.17 / 546.53, VOL21 21907.16 / 11496 / 13922.
  HB5 refit F1–F3: 18840 / −32968 / −8679.36. Logy: `logs/r2ob/refit-*` (gitignored).
- **Fixed-weight (jen historická diagnostika):** `decomp_fixed_historical.json` z `L/logs/r2if` a
  `logs/r2ob/{tsl0,vol21}-f1`. Nemíchat s refit.
- F4/F5 logy jsem neotevřel; slouží jako kontrola mimo discovery.

## Rozklad (přesný, residuum 0.0 ve všech 18 bězích)

Pro každý fill (s, q, p): edge = s·q·(mid_pre − p); jump = s·q·(mid_next − mid_pre);
post1s = s·q·(mid(t+1 s) − mid_next); carry>1s = MTM − Σpost1s (= Σ zestárlá čistá pozice × Δmid);
MTM = Σ inv_k·Δmid_k (kontrola Σ_fills = MTM: rozdíl 0). Mid je jen tržní (strategie ignoruje vlastní
objednávky, `owner == 'market'`). `decomp.py`, výstup `decomp_refit.json`, tabulky `tables_refit.txt`.

Δ refit (F1–F3):

| fold | krok | ΔPnL | Δedge | Δjump | Δpost1s | Δcarry>1s | Δterm−pen | Δloty |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | HB5→TSL0 | −610 | −6020 | +1356 | +7173 | −2974 | −144 | +7594 |
| F1 | TSL0→VOL21 | +3677 | −10158 | +1548 | +16297 | −4060 | +50 | −13043 |
| F2 | HB5→TSL0 | +16878 | −5068 | −3110 | +21950 | +3052 | +54 | +18134 |
| F2 | TSL0→VOL21 | +27586 | −10969 | +6000 | +25925 | +6484 | +146 | −46428 |
| F3 | HB5→TSL0 | +9226 | −6352 | −802 | +10964 | +5292 | +124 | +13012 |
| F3 | TSL0→VOL21 | +13375 | −1698 | +1227 | +14998 | −1387 | +235 | −22524 |

MTM ve flag-on intervalech: TSL0→VOL21 +12.1k / +32.3k / +12.6k, ve flag-off +0.1k / +0.1k / +1.0k.

Rozpad fill-attributed (edge+jump+post1s) na objem × stará sazba a nové loty × Δsazba, po kategoriích a režimu:
- HB5→TSL0: F2 take/hi 4.0k → 20.1k lotů, post1s +2.48 tick/lot → +28.8k; pasivní p_red/hi zhoršení sazby
  −13.0k. F3 take/hi +15.9k. Zisk TSL0 = **víc takes ve vysoké vol s kladným markoutem**, ne carry.
- TSL0→VOL21: F2 objem +33.4k, sazba −12.4k; F3 objem +16.3k, sazba −1.8k; F1 objem −4.2k, sazba +11.8k.
  RAND20 (20261107T201938388318Z-a4d861aef464, 24497.44, 448716 lotů vs VOL21 446703) ověřen z raw receipts:
  generické snížení objemu nestačí. VOL21 je **selektivní odstranění toxických pasivních fillů ve flag-on**.

## Flip vs čistá redukce (`flip.py`, `flip_refit.json`, refit)

Event = pasivní fills jednoho znaménka v jednom timestampu. Flip = redukující event s q > |inv0|
(ORDER_SIZE 200, cap = lim − sign·inv − expo ⇒ při |inv|≈80–100 redukující kotace ~180–200).

TSL0, flag-on: flipy tvoří 63 % / 70 % / 67 % pasivních lotů (F1/F2/F3), průměr 131–138 lotů/event proti 31–35
u čisté redukce. Per lot ale flip není výrazně toxičtější: post1s flip −1.20/−1.79/−1.18, pure_red
−1.40/−1.49/−1.29, inc +0.76/−2.20/−2.80. Flip-excess (část za nulou) × (edge+jump+post5s):
**−4.7k / −30.7k / −6.3k (Σ −41.7k)** ve flag-on; ve flag-off ≈ 0 (−0.4k / +0.1k / +1.0k). Pro srovnání
skutečný zisk TSL0→VOL21 na F1–F3 je +44.6k a VOL_SIDE=red +40.2k. Jde o atribuci, ne kontrafaktuál.

## Event ordering simulátoru (`L/simulator/simulator.py`, Python reference; native je kompilace stejného zdroje)

1. Měřený tržní řádek v čase T: nejprve se aktivují všechny pending akce s `ready_at ≤ T` v pořadí ready_at,
   hodiny = max(now, ready_at) (L805, L969–977); pak se aplikuje řádek (L815); pak právě jeden public callback
   s trades od minulého callbacku (L816, L1283, L1290).
2. `ready_at = now + 5000 µs` pro order/cancel/modify (L857, L891, L910); `now` je čas callbacku nebo private
   eventu, ve kterém strategie akci poslala.
3. Pasivní fill: tržní taker matchuje i proti user makerům (L1170; user taker nikdy proti user makeru).
   Private fill event jde synchronně uvnitř matchingu, maker před takerem (L1218–1220 → L1257), tedy **před**
   public snapshotem téhož řádku. Jump pasivního fillu = posun tržního midu způsobený řádkem, který nás vyplnil
   (stejný event) → interpretace "same-event adverse selection" je správná. Shoda se Sol4 (5/5 lifecycle PASS).
4. Take: fill při aktivaci mezi řádky; mid_next je callback po dalším řádku a **obsahuje vlastní spotřebu tržní
   likvidity** (mid je jen tržní). Kladný jump takes (+0.05…+0.24/lot) je částečně self-impact, ne informace.
5. Nový nález (quirk): aktivace je jednoprůchodová (L969–974). Akce poslaná z private callbacku *během*
   aktivace (např. unwind po `cancel_failed`) se v tomtéž průchodu neaktivuje, i když `ready_at ≤ T`; čeká na
   aktivaci dalšího řádku, proběhne až po řádku T a jeho callbacku a nese čas T. Doklad: hb5-f3 (fixed)
   `u000002821` IOC ready 2620079157, obchod 2620098670 proti `1489055` přidanému řádkem v 2620098670
   (`run.jsonl` seq 6316–6319). Postihuje 0–9 fillů na běh (vesměs unwind); v `decomp.py` ošetřeno, na závěry
   bez vlivu, ale efektivní latence takových akcí je > 5 ms.

## Verdikt

- **Ne carry.** Δcarry>1s je malé a znaménkově nestabilní (−4.1k…+6.5k); Δ MTM je téměř celé post-fill drift
  čerstvých fillů do 1 s ve flag-on intervalech.
- **Selekce, realizovaná selektivním objemem.** HB5→TSL0: víc takes s kladným markoutem ve vysoké vol
  (marginální hodnota forecastu po změně midu; nevylučuje škody z chyb forecastu jinde — pasivní sazba se
  zhoršila). TSL0→VOL21: méně pasivních fillů ve flag-on, kde mají záporný markout; per-lot sazba zbylých
  flag-on fillů se nezlepšuje (F2/F3), RAND20 vylučuje generický objem.
- **Flip:** toxicita flipů je hlavně velikostí (sweep přes 200 lotů), ne horším markoutem na lot. Atribuce
  flip-excess ve flag-on (−41.7k) velikostně odpovídá zisku VOL21/VOL_red. Rozhodne test níže.

## Rozhodující test (spec pro leada; refit protokol)

**Kandidát `tsl0-noflip-hi`.** Base = `hb5_tsl0.py` (TSL0, beze změny forecastu, takes ani edge).
Parametry: `NOFLIP_HI = 1` (0 = baseline), VOL flag stejný jako VOL21 (`VOL_HI = 21.0`, `VOL_WIN_US = 10_000_000`,
součet |Δmid| přes změny tržního midu v okně), `VOL_EDGE = 0`.
Když flag on a strana je redukující (`sign·inv < 0`):
1. v `_side`: `cap = min(cap, −sign·inv − expo)` (kotace smí inventory dostat nejvýš na 0);
2. pokud živé pasivní objednávky této strany (bez take/unwind/cancel-sent) přesahují |inv|, zkrátit nejnovější
   přes `modify_order` (cancel při 0).
Při inv = 0 a ve flag-off beze změny. Zbytkové flipy kvůli 5 ms latenci se měří, nezakazují.

**Měření:** `python experiment.py run --config <tsl0-noflip-hi.json>` s fitem `hb25-ols-v1`, expanding,
5 foldů, initial train fraction 0.375; baseline A = TSL0 refit 31497.52 (856547763c07, identický plán);
reference C = VOL_SIDE red 67491.15 (5d361cd5c752). C − A = +35994.

Předem dané pass/fail (ΔB = PnL(B) − PnL(A), součet 5 foldů):
- **PASS (toxický kanál je flip-excess):** ΔB ≥ +21.6k (≥ 60 % C − A) **a** B > A v ≥ 4/5 foldech **a**
  mechanismus: v diagnostickém refit replayi F2 klesnou flip-excess loty ve flag-on na ≤ 15 % TSL0 (18977).
- **FAIL (toxická je redukce/selekce obecně, flip není zvláštní):** ΔB ≤ +10.8k (≤ 30 % C − A).
- Mezi tím: neprůkazné, nic nepovyšovat.
- Kontrola mimo discovery: ΔB(F4) + ΔB(F5) ≥ −2k. Pro srovnání VOL_red dal na F4+F5 −4.2k vs TSL0.
- Doplňkově: pokud PASS, B by mělo ubrat výrazně méně lotů než C; jinak není oddělený objem a flip.

Predikce před během: ΔB na F1–F3 +25k až +40k; F4+F5 v pásmu ±3k.
Test rozhoduje mechanismus (flip vs redukce), ne hodnotu forecastu.

## Soubory

`decomp.py`, `flip.py`, `tables.py`, `refit_replay.py`; výstupy `decomp_refit.json`, `tables_refit.txt`,
`flip_refit.json`, `flip_refit.txt`, `decomp_fixed_historical.json` (fixed-weight, historické).
Spuštění: cwd = L, `PYTHONPATH=L PYTHONDONTWRITEBYTECODE=1 L/.venv/bin/python <script>`.
