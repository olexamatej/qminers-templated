# Absorpce, vyčerpání a doplnění cenové hladiny

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. PnL celkem je součet foldů, nikoli jejich průměr. PnL/min je popisná normalizace, nikoli extrapolace na celou pásku. Stejný plán sám nestačí: srovnatelnost zdrojů, prostředí a nastavení ověřuje `experiment.py compare`. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Pole | Hodnota |
| --- | --- |
| ID / round | r2-20261107-225200z-niche-reload-hysteresis / 2 |
| Team member / model / reasoning effort | Dominik Huml / gpt-6-astra / high |
| Parent coordinator | Dominik Huml / gpt-6.1-sol / xhigh |
| Registrace | 2026-11-07, před novým měřením této vlny |
| Baseline | research/ifj_niche_wave_20261107/baseline_181377.py SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e |
| Branch | Tool-managed experiment worktree; actual branch recorded by worker |

## 1. Hypotéza

Historie spotřebování a reloadu stejné ceny může rozlišit pokračování a návrat při stejném okamžitém book state.

R2 hash88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Výzkum pouze train. Levná diagnostika nejprve prefix do1350s; všechny labely končí před cutoff. Ekonomické běhy pouze autorizovaným vzdáleným runnerem, standard5expanding folds/init0.375, stejné account reset/latency/risk settings. Žádný full API vývoj, nový holdout nebo competition submission.

Nejdřív jeden konkrétní veřejně kauzální mechanismus a negativní kontrola; pracovník před prvním měřením doplní konkrétní feature, label a stop rule. Nejvýše2enabled varianty a1fresh baseline, žádný grid. Pokud fresh kontrola nereprodukuje181377, nejdřív vyřešit rozdíl identity. Úspěch30k pouze při skutečné delta>=30000 proti identické baseline; menší přínos zůstává dílčí. Orientační contribution gate:>=2%,>=4/5pairedwins, penalty<=baseline+250, max sampledDD<=1.10baseline. Slabý nebo nekauzální první test znamená stop.

## 2. Mechanismus a ověření

Navržený, neověřený. První praktický důkaz má přednost před širokým čtením. Pracovník zachová model/source/data identity, přesné atributy gpt-6-astra/high, všechny neúspěchy, source snapshots a skutečné výsledky. No-action recorder musí vypnout všechny akční větve včetně IMPJ a odmítat send/cancel/modify. Změna execution vyžaduje ověření pending/latency/FIFO, nikoli pouze lepší proxy label.

## 3. Výsledky

Dokončeno: prefixový screen nesplnil předregistrovaný gate; STOP / archive. Ekonomické WF běhy nebyly spuštěny. Podrobnosti a limity níže.

### Předregistrace konkrétního testu — zapsáno před prvním spuštěním

Skutečná větev `t3/reload-hysteresis`, HEAD `c9e03b8c834c69179d5002e200b9ee8f3311f8e8`; obě Git identity Dominik Huml <ramsayofbolton@gmail.com>. Registrace na main již existuje. Pracovník Dominik Huml / gpt-6-astra / high.

Veřejný kauzální stav: každá strana drží při nezměněném touch kumulovanou potvrzenou zobchodovanou quantity D, doplnění R a nevykompenzované vyjedení U. Vše exponenciálně zapomíná s časovou konstantou 500 ms; změna ceny stav resetuje. Refill je kladný rozdíl `q_now-q_previous+confirmed_trade_at_touch`, započtený nejvýše do U z předchozích událostí. Nové obchody se přičítají až po párování refill, takže samotné vyjedení není refill. H = log1p(R/(q+1)); feature = H_bid-H_ask. Vyšší bid absorption předpovídá vyšší budoucí mid, ask absorption nižší. Neodvozujeme participant identity ani skrytý generátor.

Label mid(t+500ms)-mid(t), všechny endpointy <1350s. První část 0–675s určuje jediný koeficient residual-correction proti fixní IFJ predikci a buňky QI (šířka0.2), spread a pred (šířka0.5 tick); druhá část 675–1349.5s měří přírůstek. Uvnitř buněk odečteme train průměry feature i residualu, čímž kontrolujeme okamžitý QI/spread/pred. Gate: >=500 eval observations v obsazených train buňkách, kladný koeficient a >=0.5% residual SSE zlepšení a zlepšení alespoň3/4 časových eval bloků. Nenulový feature musí pokrýt >=1% dat. Jinak stop bez enabled ekonomiky. Fixní IFJ weights znají celý prefix1350s: jde o levnou diagnostiku, nikoli nezávislou validaci.

Při průchodu jediná intervence: zvýšit take threshold proti straně s vysokou absorpcí; druhá enabled varianta je activity-matched časově deterministická placebo kontrola. Přesný práh by se zmrazil pouze na první části. Bez průchodu se policy nekóduje. Žádný grid.

Ověření L0: synteticky odlišit stejnou konečnou frontu s/bez trade/refill, zabránit refill ze samotného trade, resetovat při změně ceny. Cache market-only vylučuje naši okamžitou i historickou fill zpětnou vazbu v discovery; nevydáváme filtr user trades za kontrafaktuální ekonomiku. Ekonomický gate vyžaduje fresh baseline181377 a stejné remote WF. Full unavailable: remote API jej nepodporuje a zadání zakazuje nový full replay.

