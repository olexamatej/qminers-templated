# r2-20261107-203000z-toxicity-model — kauzální model toxicity pasivních fillů, IOC redukce a robustnost VOL21

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Dominik Huml · claude-opus-5-5 · xhigh.

Stav práce přebíráme z [evidence kampaně](../../research/r2_toxicity_model_20261107/runtime.json).

| Fáze | Stav |
| --- | --- |
| Příprava | [Hotovo](README.md) |
| Měření | [Hotovo](../runs/20261107T210603263159Z-40ccb508c35c/outcome.json) |
| Vyhodnocení | [Hotovo](../../research/r2_toxicity_model_20261107/cycle3_results.json) |
| Začlenění | [Hotovo](README.md) |

Hotová příprava ani začlenění neznamenají prokázanou ziskovost.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL celkem (Σ u foldů) | Vzorkovaný propad | Pokuta | Protokol / fit / plán | Skórovaný čas / účty | PnL průměr na fold | PnL / min | Full-tape PnL | PnL jednotlivých foldů |
| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- | --- | ---: | ---: | --- | --- |
| [20261107T204004117661Z-091a9f490011](../runs/20261107T204004117661Z-091a9f490011/outcome.json) | r2-20261107-203000z-toxicity-model-rioc | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train | Selhalo | — | — | — | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 0/5 folds; unknown duration; seconds unknown; flat-cold-start-market-history-eof-drain-v1; WARNING: missing or incomplete folds | — | — | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | pending — hodnocení není dokončené |
| [20261107T204123271365Z-e837ea93c40b](../runs/20261107T204123271365Z-e837ea93c40b/outcome.json) | r2-20261107-203000z-toxicity-model-rioc-v2 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 61880.2 | 7626 | 543.84 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 12376 | 1650.14 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 19685.16; F2: 7784.0; F3: 10011.0; F4: 10111.0; F5: 14289.0 |
| [20261107T204228425481Z-b72670738fca](../runs/20261107T204228425481Z-b72670738fca/outcome.json) | r2-20261107-203000z-toxicity-model-tox-a | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 45939.6 | 12916 | 427.36 | expanding-walk-forward-v1 / fit=hb25-ols-v1+tox-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 9187.93 | 1225.06 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 17927.5; F2: 213.0; F3: 8097.14; F4: 5680.0; F5: 14022.0 |
| [20261107T204228432051Z-2806feeafdab](../runs/20261107T204228432051Z-2806feeafdab/outcome.json) | r2-20261107-203000z-toxicity-model-tox-b | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 69590.5 | 4320 | 302.5 | expanding-walk-forward-v1 / fit=hb25-ols-v1+tox-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 13918.1 | 1855.75 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 19073.5; F2: 16961.0; F3: 11618.0; F4: 5682.0; F5: 16256.0 |
| [20261107T204845536728Z-2360bd4ce1a8](../runs/20261107T204845536728Z-2360bd4ce1a8/outcome.json) | r2-20261107-203000z-toxicity-model-qi0 | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 65038.8 | 8187.08 | 753.21 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 13007.8 | 1734.37 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 20932.0; F2: 8692.92; F3: 9117.87; F4: 11478.0; F5: 14818.0 |
| [20261107T204845539244Z-103d50fb8b09](../runs/20261107T204845539244Z-103d50fb8b09/outcome.json) | r2-20261107-203000z-toxicity-model-nimp | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 65547.6 | 8870.08 | 1019.41 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 13109.5 | 1747.94 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 20278.66; F2: 8744.92; F3: 11820.01; F4: 10142.0; F5: 14562.0 |
| [20261107T210603263159Z-40ccb508c35c](../runs/20261107T210603263159Z-40ccb508c35c/outcome.json) | r2-20261107-203000z-toxicity-model-d3lim | Dominik Huml · claude-opus-5-5 · xhigh | 88ff641e / train | Dokončeno | 79466.2 | 4513 | 543.84 | expanding-walk-forward-v1 / fit=hb25-ols-v1 / plan=4f4e3444d667 | Σ 5/5 folds; 37.5 min; seconds [1350,1800); [1800,2250); [2250,2700); [2700,3150); [3150,3600); flat-cold-start-market-history-eof-drain-v1 | 15893.2 | 2119.1 | unavailable — tento záznam nedokládá samostatný souvislý full replay; viz případná oddělená evidence | F1: 22492.16; F2: 17300.0; F3: 12752.0; F4: 8711.0; F5: 18211.0 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / kolo | r2-20261107-203000z-toxicity-model / 2 |
| Člen týmu / model / reasoning effort | Dominik Huml / claude-opus-5-5 / high (lead od 20:31 UTC xhigh) |
| Větev | `research/r2-toxicity-model` (worktree `/home/dev/.t3/worktrees/qminers-templated/research-r2-toxicity-model`), vychází z `493639b0` |
| Vytvořeno | 2026-11-07 20:30 UTC |
| Parent a zdroje | [information-first](../r2-20261107-193000z-information-first/README.md) (souběžná kampaň, vlastní no-flip test, vol-vs-trend proxy, VOL_SIDE, VOL sweepy), [KEY_FINDINGS](../KEY_FINDINGS.cs.md) |
| Baseline | TSL0+VOL21 refit `20261107T200914766696Z-cacbe697918a` (75271.16) a TSL0 refit `20261107T200419379116Z-856547763c07` (31497.52); stejný plán (expanding 5 foldů, init 0.375, `hb25-ols-v1`, native) |
| Experimentální kód | `research/r2_toxicity_model_20261107/`, varianty v `experiments/r2-20261107-203000z-toxicity-model/variants/` |

## 1. Hypotézy (zapsáno před prvním měřením, 20:30 UTC)

