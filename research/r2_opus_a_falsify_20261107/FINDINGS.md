# Opus verifier A — pokus vyvrátit ekonomickou interpretaci TSL0+VOL21 (R2 train, 2026-11-07)

Kdo: Dominik Huml / claude-opus-5-5 / reasoning high. Lead checkout L@e10c493 jen čten.
Předregistrace: PREREG.md (sepsáno před výpočty). Data SHA 88ff641e…, nic ≥ 3600000000 µs.

## Dvě oddělené vrstvy důkazů
* **Benchmark-relevantní (refit hb25-ols-v1):** okenní replaye F1–F5 s koeficienty z fit.json TSL0 refit runu
  20261107T200419379116Z-856547763c07 (stejný fit pro všechny politiky ve foldu). Parita: VOL replay = WF refit
  20261107T200914766696Z-cacbe697918a ve všech 5 foldech přesně (21907.16, 11496, 13922, 9823, 18123).
  Jsou to diagnostické replaye, ne registrované WF běhy. → `replays/`, `replay_summary_refit.json`, `controls_refit.json`.
* **Historická diagnostika (fixed R1 váhy):** markouty z L/logs/r2if (hb5-f1, tsl0-f2/f3, vol21-f2/f3) → `analyse.py`.
  Markout ≠ realizovaný PnL; slouží jen k mechanismu.

## Refit: Δ vs TSL0 refit (31497.52 [18230,-16090,547,11446,17365])
| politika (+1 tick obě pasivní edge, když …) | ΣΔ | Δ po foldech F1..F5 | loty |
|---|---|---|---|
| VOL21 (10 s Σ\|Δmid\|>21) | +43774 | +3677 +27586 +13375 −1623 +758 | 446703 |
| RAND20 lead WF (1 s bloky, p=.2) run …201938388318Z | −7000 | +1913 +3194 −2091 −5024 −4992 | 448716 |
| duty-matched náhodné 10 s bloky, 5 seedů (přesná duty foldu) | průměr +8733 (−639…+14775) | průměr −576 +10077 +625 +958 −2350 | 450–461k |
| inverse: nejklidnější stejný podíl času (vsum ≤ q) | −15592 | −774 −5052 −5175 −2961 −1629 | 442540 |
| trend: \|net 10 s Δmid\|>6 (prefix, duty-matched k VOL) | +27131 | +2010 +21144 +9097 −2182 −2939 | 458239 |
| chop: vsum>21 ∧ \|net\|≤6 | +4909 | −200 +2510 +610 −776 +2765 | 505958 |
| VOL21 jen při spread=1 | +3726 | −877 +6620 +762 −1530 −1249 | 495052 |
| VOL21 jen při spread>1 | +27299 | +3157 +16495 +9668 −844 −1178 | 487966 |
| VŽDY při spread>1 (≡ EDGE2 0.5→1.5, bez vol) | +22923 | +1477 +13932 +6988 +2008 −1482 | 430383 |

Duty flagu (čas): F1 .148, F2 .425, F3 .231, F4 .129, F5 .132 (prefix .187, práh = p80 prefixu).

## Verdikty
| hypotéza | důkaz | verdikt | další test |
|---|---|---|---|
| H1 libovolné rozšíření / menší objem | Duty-matched random: průměr 20 % VOL Δ (předreg. ≤25 % → vyvráceno), VOL > každý seed v součtu; RAND20 WF −7.0k při stejných lotech; inverse −15.6k ve 5/5 foldech. ALE ve F2 dává čisté snížení objemu +10.1k (+5.0…+18.2k) z +27.6k → ~37 % F2 zisku je generické (ztrátový fold). | **vyvráceno jako úplné vysvětlení**; exposure složka ve F2 podpořena | — |
| H2 discovery/režim F2/F3 | 92 % ΣΔ z F2+F3; F2 má 2.3× prefixovou duty; F4/F5 Δ (−1623, +758) leží v rozsahu náhodného rozšíření (F4 rand −2858…+5721). Inverse řadí 5/5 foldů správně (VOL−INV všude >0: +4452 +32638 +18550 +1338 +2387) → vol stav třídí kvalitu fillů i ve F4/F5, ale tam jsou high-vol fills ~break-even, ne toxické. Fixed log F1: flag-on pasivní markout +0.31/+0.37/+0.57 (1/5/30 s) – kladný. | **podpořeno** (zisk = režimový, mimo F2/F3 ≈0) | jediný čerstvý test je mimo train (nepovoleno) → nelze rozhodnout uvnitř train |
| H3 proxy za spread>1 / trend / čas | 62 % VOL Δ dává widening jen při spread>1; **52 % dává statické EDGE2 1.5 bez jakéhokoli vol stavu**; trend-only 62 %, chop-only 11 % (≈ random). Vol gating nad statickým EDGE2: VOL − all_s2 = +2200 +13654 +6387 −3631 +2240 (Σ +20.9k, z 90 % F2/F3). Čas (blok) vyloučen randomem. | **částečně podpořeno**: VOL21 ≈ statický EDGE2 problém + detektor směrových skoků; "pure volatilita" (chop) nemá hodnotu | rozhodující refit WF (níže) |
| H4 penalty/inventář, ne výběr fillů | Δpenalty zanedbatelná (fixed F2 +122, F3 −50). \|inv\| ve flag-on u VOL21 VYŠŠÍ (88 vs 80). Celé Δ je inventory MTM ve flag-on (F2 −58.5k→−34.0k, F3 −31.9k→−15.9k; flag-off beze změny). Zbylé flag-on fills mají horší markout/lot (F2 5 s −1.09→−1.90); zisk = méně lotů v toxických epizodách. | penalty/velikost inventáře **vyvráceno**; "výběr per lot" **vyvráceno**; mechanismus = objemová abstinence v toxických epizodách | — |

## Navržený rozhodující refit WF test (lead registruje před během)
2×2 faktoriál na identickém expanding WF refit plánu: A = TSL0+EDGE2=1.5 (statické), B = A + VOL21 gating jen při spread=1,
C = A + VOL21 gating všude (= VOL21 se zvýšeným základem), plus existující VOL21.
Kritérium (předem): VOL gating je samostatný přínos jen pokud VOL21 − A > 0 ve ≥4/5 foldech A ZÁROVEŇ ΣΔ mimo F2+F3 (F1+F4+F5) > 0.
Okenní replay předpovídá A = 54420.87; VOL21 − A = [+2200,+13654,+6387,−3631,+2240] → 4/5 ano, F1+F4+F5 = +809 (≈0) → hraniční.
Pokud selže, preferovat jednodušší statický A (méně stupňů volnosti), a uvést, že i A je post-hoc (~30+ variant na stejných 5 foldech).
