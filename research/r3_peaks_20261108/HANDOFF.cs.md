# Handoff: skrytý insert před skokem (R3)

Pro dalšího agenta. Stav k 8. 11. 2026 ~02:10 UTC, commit `f732f826` na `main`.
Předchozí práce: Matyas (Padias) / `claude-opus-5-5`. Své běhy zapiš pod vlastní model a effort; effort neodhaduj, zeptej se.

## Kontext za 1 minutu

- Incumbent je **C003** (`sprint/lane2/both-w0.5-f1.py`, WF 217 012). **C006** (Bet A DMR-w0.5) je o ~2 % lepší ve všech kontrolách, ale screen těsně nesplnil; viz konec `sprint/README.md`.
- Sprint je v lokálním optimu: ladění nic nedává, posouvá jen nová informace (`sprint/R3_LESSONS.md`). Na `main` je už příprava na R4 (`sprint/r4/bootstrap.sh`).
- **Validation R3 už byla použita** (sprint post-validation checks, dřív full-tape replaye). Pro novou práci ale dál platí jen train `[0, 3600)` s a expanding WF. Test neotvírat a nic neodesílat bez souhlasu Matyase.

## Co jsem zjistil ([README.cs.md](README.cs.md))

- 68 % PnL C003 a 84 % mezery k oracle 1 s (150k ze 178k) vzniká v oknech skoků ≥10 ticků za ≤2 s, které zabírají 27 % času.
- **Čtyři nejhorší skoky C003 (2617, 959, 474 a 3407 s; −22k, oracle +22k) mají jednu příčinu: skrytý G insert 33–90 ticků za vlastní nejlepší cenou.** Je mimo veřejnou hloubku 20 ticků, takže ho strategie přímo nevidí.
- Po takovém insertu (≥20 ticků za nejlepší cenou, spread ≤2) je touch protistrany 5 ms poté stále stale v 6/7 případů. IOC dává +46 ticků/lot za 1 s, H1 +44, H2 +50, 7 clusterů/h, na touch 8–214 lotů. Strop jen z touch ≈ 20k/h na train; náhodné časy −1.2.
- Slepé cesty: reakce až po `t0` (+1.3 ticku/lot, u velkých skoků záporné), viditelné hluboké inserty 8–19 ticků (~+4/lot, lane 4 neprošla WF), oversize na skoky.

## Úkol

**Najít viditelnou signaturu skrytého insertu, která dá přesnost a směr.** Blokátor z [id-gap experimentu](../../experiments/r3-20261108-001500z-id-gap-jump/README.md): nevysvětlená mezera v ID má ~1.5 % přesnost (32 nematchnutých IOC/min vs. 0.5 skrytých insertů/min) a žádný směr. Nejlepší dosavadní: ≥3 mezery za 30 ms → 23 % přesnost, pokrytí 10/29.

### Postup

1. **Popis (bez obchodování).** Pro ~29 skrytých insertů na train vypsat, co je *viditelné* v okně −50 ms … +50 ms kolem nich, a srovnat se stejným oknem u nematchnutých IOC mezer. Kandidáti:
   - cancely na straně, kterou má skok přecenit (stale strana), jejich počet a objem;
   - další inserty v řetězci (consecutive ID, krok cen), nové ordery uvnitř spreadu;
   - směr a velikost posledních IOC tradů, změna nejlepší ceny nebo množství na touch;
   - poloha mezery v ID vůči viditelným ID (pořadí v dávce se stejným timestampem).
   Pozor na kauzalitu: použij jen to, co strategie zná v callbacku daného řádku (snapshot ≤20 ticků, `trades`, vlastní ID logika). Žádná data z CSV, která v snapshotu nejsou.
2. **Kill rule předem:** pokud žádná kombinace nedá ≥30 % přesnost a správný směr ve ≥80 % při pokrytí ≥10/29 v obou polovinách train, lane zavřít a zapsat.
3. **Když projde:** do C003 (nebo C006) přidat za flagem (a) okamžité stažení kotace na ohrožené straně a (b) IOC na stale touch v predikovaném směru, max do pásma ±100. Vypnutý flag musí reprodukovat 330 084.76 přesně. Screening jedním souvislým native replayem, pak WF podle `sprint/wf.sh`. Pravidlo přijetí jako ve sprintu: obě poloviny train lepší, penalizace neroste, ≥2 % WF a ≥3/5 foldů.
4. Výsledek zapsat do `sprint/README.md` (lane) i sem a navázat přes scorecard: změna se má projevit v oknech skoků (`scripts/scorecard.py`, přidej run do `MODELS`).

## Kde co je

| Co | Kde |
| --- | --- |
| BBO po každém callbacku (row i = callback i, stav před řádkem = callback i−1) | `scripts/bbo.py` → `bbo.npz` (scratch, regenerace 10 s) |
| Katalog skoků, scorecard, anatomie | `scripts/detect.py`, `scorecard.py`, `anatomy.py`; výstupy `catalog/` |
| Seznam hlubokých insert clusterů s časy a edge | `scripts/deep_detail.py`, `catalog/deep12_clusters.txt` |
| Klasifikace nevysvětlených ID na train | `research/jump_tell_20261108/scripts/r3gap.py`, `results/r3_train_gap_classes.txt` |
| Hotová online detekce mezer v ID (`_gaps`, `_gap_count`, `GAP_ON`) | `experiments/r3-20261108-001500z-id-gap-jump/strategy.py` (kwargs konstruktor je jen pro výzkum) |
| PnL křivky baseline (1 s) | `sprint/runs/<run>/pnl.csv`; C003 = `betC-baseline`, oracle = `betC-oracle1s` |

## Pasti

- Native engine ověř před během: `uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"`. `sim.run()` chce `Path`, ne `str`.
- Inserty ≥20 ticků za nejlepší cenou nejsou v snapshotu. Edge spočítaný z CSV je strop, ne to, co strategie může mít.
- Vzorky jsou malé (7 clusterů, 4 skoky za hodinu). Hledej obecnou signaturu, neladit prahy na konkrétní časy (2617 s sám nese 19k mezery).
- Pracuj v `research/r3_peaks_20261108` nebo vlastním worktree; cizí `experiments/r2-20261107-230000z-qwen-sweep/` necommituj. Commit nejméně každých 30 min, Conventional Commits, push na `origin/main`, merge, nikdy rebase.