Scope: pouze R2 train `[67,3600000000)` µs, CSV `88ff641e…`, expanding WF 5 foldů, init 0.375, refit `hb25-ols-v1` na prefixu každého foldu, native backend. Validation/test se neotvírají. R2 train je exponovaný a na stejných 5 foldech už běželo ~30 variant (multiple comparisons) → výsledky jsou vývojová selekce, ne potvrzení. Pět foldů nedává statistickou významnost.

**Společné kritérium kandidáta** (vůči TSL0+VOL21 refit 75271.16): vyšší total, ≥3/5 párových výher, nejhorší fold ≥ 9823 (nehorší), celková penalta ≤ 1009. Jinak archive (negativní výsledek zachovat).

### D1 — model toxicity místo binárního flagu (TOX)

Hypotéza: pokud se pasivní edge per strana rozšiřuje podle kauzálního odhadu očekávaného markoutu pasivního fillu (víceproměnný model fitovaný na prefixu foldu), pak je výběr rozšiřovaných stavů lepší než binární VOL21 (jedna proměnná, ruční práh, symetricky obě strany), protože toxicita závisí i na směru trendu vůči straně, toku a stavu fronty.

Label (proxy maker fillu, nezávisí na našich orderech): z market-only callback řádků `hb25.prepare` (`market.npy`: ts, b, a, bq, aq, bq2, aq2, nb, na, bv, sv). Callback k s `bv_k>0` (agresivní nákupy) = hypotetický pasivní **prodej** na `a_{k-1}`; toxicita `y = mid(t_k + 1 s) − a_{k-1}` ticků/lot. Callback s `sv_k>0` = pasivní **nákup** na `b_{k-1}`; `y = b_{k-1} − mid(t_k + 1 s)`. `mid(t)` = poslední mid s ts ≤ t. Kladné y = ztráta makera. Váha = min(objem strany, 200). Cíl ořezán na [−5, 5]. Do fitu jen eventy s `t_k + 1 s < konec tréninku foldu` a `t_{k-1} − 10 s ≥ 67 µs`.

Rysy (stav po callbacku k−1, tj. před obchodem; online se počítají z aktuálního snapshotu pro fill, který by přišel po něm). s = +1 pro maker na asku (prodej), −1 pro maker na bidu (nákup):
1. `pv10` = Σ|Δmid| přes (t−10 s, t] (stejná definice jako VOL flag),
2. `am10` = |mid_t − mid(t−10 s)|,
3. `sm10` = s·(mid_t − mid(t−10 s)) (trend směrem nepříznivým pro danou stranu),
4. `ltc` = log1p(sekundy od poslední změny midu),
5. `fimb` = s·(bv−sv)/(bv+sv+1) přes (t−1 s, t] (agresivní tok proti makerovi),
6. `spr` = min(a−b, 5),
7. `lq` = log1p(market fronta na touchi strany makera: aq pro prodej, bq pro nákup).

Strana vůči inventory (increase/reduce/flip) **nemůže být rys market-only labelu** (label je nezávislý na našem inventory). Proto se neučí; politika je vůči inventory symetrická a vliv strany se měří jako vedlejší produkt (pokud D1 vyhraje převážně na redukční straně, souhlasí to s VOL_SIDE souběžné kampaně).

Model: vážená ridge regrese (alpha 1.0 na standardizovaných rysech, standardizace z prefixu), společná pro obě strany (rysy jsou orientované stranou). Fit per fold na expanding prefixu (fit recipe `hb25-ols-v1+tox-v1`: hb25 část beze změny, tox fit navíc ze stejného `market.npy`). Koeficienty a standardizace se zapisují do `fit.json` → vedlejší produkt: standardizované koeficienty `pv10` vs `am10`/`sm10` (vol vs trend). Samostatnou proxy analýzu nedělám.

Práh: `τ` = kvantil predikované toxicity na prefixových label eventech na úrovni `1 − p_vol`, kde `p_vol` = podíl prefixových label eventů s `pv10 > 21` (aktivace VOL21 v prefixu). Tím má TOX stejnou četnost aktivace jako VOL21 → test řazení stavů, ne množství rozšíření.

Dvě předem zvolená nastavení (žádný grid):
- **TOX-A** (náhrada VOL flagu, binární per strana): nad TSL0, edge strany s += 1.0, když `tox_s > τ`. Vůči VOL21 se liší jen výběrem stavů a per-stranovostí.
- **TOX-B** (spojitý nad VOL21): edge strany s += max(VOL21 přídavek 1.0·flag, min(2.0, max(0, 1.0 + (tox_s − τ))) pokud `tox_s > τ` jinak 0). Tj. VOL21 + navíc až +2 tick, když model vidí vyšší toxicitu, a per-stranové rozšíření i mimo VOL flag.

Online výpočet rysů musí odpovídat offline referenci (test na stejných callbacích); flag off = přesná parita s rodičem (TSL0 resp. TSL0+VOL21).

### D2 — redukce přes IOC ve vysoké volatilitě (RIOC)

Hypotéza: místo čekání na toxický pasivní redukční/flip fill snížit pozici IOC na touchi, když je VOL21 flag aktivní a forecast je proti pozici, protože takes mají kladné markouty i ve ztrátových foldech a pasivní redukční/flip fills ve vysoké vol jsou toxické.

Nastavení (jediné, nad TSL0+VOL21): když `vsum > 21`, `|inv| ≥ 50`, `inv·pred < 0` (forecast proti pozici), není pending take/unwind a od posledního RIOC uplynula ≥ 1 s → IOC na opačném touchi pro `min(|inv|, market fronta na touchi)` lotů (cíl flat, nikdy flip). Flag off = parita s TSL0+VOL21.

### D3 — oddělení směrové pozice od spread capture

Nejdřív read-only přezkum, zda/jak byly `FLIP`, `LIM_K`, `LIM0`, `LIM_HYST`, `TAKE_SLOW_TH`, `SLOW_EMA_US` testovány (R1) a zda běžely na R2. Až pak max 1–2 R2 refit WF běhy nad TSL0+VOL21 zapsané sem před během.