Novelty: coverage nalezla shock-recovery hysteresis, tj. režim po cenovém šoku; zde jde o trade-confirmed replenishment na stejné ceně při kontrolovaném okamžitém stavu. Žádné nové závěry o dřívějších neúspěších.

### Skutečný výsledek — STOP / archive

Public causal state → potvrzené vyjedení stejné ceny, následné doplnění proti dosud nenahrazené quantity → historie absorpce H_bid−H_ask → prefix-only matched-state residual test. [Reprodukovatelný skript](screen.py), [výstup](evidence/screen.json), [přesná baseline](source/baseline.py).

| Míra | Skutečný výsledek |
| --- | ---: |
| Cache rows před1350s | 491959 |
| Shodné timestamp/mid/bidq/askq vzorky | 25450 / 25450 |
| Nenulové feature | 78.9784 % |
| Fit / eval vzorky v buňkách s >=20 fit vzorky | 11782 / 12381 |
| Fit koeficient | **−0.04259187**, opačný vůči hypotéze |
| Fit SSE improvement | 0.01394 % |
| Eval SSE před / po | 5784.51133 / 5777.49158 |
| Eval SSE improvement | **0.12135 %**, gate >=0.5 % nesplněn |
| Čtvrtiny eval improvement | 0.00069 %, 0.17673 %, 0.10623 %, 0.17066 % |
| Technické syntetické kontroly | 5 skupin prošlo |
| Gate | **FAIL**: znaménko i velikost |

První spuštění dokončilo výpočet, ale selhalo při JSON zápisu numpy.int64; oprava pouze převedla počet řádků na Python int. Druhé spuštění úspěšné. Nebyl proveden nový fit, volba prahu ani změna mechanismu podle výsledku. Skript nečte cenové/objemové hodnoty po1350s; mmap timestamp vyhledá hranici a zpracovává pouze prefix. Původní cache obsahuje celý train, žádný nový replay nevznikl.

Pozorované opačné znaménko je slabá diagnostická stopa kompatibilní také s pokračujícím tlakem proti doplňované straně. **Není důkazem výnosné exhaustion strategie** a nebylo použito k obrácení strategie po výsledku. Čtyři kladné eval bloky nestačí překonat předregistrované znaménko a velikost. Fixed IFJ weights jsou fitted na celém1350s prefixu: tento split není nezávislý benchmark.

Vlastní fill feedback: zdroj cache `proxy_market.py` je BaseStrategy observer bez obchodních akcí; rec prefix uvádí `no_action_trace=true` a všechny použité book states přesně souhlasí. Tím je discovery bez vlastních fillů. To neprokazuje stabilitu feature při obchodování: own IOC mění budoucí book i market trades a owner filtr to neopraví. Ověření této intervence ani pending/FIFO latence nebylo potřeba, protože gate zastavil tvorbu policy.

WF foldy / aggregate: **not run** pro candidate i fresh baseline. Žádný candidate PnL gain netvrdíme; historických181377 není nově reprodukováno v tomto experimentu. Activity-matched ekonomická kontrola nebyla spuštěna, protože původní mechanismus neprošel. Full: **unavailable**, remote API full replay nepodporuje a zadání jej zakazuje; nelze extrapolovat prefix SSE ani součet5 resetovaných účtů. Backend/evaluator hash remote API kompletně neexportuje; remote nebyl v této zastavené větvi vůbec použit. Žádná competition submission.

Reusable lever: `Reload.update` a `screen.py` poskytují bounded causal trade→refill state, price-reset kontrolu a přesné spojení cache/IFJ recorderu. Metrika používá pouze single-price trades na přeživším touch; sweepy a změny touch záměrně resetuje/vynechává. Cache vynechává empty/crossed callbacks, proto neprokazuje přesnou historii přes takové mezery. QI a pred jsou kontrolovány binováním, nikoli přesnou rovností všech book state proměnných; absolutní queue sizes nejsou samostatně matched. Závěr odmítá tento konkrétní screen, nikoli všechny možné reload mechanismy.

Related report přečten přes `git show d50735606bfafaca11ec7d223a358909db067e67:experiments/r2-20261107-210000z-shock-recovery/README.md`: volatility dwell/hysteresis, jiné state a jiný parent HB5. Coverage neprokázala předchozí test trade-confirmed replenishment; absence názvu sama o sobě není důkaz úplné originality.

Integrace: bez push/merge, pouze vlastní experiment path. Parent má zachovat historii no-ff a obnovit katalog při integraci. Bez promotované strategie.

Kontrola `experiment.py catalog --check` skončila exit1: stale `experiments/README.md`. Generovaný sdílený index nebyl upraven kvůli výslovnému omezení zápisů na vlastní experiment path; parent spustí `catalog --write` při integraci.

Runtime readiness: shared Python3.13 + explicit PYTHONPATH + `-P` ověřily `simulator._engine_native`. První kontrola bez `-P` vzala nebuildnutý simulator z aktuálního worktree a selhala; nic se nebuildovalo. Prefix screen simulator nepoužívá. `git diff --check` prošel. Přesné příkazy a oba technické neúspěchy jsou v [commands.txt](evidence/commands.txt); [provenance](evidence/provenance.json) obsahuje source hashes a atribuci.
