# R3 peaky: katalog skoků a scorecard modelů

Autor: Matyas (Padias) / `claude-opus-5-5` / effort neuvedeno, 8. 11. 2026.
Data: R3 `1021586b…`, **jen train `[0, 3600)` s** (reader končí na hranici, validation/test nečteny).
Navazuje na [plán event scorecard](../event_scorecard_20261108/PLAN.cs.md) jako jeho minimální verze bez nové infrastruktury.

Všechno je diagnostika. PnL křivky jsou souvislé native replaye celého train ze `sprint/runs/`
(C003 má FV fit na `[0,1350)` s uvnitř okna), nejde o walk-forward ani odhad private skóre.

## Postup

| Krok | Skript | Výstup |
| --- | --- | --- |
| Market-only native replay → BBO po každém callbacku | `scripts/bbo.py` | scratch `bbo.npz` (1 439 836 callbacků, 10 s) |
| Kauzální katalog: pohyb ≥ K ticků za ≤ 2 s, cooldown 5 s, vakuum se neztrácí (jen příznak) | `scripts/detect.py` | `catalog/events_K{10,15,30,50}.json`, `catalog/summary.json` |
| Výhradní atribuce 1s PnL do oken skoků (nejbližší `t0`), invariant uvnitř + mimo = celkem | `scripts/scorecard.py` | `catalog/scorecard.json` |
| Pre/post rozpad, takeable pokračování, prekurzory | `scripts/anatomy.py`, `scripts/deep_take.py`, `scripts/deep_detail.py` | `catalog/anatomy.json`, `catalog/deep_take.json`, `catalog/deep12_clusters.txt` |

Reprodukce: `uv run python research/r3_peaks_20261108/scripts/bbo.py <scratch>/bbo.npz`, pak ostatní skripty s `<scratch>/bbo.npz research/r3_peaks_20261108/catalog`.

## Katalog

| K (ticků za ≤2 s) | skoků/h | H1 | vakuum (spread ≥5 nebo prázdná strana) | pokračování za 1 s / 5 s / 30 s |
| ---: | ---: | ---: | ---: | --- |
| 10 | 150 | 58 | 67 | +4.5 / +3.5 / −0.3 |
| 15 | 89 | 35 | 67 | +4.8 / +4.3 / −0.2 |
| 30 | 10 | 5 | 10 | +11.7 / +8.0 / +12.3 |
| 50 | 5 | 3 | 5 | +0.3 / +1.6 / +1.9 |

Hlavní práh plánu (30 ticků) dává jen 10 událostí za hodinu, tedy pár na WF fold. Pro scorecard je použitelný K = 10.

## Scorecard (K = 10, okno `[t0−2 s, t0+5 s]`, 965 s = 27 % času)

| model | celkem | v oknech skoků | mimo | H1 v oknech | H2 v oknech | ztrátových skoků | nejhorší |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C003 (`betC-baseline`) | 330 085 | **226 096** | 103 989 | 84 263 | 141 833 | 10 | −8 944 |
| r2-regime | 316 057 | 213 216 | 102 841 | 81 901 | 131 315 | 12 | −9 220 |
| bo0036 | 250 665 | 199 278 | 51 387 | 64 001 | 135 277 | 16 | −6 632 |
| joint6 | 244 986 | 199 652 | 45 334 | 64 389 | 135 263 | 15 | −7 044 |
| ifj | 216 231 | 179 457 | 36 774 | 53 374 | 126 083 | 17 | −9 577 |
| oracle 1 s (strop, ne kandidát) | 508 505 | **376 473** | 132 032 | 147 566 | 228 907 | 0 | +154 |

Okno `[−5, +30]` a K = 15/30 jsou ve `scorecard.json`.

## Nálezy

1. **68 % PnL C003 vzniká v 27 % času kolem skoků.** Mezi modely se liší hlavně "mimo": C003/r2-regime ~103k vs. ifj 37k.
2. **84 % mezery k oracle je uvnitř skoků** (150k ze 178k). Mezera je půl na půl před `t0` (C003 119k vs. oracle 199k) a po něm (163k vs. 246k); okna se mohou překrývat, čísla jsou orientační.
3. **Reagovat až na skok nestačí.** IOC na touch 5 ms po `t0`, výstup na protistraně: +1.3 ticku/lot za 1–3 s (K10, 82/150 kladných), u K30 záporné (vakuum). Konzistentní se zavřeným lane 1.
4. **Čtyři nejhorší skoky C003 jsou skryté hluboké inserty.** 2617, 959, 474 a 3407 s: C003 −22.1k, oracle +22.1k, tj. 44k mezery (30 % mezery uvnitř skoků) ze 4 událostí. Všem předchází G insert 33–90 ticků za vlastní best, mimo veřejnou hloubku 20 ticků.
5. **Na R3 je touch po skrytém insertu stále k sebrání.** Inserty ≥20 za best (spread ≤2): 7 clusterů/h, IOC na touch +5 ms → +46 ticků/lot za 1 s (H1 +44, H2 +50), touch se do 5 ms nepohnul v 6/7, množství 8–214 lotů. Strop jen z touch ≈ 20k/h. Náhodné časy −1.2 ticku/lot.
6. **Viditelné hluboké inserty jsou slabé.** 12–19 ticků za best: průměr ~+4 ticky/lot, stejně jako práh ≥8 (+4/+5.5 za 1/3 s, 235 clusterů/h), který neprošel WF v lane 4.

## Co z toho plyne

- Detekce skrytého insertu je nejcennější otevřený problém: obrana i útok na 4 skocích ≈ 44k na train. Blokátor zůstává z [id-gap experimentu](../../experiments/r3-20261108-001500z-id-gap-jump/README.md): ID mezera má ~1.5 % přesnost a žádný směr. Další krok: hledat viditelnou signaturu ve stejných ~10–60 ms (cancel stale strany, druhý insert, směr posledních IOC), která by mezeru zpřesnila a dala směr.
- Zbytek mezery (117k na 141 pomalých skocích ≥500 ms) je kvalita forecastu během pohybu; to už řeší FV z insertů (C003) a Bet A.
- Katalog K = 10 je vhodný jako společný rozpad pro další R3 ablace: místo celkového PnL porovnávat "v oknech skoků / mimo" proti C003.

## Lane H: skrytý insert jako alarm (8. 11. ~03:30 UTC, Padias / `claude-opus-5-5`)

Popis: `scripts/hidden_sig.py` (L3 rekonstrukce, jen viditelné featury u skrytých řádků), runner alarmů `scripts/hi_alarms.py`. Kill rule z handoffu neprošel (přesnost ≥30 % jen v H1). Strategický test na C006 za flagem (`sprint/laneH/`, vypnutý = 341 238.56 přesně): alarm chytí 5/8 clusterů vždy správným směrem a IOC v nich vydělá +10k, ale 6.3% přesnost stojí −32k mimo ně; T −22.2k, P −1.6k, obě poloviny horší. Lane zavřen, detaily v `sprint/README.md` (Lane H). Scorecard má nové řádky C006 / laneH-P / laneH-T.