### D4 — robustnost VOL21 (bez nových replayů)

Párový rozdíl PnL VOL21−TSL0 po 30 s a 60 s blocích uvnitř foldů z `pnl.csv` receiptů (1 s vzorky), koncentrace (kolik top bloků nese 50 %/100 % zisku, total po odstranění top-5), fold-stratifikovaný kruhový blokový bootstrap (bloky 60 s), leave-one-fold-out. Kontroly: VOL21 − RAND20 (objemově srovnatelné), VOL_RED − TSL0. Popisné; bootstrap uvnitř foldů nepokrývá nejistotu mezi režimy.

### Doplnění před měřením — revize 2 (20:41 UTC, žádný TOX/RIOC běh ještě neproběhl)

Souběžná kampaň (lead `research/r2-information-first` b3ffc1c) hlásí statické baseline na stejném refit plánu: **A** = TSL0+EDGE2 1.5 (`…283e0ac760ad`, 54420.87, ~52 % zisku VOL21), **MAX_IMPROVE 0** (`tsl0_noimp.py`, 56524.41, +25027 vs TSL0, pomáhá i F4/F5), **C** = A+VOL21 (`…f4362ab1a83e`, 83142.00; C−A neprošlo jejich out-of-discovery kritériem). Toxicita by tedy mohla jen znovu objevovat efekt spread≥2 / zlepšování uvnitř spreadu. Proto ([hypothesis-r2.json](hypothesis-r2.json)):

- 8. rys `s2` = 1[spread ≥ 2] (kontrola; poměr koeficientů `s2` vs `pv10` se reportuje per fold). Zlepšování uvnitř spreadu nemůže být rysem market-only labelu (hypotetický maker stojí na touchi) — měří se jen v rozkladu fillů (Opus-B).
- Primární kritérium beze změny (vs TSL0+VOL21). Sekundární, jen interpretace: TOX nese informaci nad statický spread efekt jen pokud TOX-A > max(A, MAX_IMPROVE 0) a ≥3/5 párových výher vs MAX_IMPROVE 0. Všechny běhy se reportují i vs TSL0 a C.
- D4: blokovou robustnost už úplněji provedl Opus C souběžné kampaně (`research/r2_opus_c_evidence_20261107/` v jejich větvi; autokorelace 60 s bloků 0.40, Bonferroni, F4–F5 VOL21−TSL0 −865 [−6.3k, +5.5k]). Moje čísla výše s nimi souhlasí v totalech a foldech; dále je nepočítám a odkazuji na ně. Navíc přidávám jen 30 s variantu a „bez top-5 bloků“.

Referenční běhy souběžné kampaně (stejný plán `4f4e3444…`, refit `hb25-ols-v1`, záznamy v jejich worktree `experiments/runs/`, commit `e951a28`): MAX_IMPROVE 0 `20261107T203420243873Z-54d732f88709` 56524.41, foldy [15777, −11607, 11673, 19643, 21039], penalta 902.59 (post-hoc mechanismus test; `tsl0_noimp.py` sha256 `472b73fe…`); A `20261107T202913430924Z-283e0ac760ad` 54420.87; C `20261107T202913449699Z-f4362ab1a83e` 83142.00; NOFLIP_HI `20261107T203702510241Z-f76ae8ee306f` 49032.95. Purged-K-fold (jen doplněk): MAX_IMPROVE 0 `…07a8e40ec06a` 98944.76, 5/5 vs PK TSL0 `…d80db8b68069`.

Další reference (20:43 UTC, od souběžné kampaně, commit `7074b9f`): TSL0+MAX_IMPROVE 0+NOFLIP_HI (NNF) expanding `20261107T203857195521Z-9384d1d9921f` 69160.35, foldy [12665, 662, 15570, 19756, 20508], penalta 996.65; prošlo jejich předem daným kritériem. Rozhodnutí leadu (před TOX/RIOC výsledky): TOX a RIOC běží podle registrace nad TSL0 / TSL0+VOL21. Port na základ NNF se zaregistruje jako samostatná revize **jen pokud** TOX-A/TOX-B nebo RIOC splní primární nebo sekundární kritérium — jinak by šlo o další srovnání na stejných foldech bez důvodu (multiple comparisons).

### D1 vedlejší produkt — koeficienty toxicity po foldech (in-sample prefix, Sol-TOX `bc5b278`, `research/r2_toxicity_model_20261107/tox_fits.json`)

Standardizované koeficienty (pořadí pv10, am10, sm10, ltc, fimb, spr, lq, s2); vážené R² 0.029–0.038, Spearman 0.12–0.15 in-sample, intercept +0.03..+0.10 tick/lot, τ 0.20–0.23, p_vol 0.22–0.28.

| Fold fitu | pv10 | am10 | sm10 | ltc | fimb | spr | lq | s2 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | .175 | .007 | .058 | .027 | .158 | −.186 | −.117 | .190 |
| 2 | .057 | .024 | .180 | −.003 | .133 | −.099 | −.155 | .106 |
| 3 | .139 | .002 | .065 | −.014 | .134 | −.188 | −.171 | .221 |
| 4 | .126 | .020 | .017 | −.016 | .144 | −.171 | −.168 | .197 |
| 5 | .143 | −.001 | −.035 | −.012 | .148 | −.159 | −.163 | .182 |

Měření (popisné, in-sample, proxy label, ne náš PnL): path-vol `pv10` má kladný koeficient ve všech prefixech, i když je v modelu |trend| (`am10`, ≈0) a orientovaný trend (`sm10`, nestabilní: +0.18 v prefixu do 1800 s, −0.04 do 3150 s). Stabilní jsou tok proti makerovi `fimb` (+0.13..+0.16), fronta na touchi `lq` (−) a spread (`s2` +, `spr` −; korelované, interpretovat společně). Hypotéza: na proxy labelu nese vol informaci nad |trend|; zda to platí pro naše skutečné fills, ověřuje Opus-A.

