# Oprava doporučeného R3 kandidáta: C003

2026-11-08, Dominik Huml / gpt-6.1-sol / reasoning low.

Doporučený submit kandidát je **C003**, `strategies/hybrid_mm_r3_regime_fv.py`
(`r3-regime-fv`). C006 (`r3-regime-fv-dmr`) zůstává zachovaný nepromovaný pokus.
Submise a finální výběr jsou výhradně rozhodnutí Dominika Humla. Při této opravě
neproběhlo volání Arena API, submit, práce s tokeny ani změna Arena final.

## Proč

C006 proti C003 má WF 221 018 vs 217 012 (+1,85 %, 3/5 foldů), pod sprintovým
prahem 2 %. Párový train rozdíl +11,2k má SE 5,9k a 90% CI po rozšíření ×1,14
+0,2k až +22,1k; při zhruba 80 variantách je to hraniční výsledek.
Historická validation +2,0k je nepárová, SE každé strategie přibližně 16k.
C003 proti r2-regime má +14,0k train, +10,7k WF (4/5) a +13,7k validation;
je to jediná promoce potvrzená i mimo train v této analýze.

Zdroj: [lokální analýza nejistoty](/home/dev/projects/personal/qminers-metric-uncertainty/research/metric_uncertainty_20261108/README.cs.md),
větev `research/metric-uncertainty`, uživatelem uvedený commit `4671d54b`.
Dokument byl přečten přímo z disku, nezměněn a celý se sem nekopíruje.
Jeho statistická analýza nebyla znovu spuštěna; uvedený commit zdroje nebyl
nezávisle kontrolován. Historické výsledky validation se pouze citují,
validation a test nebyly při této práci znovu otevřeny pro replay ani analýzu.

## Jediný ověřovací replay

C003 SHA-256: `2fe9d821f94c0dbb29c629e8aeb227641a8e3e56a0d647f1578e5b4dbbdfc9ec`.
Soubor je bajtově shodný s `strategy_C003.py` experimentu i
`sprint/lane2/both-w0.5-f1.py`; historický `sprint/val2/C003.json` uvádí přímo
aktuální strategii. Samotný historický validation JSON neobsahuje hash;
identita v okamžiku tehdejší validation proto není kryptograficky doložena.

Registrace datasetu `1021586b92a3d9dfdb70096e6b0af34d460813b139f1f51f56b73871cb5a2d15`
byla obnovena přes `experiment.py cache` ze zdejšího `data/round3.csv.gz`;
cache ověřila celý hash bez ekonomické analýzy. Replay dostal pouze train
řádky s Time < 3600 (1 439 836 eventů). Nativní engine byl před spuštěním
sestaven a ověřen asercí `simulator._engine_native`.

**PnL 330 084,76 — přesná shoda ANO.** Pokuta 889,24, 4 794 fills,
589 494 lots, konečná inventory +100. Jde o historickou souvislou reprodukci,
ne nový WF benchmark; žádný fit, hledání parametrů ani další replay.
Latence 5 ms, limity 100/1000, pokuta 10 000/s, standardní CLI hloubka 20.

[Původní result, metadata, příkaz a provenance](../experiments/r3-20261108-005800z-r2regime-transfer/verification/c003-correction/).
Použita manuální reprodukční cesta workflow: frozen config C003 má čtyři
mezitím změněné runner soubory, takže nebyl přepisován ani obcházen jeho hash guard.
`uv` setup nebyl dostupný kvůli cache/oprávněním a offline závislostem;
použito existující lokální prostředí Python 3.13.15. Strategie nebyla změněna.

## Submission omezení

Lokální AST kontrola a loader: jeden `.py`, 45 622 B < 1 MiB, jediná přímá
`BaseStrategy` třída `HybridTakeReplace`, konstruktor bez povinných argumentů,
`super().__init__()`, oba callbacky. Importy pouze `math`, `simulator.models`,
`simulator.strategy`; bez file API či dynamického přístupu k němu.
[Výsledek kontroly](../experiments/r3-20261108-005800z-r2regime-transfer/verification/c003-correction/submission-check.json).

Arena sandbox ani vzdálené limity CPU/RAM/15 minut nebyly ověřeny.
`tests/test_submit_strategy.py` testuje CLI, nikoli sandbox; zde nebyl spuštěn.
Kontrolní skript AST byl jednorázový v `/tmp`, není součást CI.

## Co bylo skutečně odesláno a vybráno podle repa

- R3: [receipt a summary joint6](../experiments/r3-20261108-001100z-top-three/submissions/20261108-joint6/summary.json),
  commit `7c8836cc`, kontrola uložená 2026-11-08 00:36:33 UTC.
  Evaluation `001f2109-ca8f-43f1-9699-8e9cc1be5bbd`, round
  `458cc469-053e-44de-92cc-a78d15c5f6cb`, COMPLETED, public score **862 805,55**,
  `is_final: true`, zdroj `1d9c33c2a5b30aadfb3c16cf7286706fa8ad68f1566db360999a097df3dbb780`.
- Commit `480937f1` „record 480k insert-fair arena submission…“ je **R2**:
  [záznam](../experiments/r2-20261107-205200z-insert-fair-jump-mm/README.md),
  evaluation `e073c29c-c2e1-42b1-a7ab-9befb587ae9e`, score 1 152 577,58,
  tehdy final. Není to R3 C003 ani C006.

**Otevřená věc pro Dominika Humla:** poslední nalezený R3 final v repu je joint6,
nikoli C003. Aktuální živý stav Areny nebyl ověřen; bez API nelze vyloučit
pozdější změny mimo repo. Doporučení C003 samo nic neodesílá ani nepřepíná.

## Rozsah opravy a kontroly

`git grep` prošel C006 / `hybrid_mm_r3_regime_fv_dmr` / `r3-regime-fv-dmr`.
Aktuální doporučení opraveno v `strategies/active.json`; katalog v
`experiments/README.md` generován přes `experiment.py catalog --write`.
Briefing, sprint, lessons, R4 bootstrap a report experimentu odkazují na opravu.
Historické tvrzení o promoci v 02:05, configy, zdroje a výsledky zůstávají zachovány;
R4 používá C006 pouze jako výzkumný comparator. Kampaně ani jejich runtime stav
nevyžadovaly změnu (tento experiment není řízen kampaní).
Interpretace přidány přes `experiment.py note` k C003 a C006.

Ověření: L0, shoda konkrétních zdrojů + jediný skutečný train replay + lokální
submission kontrola + `experiment.py catalog --check`. Výsledky katalogu i
`git diff --check`: úspěch. `python -m unittest tests.test_experiment_catalog`: 12 testů OK. Bez push, merge nebo změny strategie.

## Synchronizace s main po ověření

Při začlenění čerstvého `origin/main` (`fa166347`) zachována novější strategie
s volitelným `CLOSE_ONLY_IMPROVE=False`. Aktuální SHA-256 je
`f8857abc3ec6c251e5265c7e742e66bcc6aa2555fc770550c526f5ff9f0f1b8d`.
Výše uvedený jediný replay a statická evidence patří původnímu hashi `2fe9d821…`;
novější soubor není bajtově shodný. Diff přidává volitelnou, standardně vypnutou
alternativu; její existující disabled-control WF evidence je v
[reducing-improvement](../experiments/r3-20261108-014000z-reducing-improvement/).
Nový train replay nebyl spuštěn. Aktuální soubor znovu prošel lokální AST a loader
kontrolou; výsledek `submission-check-current-main.json` ve verification adresáři.