## 2. Mechanismus (navrženo, zatím neověřeno)

Viz D1–D3. Tox fitter a strategie jsou kauzální: fit jen z prefixu před foldem, online rysy jen z minulých callbacků; strategie zůstává jeden soubor s numpy-free online výpočtem a koeficienty dodanými fit adapterem (pro submission by se koeficienty zafixovaly z celého R2 train).

## 3. Výsledky

### Průběžné pokusy

| UTC | Člen / model / effort | Akce | Výsledek |
| --- | --- | --- | --- |
| 2026-11-07 20:30 | Dominik Huml / claude-opus-5-5 / high | Registrace D1–D4, D4 výpočet | viz níže |
| 2026-11-07 20:33 | Dominik Huml / claude-opus-5-5 / high | D4 párové bloky (`research/r2_toxicity_model_20261107/paired_blocks.py`, výstupy `paired_*.json`) | viz D4 níže |
| 2026-11-07 21:30 | Dominik Huml / gpt-6.1-sol / xhigh | Integrace celé větve přes `--no-ff`, kontrola spojení evaluátorů | 39 testů + 7 subtestů, katalog 12/12, audit D3 reprodukován; žádné nové ekonomické joby |

### D4 — výsledek (měření z pnl.csv receiptů, 20:33 UTC; čeká na nezávislé ověření Opus-B)

| Srovnání | Δ total | Δ po foldech | + / − 60 s bloky | top bloky pro 50 % | Δ bez top-5 bloků (60 s) | bootstrap p05–p95 (fold-strat., 60 s bloky) | leave-one-fold-out min |
| --- | ---: | --- | --- | ---: | ---: | --- | ---: |
| VOL21 − TSL0 | +43774 | +3677 / +27586 / +13375 / −1623 / +758 | 14 / 16 | 2 | **+2158** | 14.5k – 77.0k | 16187 (bez F2) |
| VOL21 − RAND20 | +50774 | +1764 / +24392 / +15466 / +3401 / +5750 | 27 / 13 | 3 | +15994 | 24.6k – 79.6k | 26382 |
| VOL_RED − TSL0 | +35994 | +4071 / +23142 / +12989 / −1810 / −2398 | 16 / 15 | 2 | −2206 | 10.0k – 65.5k | 12852 |

Měření: zisk VOL21 proti TSL0 je soustředěn do několika minut (2 bloky 60 s nesou polovinu, bez top-5 bloků zbývá +2.2k; ve F4/F5 jen 1–2 z 8 bloků kladné). Proti objemově srovnatelnému náhodnému rozšíření je výhoda široká (27/40 bloků, bez top-5 stále +16k). Interpretace (hypotéza): VOL21 funguje jako pojištění proti několika toxickým epizodám — mimo ně platí za rozšíření podobně jako náhodné rozšíření, jen méně. Bootstrap uvnitř foldů ignoruje nejistotu mezi režimy a autokorelaci inventory přes bloky, takže p05 > 0 nelze číst jako významnost.
| 2026-11-07 20:45 | Dominik Huml / claude-opus-5-5 / xhigh (implementace Sol-TOX gpt-6.1-sol/low, Sol-RIOC gpt-6.1-sol/low) | Cyklus 1: TOX-A, TOX-B, RIOC (refit) | viz cyklus 1 |
| 2026-11-07 20:48 | Dominik Huml / claude-opus-5-5 / xhigh | Revize 3: QI0, NIMP (microprice) registrováno a spuštěno | čeká |

### Cyklus 1 — výsledky (R2 train expanding WF, plán `4f4e3444`, refit; srovnání `research/r2_toxicity_model_20261107/cycle1_results.json`)

První RIOC běh `20261107T204004117661Z-091a9f490011` selhal při startu (runner předává `params` konstruktoru; varianta je měla jen jako konstanty třídy) — zachován; přeregistrováno jako `-rioc-v2` s `params {}` a stejnými hodnotami ve třídě.

| Varianta | Run | Total | Foldy | Penalta | Loty | Δ vs VOL21 (výhry) | Δ vs TSL0 | Δ vs A / NOIMP / NNF | Rozhodnutí |
| --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- |
| TOX-A (model, binární per strana, místo VOL) | `20261107T204228425481Z-b72670738fca` | 45939.64 | 17928 / 213 / 8097 / 5680 / 14022 | 427 | 375911 | −29332 (0/5) | +14442 | −8481 / −10585 / −23221 | **archive** |
| TOX-B (model navíc k VOL21, až +2) | `20261107T204228432051Z-2806feeafdab` | 69590.50 | 19074 / 16961 / 11618 / 5682 / 16256 | 303 | 325006 | −5681 (1/5) | +38093 | +15170 / +13066 / +430 | **archive** (primární kritérium nesplněno) |
| RIOC (IOC redukce ve vysoké vol) | `20261107T204123271365Z-e837ea93c40b` | 61880.16 | 19685 / 7784 / 10011 / 10111 / 14289 | 544 | 464786 | −13391 (1/5) | +30383 | +7459 / +5356 / −7280 | **archive** |

Měření: model-řazená per-stranová toxicita (TOX-A) prohrála s binárním symetrickým VOL21 ve všech 5 foldech a je pod statickými A i MAX_IMPROVE 0 → sekundární kritérium nesplněno, **informace nad statický efekt spreadu nebyla prokázána**. TOX-B zlepšil F2 (+5.5k vs VOL21), jinde ztrácí; nižší penalta (303) a objem. RIOC ztrácí proti VOL21 ve 4/5 foldech. Interpretace (hypotéza): proxy label na touchi má nízkou vysvětlenou varianci (R² ~0.03) a per-stranové rozšíření ruší symetrii, která u VOL21 chrání před flipem na obou stranách; IOC redukce platí spread častěji, než ušetří. Ověření proxy labelu na skutečných fillech běží (Opus-A).

### TOX-v2 — rysy zapsané předem (20:50 UTC, před implementací i měřením; na žádost rootu po `research/r2_market_anatomy_20261107`)

v1 rysy + (s = strana makera, qi = objemová, ni = počtová nerovnováha na touchi): 9 `sqi` = s·qi; 10 `nqd` = 1[ni·qi < 0]; 11 `sqi_nqd` = sqi·nqd; 12 `ljmp` = log1p(min(s od posledního |Δmid| ≥ 5 ticků, 60)); 13 `ldep` = log1p(bq+aq+bq2+aq2); 14 `dlq` = změna log fronty na straně makera za 1 s. Stejný label/ridge/τ. Jediné nastavení k měření: TOX-B politika s v2 modelem (`tsl0_tox2_b.py`, recipe `hb25-ols-v1+tox-v2`); kandidát a kritérium (stejné primární) se zaregistrují před během. Implementace Sol-TOX2.
| 2026-11-07 20:52 | Dominik Huml / claude-opus-5-5 / xhigh | Revize 3 výsledky; integrace Opus-A (claude-opus-5-5/xhigh, `6b1e345`) a Opus-B (claude-opus-5-5/xhigh, `d1805b8`); registrace offline brány revize 4 | viz níže |

### Revize 3 — výsledky (refit, `cycle2_results.json`)

| Varianta | Run | Total | Foldy | Penalta | Δ vs VOL21 (výhry) | Δ vs TSL0 | Rozhodnutí |
| --- | --- | ---: | --- | ---: | --- | ---: | --- |
| QI0 (QI_SCALE 0) | `20261107T204845536728Z-2360bd4ce1a8` | 65038.79 | 20932 / 8693 / 9118 / 11478 / 14818 | 753 | −10232 (1/5) | +33541 | **archive** |
| NIMP (microprice z NI) | `20261107T204845539244Z-103d50fb8b09` | 65547.59 | 20279 / 8745 / 11820 / 10142 / 14562 | 1019 | −9724 (1/5) | +34050 | **archive** |

Měření: odstranění ani přepnutí objemové microprice korekce na počet orderů nezlepšilo TSL0+VOL21; obě prohrávají 4/5 foldů. NIMP > QI0 o 509 při 2/5 párových výhrách → podle předem daného pravidla nerozhodnuto, NI nenese prokazatelně lepší fair informaci. Nepodmíněný rozpor NI/QI z market anatomy se tedy přes fair korekci nepřenesl do PnL.

### Opus-A — validace proxy labelu (`research/r2_toxicity_model_20261107/proxy_label_validation.md`)

Verdikt: **částečně platný**. Proxy label sedí na markout našich fillů na řádku (Pearson 0.995, 92.9 % pasivních lotů se plní na předchozím touchi), ale D1 model **neřadí toxicitu našich skutečných fillů** ve F4–F5 lépe než pv10 (Spearman +0.002..+0.040; 90% CI rozdílu vždy obsahuje 0, u inside-spread fillů je model horší). Nejvážnější vada designu: label oceňuje fill na touchi, takže zahrnuje polovinu spreadu → rysy spreadu/fronty se učí „spread capture“, a nejtoxičtější populace (inside-spread fills při spread ≥ 2: +0.98 / +0.72 tick/lot) dostává nízké skóre. TOX-A v čase F4–F5: per stranu aktivní ~18.5 %, obě strany jen 2.4 % (VOL21 13 % obě) → ~93 % jednostranné, tj. směrový skew, ne srovnání řazení. Role fillu (navyšující +0.159 vs redukční/flip −0.200) dělí toxicitu víc než kterýkoli rys. Selekční efekt: skill na proxy eventech (0.100) pochází hlavně z eventů, kde jsme filled nebyli.

### Opus-B — spread vs toxicita (`research/r2_toxicity_model_20261107/spread_vs_toxicity_confound.md`)

VOL21 − TSL0 (+43.8k) = **A − TSL0 +22.9k (52 %, statické EDGE2, bez vol informace)** + **B − A +14.2k (33 %, vol flag jen při spread 1; 81 % z F2, F4/F5 mírně záporné)** + VOL21 − B +6.6k (15 %). V epizodě F2 2040–2160 s: TSL0 −23.1k, MAX_IMPROVE 0 −18.3k, A −7.5k, B = VOL21 +4.5k, C +11.1k; výhoda VOL21 je v pohybu inventory proti midu (+29k), ne v lepších cenách fillů (−5.9k); TSL0 měnil znaménko inventory 294× vs 123×. Není to efekt zlepšování uvnitř spreadu. Kontrola D4: moje čísla přepočtena z raw identicky; ořez top-5 i bottom-5 bloků ponechá +6.0k (60 s) / +14.9k (30 s); 10/40 bloků je přesně 0 (politiky shodné při vypnutém flagu). Závěr pro kampaň: baseline pro toxicitu má být A nebo B, ne TSL0.

### Revize 4 — offline brána před dalším TOX WF ([hypothesis-r4.json](hypothesis-r4.json), zapsáno před výsledky TOX-v2)

TOX-v2 WF poběží **jen pokud** v2 model (label touch-proxy nebo adverse-move `s·(mid(t+1s) − mid_{k−1})` fitovaný jen na spread==1) projde offline bránou: rozdíl Spearman(model) − Spearman(pv10) na spread==1 at-touch pasivních fillech TSL0 i VOL21 refit, 90% blokový bootstrap CI > 0 ve F4 **a** F5 zvlášť. Pokud projde: jeden kandidát na základu A (TSL0+EDGE2 1.5), τ per strana srovnaný podle časového podílu, kritérium vs B a C. Jinak D1 končí „řazení toxicity neprokázáno“.
| 2026-11-07 21:00 | Dominik Huml / claude-opus-5-5 / xhigh (gate Opus-A claude-opus-5-5/xhigh `a76b258`) | Revize 4 offline brána | **neprošla → D1 uzavřen** |

### Revize 4 — výsledek offline brány (`research/r2_toxicity_model_20261107/tox_gate.md`, `tox_gate.json`)

Statistika Spearman(model, realizovaná 1 s ztráta fillu) − Spearman(pv10, totéž) na spread==1 at-touch pasivních fillech TSL0 (902 / 988) a VOL21 (774 / 889) refit ve F4 / F5; 90% blokový bootstrap (60 s, 2000×); fity jen z proxy eventů končících před začátkem hodnoceného foldu.

| Rameno | TSL0 F4 | TSL0 F5 | VOL21 F4 | VOL21 F5 | Projde |
| --- | --- | --- | --- | --- | --- |
| L1 (touch proxy) v1 | +0.019 [−0.064, +0.124] | −0.005 [−0.084, +0.090] | +0.029 [−0.057, +0.143] | +0.018 [−0.068, +0.118] | ne |
| L1 v2 | +0.030 [−0.048, +0.124] | −0.027 [−0.089, +0.059] | +0.042 [−0.039, +0.148] | −0.027 [−0.105, +0.066] | ne |
| L2 (adverse move, spread 1) v1 | +0.035 [−0.058, +0.148] | +0.002 [−0.082, +0.106] | +0.038 [−0.055, +0.160] | +0.023 [−0.074, +0.129] | ne |
| L2 v2 | +0.045 [−0.049, +0.165] | −0.015 [−0.085, +0.086] | +0.054 [−0.042, +0.180] | −0.017 [−0.102, +0.098] | ne |

Všechny CI obsahují 0, v2 bodové odhady jsou ve F5 záporné; všechny |ρ| ≤ 0.056. Nezávislá v1 implementace Opus-A se shoduje s `experiment_tools/tox.build` na nulu a reprodukuje `tox_fits.json`. **Rozhodnutí podle registrace: žádný TOX-v2 WF běh; D1 uzavřen jako „řazení toxicity našich fillů neprokázáno“.** Sol-TOX2 (implementace v2) zrušen; v1 fitter (`experiment_tools/tox.py`, recipe `hb25-ols-v1+tox-v1`) a strategie `tsl0_tox*.py` zůstávají jako znovupoužitelný mechanismus. Popisně (mimo bránu): redukční/flip filly ztrácejí méně než navyšující (lotově vážená 1 s ztráta −0.20..−0.26 vs −0.05..−0.11; CI obsahují 0).

Souhrnná interpretace D1 (hypotéza, ne měření): na R2 train je z market-only stavu predikovatelná toxicita kotace na touchi, ale ne toxicita **našich** fillů — politika už se predikovatelné toxicitě vyhýbá (selekce) a zbylá ztráta pochází hlavně z inside-spread fillů při spread ≥ 2 a z jedné epizody F2, kterou lépe pokrývá statické EDGE2 a symetrický vol flag.

Sol-TOX2 (gpt-6.1-sol/low) dokončil v2 implementaci dřív, než dorazilo zrušení (`ee00528`, testy `tests/test_tox.py` + `tests/test_tox2.py`: 12 passed, ověřeno leadem). Integrováno jako **neměřený** znovupoužitelný mechanismus (recipe `hb25-ols-v1+tox-v2`, `variants/tsl0_tox2_b.py`). Křížová kontrola: průměry všech 14 rysů na prefixu F4 (22 235 eventů) z `tox.build_v2` se shodují s nezávislou implementací Opus-A (`tox_gate_feature_stats.json`) na 4 desetinná místa; koeficient `sqi` je záporný ve všech foldech v obou implementacích (Sol: −0.05..−0.11). In-sample v2 R² 0.040–0.050, Spearman 0.14–0.18 (proxy label, ne naše filly).

### D3 — historie flagů (Luna-D3 gpt-6-luna/xhigh, `b13b62a`, `research/r2_toxicity_model_20261107/d3_flags_history.md`)

Zaznamenáno: na R1 train okně c (single window, pevný HB1 prediktor) kauzální FLIP 54 576, FLIP s deadbandem 107 168, LIM_K=1 105 684 vs HB1 117 003; i s orákulem (MIX=1) všechny pod HB1 (90 621 / 202 913 / 222 963 vs 234 481) — restriktivní politiky ztrácely snížením flip/spread-capture objemu. Žádný ze 44 R2 runner běhů tyto flagy nezapnul. Interpretace: R1 důkaz mluví proti oddělení směrové pozice od spread capture; na R2 netestováno. Návrh 0–1 nastavení dělá Opus-C.

### D4 doplněk — purged-K-fold B vs A (souběžná kampaň, revize 14, na náš návrh; doplňková diagnostika, ne benchmark)

B (`tsl0_e2_vol21s1`, A + VOL21 jen při spread 1) PK `20261107T205417000973Z-ff88833c3cf6` = 95922.48, bloky [28257, 14239, 26905, 9762, 16760]. B − A po blocích [+1674, −1034, +15233, +2302, −915]; mimo blok 3 (obsahuje F2 epizodu) součet +2027, kladné 2/4 → podle jejich předem daného pravidla **nejisté**. Purged K-fold trénuje i na budoucnosti a není OOS. Shrnutí D4: spread-1 volatilitní efekt (33 % zisku VOL21 nad TSL0) je převážně jedna epizoda; mimo ni malý a smíšený. Robustní část zisku VOL21 je statické rozšíření při spread ≥ 2.

### Revize 5 — D3-1: výsledek a uzavření kampaně

Registrace [hypothesis-r5.json](hypothesis-r5.json) a kandidáta předcházela měření
(`6b2575ff`). Běh [`20261107T210603263159Z-40ccb508c35c`](../runs/20261107T210603263159Z-40ccb508c35c/outcome.json)
začal 21:06:03 UTC a skončil 21:06:57 UTC, před doručením pokynu o vzdáleném
runneru. Zachován původní běh i jeho atribuce: Dominik Huml / claude-opus-5-5 / xhigh.
Audit, interpretaci a uzavření po obnovení provedl Dominik Huml / gpt-6.1-sol / high.

| Varianta | Total | Foldy | Nejhorší fold | Penalta | Rozhodnutí |
| --- | ---: | --- | ---: | ---: | --- |
| D3-1: EMA 10 s, LIM_K 20, LIM0 4, LIM_LO 0 | 79466.16 | 22492.16 / 17300 / 12752 / 8711 / 18211 | 8711 | 543.84 | **archive** |

**Předem stanovené kritérium neprošlo:** nejhorší fold 8711 je pod absolutním
minimem 9823. D3-1R proto podle registrace nepoběží. Kandidát se nepromuje.

Historický rozdíl proti VOL21 je +4195, párově +585 / +5804 / −1170 / −1112 / +88
(3/5 výher). F1+F4+F5 dohromady dávají −439; součet mimo F2 je −1609. Rozdíl
proti referenci C je −3675. Tyto rozdíly jsou **popisné srovnání historie**:
`experiment.py compare` odmítá `execution_source`, protože mezi referencí a D3
přibyly TOX recepty v evaluátoru. Dataset, plán, nastavení, native engine a všech
pět HB25 fit receipts se shodují; přesto není splněna striktní shoda zdrojů.
Matched baseline se znovu neměří, protože D3 již nesplnil vlastní absolutní
podmínku a další měření by nezměnilo rozhodnutí o podmíněné ablaci.

Audit lze zopakovat bez replaye a bez čtení validation/test dat:

```bash
PYTHONPATH=. .venv/bin/python research/r2_toxicity_model_20261107/audit_d3.py
```

Výstup je uložen v `research/r2_toxicity_model_20261107/cycle3_results.json`.
Ověřuje 27 hashů zmrazeného zdroje, identitu všech fitů a přesnou obnovu bajtů
rodiče po vrácení čtyř změněných konstant. Původní probe Opus-C ověřil EMA proti
offline výpočtu na 491954 callbacks a limity bez rozdílu; na prefixu zaznamenal
19 fillů za zmenšeným limitem (1.8k lotů). Celofoldový flag-off replay a audit
těchto fillů na hodnocených foldech nebyly provedeny. Tyto mezery omezují
mechanistickou interpretaci; výsledek není důkaz směrové predikční výhody.

Kontrola při obnovení: `tests/test_tox.py`, `tests/test_tox2.py`,
`tests/test_rioc.py` a `tests/test_evaluation.py` prošly, celkem 31 testů.
Katalogový test nejprve zachytil neobnovené pohledy po dokončení D3. Po
`experiment.py catalog --write` prošlo všech 12 testů
`tests/test_experiment_catalog.py` a `catalog --check` hlásí `stale: []`.
Zůstal jeden deprekační warning z pytest pluginu Dash.

Kampaň uzavírá D1 (TOX a offline brána), D2 (RIOC), D3 a microprice varianty jako
negativní podle jejich kritérií. D4 ponechává přínos volatility mimo hlavní
epizodu nejistý. Pět opakovaně používaných foldů neposkytuje nové nezávislé
potvrzení. Implementace a neúspěšné pokusy zůstávají zachované. Žádné nové
ekonomické joby se při obnově nespouštěly; budoucí vhodné WF joby patří na
autorizovaný vzdálený runner. Validation/test ani submission se neotevírají.


### Integrace celé historie na main

Checkpoint `ef38c76f` se začleňuje jako druhý rodič merge commitu přes `--no-ff`
na aktuální vzdálený main (výchozí `4139a959`) v izolovaném checkoutu. Všech 61
příchozích commitů včetně registrací, negativních pokusů a návazné historie
information-first zůstává zachováno; sdílený lokální main se nemění.

Konflikty evaluátoru slučují TOX-v1/v2 recepty s HB8, cache, paralelními foldy
a observéry z main. Kontrola workeru ověřuje aplikaci obou TOX fitů s cache i
bez ní. Nad sloučeným zdrojem prošlo 39 behavior/evaluation testů a 7 subtestů,
včetně native parity a HB8 fitu, a 12 katalogových testů; `catalog --check`
hlásí `stale: []`. Native backend byl sestaven z aktuálních zdrojů a ověřen
jako `simulator._engine_native`. Zůstává deprekační warning pytest pluginu Dash.

Audit D3 znovu ověřil 27 frozen hashů, identitu pěti HB25 fitů a exact-source
flag-off. Původní atribuce a zmrazené receipts se nemění. Runtime
`TOX.integrate` je uzavřen jako `done`; rozhodnutí zůstává `archive`, D3-1R se
nespouští a mezery uvedené v původním auditu zůstávají platné. Integraci a její
ověření provedl Dominik Huml / gpt-6.1-sol / xhigh.


### Doplnění uživatele při integraci: celý tape a jednotlivé úseky

Dne 2026-11-07 uživatel výslovně autorizoval měření a reporting celé veřejné R2
pásky jako výjimku z dosavadního train-only přístupu. Optimalizační benchmark
zůstává pět expanding foldů v train; výjimka není submission oprávnění. Otevřená
veřejná páska se nesmí vydávat za nezávislý holdout. Původní registrace, atribuce
a receipts se zachovávají. Tato integrace žádný nový full-tape replay neprovedla.

Dataset všech níže uvedených běhů je
`88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4`.
Celý veřejný tape má eventy od 67 do 5999996013 µs; požadovaný souvislý replay
pokrývá `[67, 5999996014)` µs. Full-tape PnL musí pocházet z jednoho takového
replaye s jedním stavem účtu, nikoli ze součtu foldů nebo extrapolace.

Níže uvedená měření mají pět samostatných resetovaných účtů s refitem z dostupné
minulosti a rekonstrukcí knihy z prefixu. Nejde o rozdíl PnL uvnitř souvislého
replaye. Přesné měřené intervaly v µs jsou:

| Fold | Interval `[start, end)` µs |
| --- | --- |
| F1 | `[1350000041, 1800000032)` |
| F2 | `[1800000032, 2250000024)` |
| F3 | `[2250000024, 2700000016)` |
| F4 | `[2700000016, 3150000008)` |
| F5 | `[3150000008, 3600000000)` |

Baseline pro historické srovnání je VOL21 v prvním řádku. Její dataset, foldy
a engine se shodují; striktní source kompatibilitu je nutné posuzovat přes
`compare`. D3 má zdokumentovaný rozdíl `execution_source`, proto jeho delta
zůstává pouze popisná. Source SHA-256, parametry i všechny fit artefakty každého
řádku jsou ve zmrazeném `request.json` a adresáři příslušného běhu.

| Kandidát / frozen request | F1 / F2 / F3 / F4 / F5 PnL | Agregace WF | Full-tape PnL |
| --- | --- | ---: | --- |
| [tsl0-vol21](../runs/20261107T200914766696Z-cacbe697918a/request.json) | 21907.16 / 11496.00 / 13922.00 / 9823.00 / 18123.00 | 75271.16 | unavailable (viz blokátor níže) |
| [rioc](../runs/20261107T204004117661Z-091a9f490011/request.json) | unavailable: pokus selhal před replayem | unavailable | unavailable (viz blokátor níže) |
| [rioc-v2](../runs/20261107T204123271365Z-e837ea93c40b/request.json) | 19685.16 / 7784.00 / 10011.00 / 10111.00 / 14289.00 | 61880.16 | unavailable (viz blokátor níže) |
| [tox-a](../runs/20261107T204228425481Z-b72670738fca/request.json) | 17927.50 / 213.00 / 8097.14 / 5680.00 / 14022.00 | 45939.64 | unavailable (viz blokátor níže) |
| [tox-b](../runs/20261107T204228432051Z-2806feeafdab/request.json) | 19073.50 / 16961.00 / 11618.00 / 5682.00 / 16256.00 | 69590.50 | unavailable (viz blokátor níže) |
| [qi0](../runs/20261107T204845536728Z-2360bd4ce1a8/request.json) | 20932.00 / 8692.92 / 9117.87 / 11478.00 / 14818.00 | 65038.79 | unavailable (viz blokátor níže) |
| [nimp](../runs/20261107T204845539244Z-103d50fb8b09/request.json) | 20278.66 / 8744.92 / 11820.01 / 10142.00 / 14562.00 | 65547.59 | unavailable (viz blokátor níže) |
| [d3lim](../runs/20261107T210603263159Z-40ccb508c35c/request.json) | 22492.16 / 17300.00 / 12752.00 / 8711.00 / 18211.00 | 79466.16 | unavailable (viz blokátor níže) |

Přesná identita zdrojů:

- `tsl0-vol21`: `experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py`, SHA-256 `d0dd49d0312a65dbd86162713886daa742ea68f5e288e99d962bb9221577b495`.
- `rioc`: `experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_vol21_rioc.py`, SHA-256 `f92c196b1a8bd56694606d45057eb4c4efbd07fb2e07a52466e09f5ea17d0a45`.
- `rioc-v2`: `experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_vol21_rioc.py`, SHA-256 `f92c196b1a8bd56694606d45057eb4c4efbd07fb2e07a52466e09f5ea17d0a45`.
- `tox-a`: `experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_tox_a.py`, SHA-256 `6556bf78319dc427cde293911070c7738f5fe4097d931b9d2562431e1ab7f714`.
- `tox-b`: `experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_tox_b.py`, SHA-256 `e3dbbfe2f6273e302b2f542a2acbfc0dfc2e1a37abc7a0e09ea185e12087d0f1`.
- `qi0`: `experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_vol21_qi0.py`, SHA-256 `ca2e0737bc7daf320b7beeb792456048d0ab149c1ad7c3146b44b45b81e49921`.
- `nimp`: `experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_vol21_nimp.py`, SHA-256 `789fd61bf246adbb3686a0060d5043984333c3cbefb4f7fa1010ed7a2fde328c`.
- `d3lim`: `experiments/r2-20261107-203000z-toxicity-model/variants/tsl0_vol21_d3lim.py`, SHA-256 `ae07d6d80030f6c8ba2188607252beaa2edb477ca509058e6cebd57af03840e6`.

**Blokátor full-tape měření:** ověřený `GET /health` vrátil HTTP 200,
`expanding-walk-forward-v1`, pět foldů, počáteční trénovací podíl 0.375 a správný
R2 hash. Dokumentované API (`POST /jobs`, `GET /jobs/<id>`, `GET /health`;
[implementace](../../runner/service.py), [návod](../../runner/README.md)) přijímá
samostatný Python zdroj a metadata; nenabízí volbu souvislého full-tape replaye
ani explicitního TOX-v1/v2 fit receptu. Před full-tape měřením musí vzdálený
runner tento režim zpřístupnit a pro kandidáta i baseline zachytit jednoznačný
zmrazený model a srovnatelné počáteční podmínky. WF refity nejsou jeden zmrazený
model pro celý tape. Full-tape údaj proto není dopočten ani nahrazen lokálním
backtestem. Nové experimenty a sweeps patří na autorizovaný vzdálený runner;
capability URL není součástí evidence.


Při publikaci přibyly na main souběžné změny včetně receptu
`hb8-flow-ewma-v1`. Jsou připojené dalšími merge commity bez přepisování
původního toxicity merge `016847f5`. Po spojení všech fit receptů prošlo finální
ověření 44 testů a 7 subtestů (`test_tox`, `test_tox2`, `test_rioc`,
`test_evaluation`, `test_hb8_flow_scale`), katalog 12/12 a `catalog --check`
se `stale: []`. Audit D3 se přesně shoduje s archivovaným JSON. Souběžné
registrace a vygenerované katalogové pohledy zůstávají zachované.
