# Inverzní model rozdělení cen objednávek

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
| ID / round | r2-20261107-225200z-niche-latent-placement / 2 |
| Team member / model / reasoning effort | Dominik Huml / gpt-6-astra / high |
| Parent coordinator | Dominik Huml / gpt-6.1-sol / xhigh |
| Registrace | 2026-11-07, před novým měřením této vlny |
| Baseline | research/ifj_niche_wave_20261107/baseline_181377.py SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e |
| Branch | aktuálně `t3/latent-placement-value`; při startu `t3/1740d14e`, HEAD při startu `c9e03b8c834c69179d5002e200b9ee8f3311f8e8` |

## 1. Hypotéza

Cenzorovaný tvar a multimodalita placement cen mohou nést informaci latentní hodnoty, kterou průměr s clippingem ztrácí.

R2 hash88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Výzkum pouze train. Levná diagnostika nejprve prefix do1350s; všechny labely končí před cutoff. Ekonomické běhy pouze autorizovaným vzdáleným runnerem, standard5expanding folds/init0.375, stejné account reset/latency/risk settings. Žádný full API vývoj, nový holdout nebo competition submission.

Nejdřív jeden konkrétní veřejně kauzální mechanismus a negativní kontrola; pracovník před prvním měřením doplní konkrétní feature, label a stop rule. Nejvýše2enabled varianty a1fresh baseline, žádný grid. Pokud fresh kontrola nereprodukuje181377, nejdřív vyřešit rozdíl identity. Úspěch30k pouze při skutečné delta>=30000 proti identické baseline; menší přínos zůstává dílčí. Orientační contribution gate:>=2%,>=4/5pairedwins, penalty<=baseline+250, max sampledDD<=1.10baseline. Slabý nebo nekauzální první test znamená stop.

## 2. Mechanismus a ověření

Navržený, neověřený. První praktický důkaz má přednost před širokým čtením. Pracovník zachová model/source/data identity, přesné atributy gpt-6-astra/high, všechny neúspěchy, source snapshots a skutečné výsledky. No-action recorder musí vypnout všechny akční větve včetně IMPJ a odmítat send/cancel/modify. Změna execution vyžaduje ověření pending/latency/FIFO, nikoli pouze lepší proxy label.

## 3. Výsledky

**Rozhodnutí: archive, předregistrovaný screening neprošel.** Žádná enabled ekonomická varianta ani fresh baseline nebyly spuštěny. WF foldy1–5 i aggregate: **not run**. Full: **unavailable**, remote API souvislý full replay nepodporuje a zadání nový full replay zakazuje. Historických181377 nebylo tímto pokusem reprodukováno; žádný candidate gain/PnL netvrdíme.

Veřejný stav → krátká empirická distribuce clipped placementů po stranách → medián minus průměr → reziduální500ms predictor. Pět cílených testů prošlo, včetně native20tick hranice: při best bid100 je81 viditelné,80 už cenzorované; změna neviditelné ceny79→50 nezměnila veřejný trace ani tvarovou feature. Translation/reflection/permutation vztahy ověřeny na81 syntetických čtveřicích. Stejný mean/count a odlišný median jsou explicitní rozlišující příklad. Expiry přesně100/500ms a oddělení stran ověřeno.

No-action native prefix: **25 459 řádků, 7.66 s**, poslední zaznamenaná změna midu1349.807420s; send/cancel/modify vyhazují chybu, QUOTE/TAKE/SNIPE/IMPJ vypnuté, fills/volume/PnL nulové. Labely přes cutoff vyřazeny. Zdroj parentu má přesný požadovaný SHA e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e.

| Forward blok | MSE původní fixed parent | MSE kontrola15+intenzita/confidence | MSE kontrola+tvar | Zlepšení nad kontrolu |
| --- | ---: | ---: | ---: | ---: |
| 900–1050s | 0.515808 | 0.529833 | 0.532546 | −0.5121% |
| 1050–1200s | 0.847868 | 0.892085 | 0.891299 | +0.0881% |
| 1200–1350s | 1.193646 | 1.234137 | 1.231496 | +0.2141% |

Pooled SSE zlepšení **+0.02658%**, méně než předregistrovaných0.2%;2/3 a poslední blok sice vyhovují, celkový gate **fail**. Kontrola je skutečně forward fitnutý lineární residual původních15features plus čtyři log1p počty a count confidence, aby tvar nemohl těžit jen z jiného přepočtu intenzity. Tvar je na fit části od těchto kontrol odregresovaný (max absolutní součet součinů<=4.02e−11). Tato kontrola zde sama zaostává za historicky fitnutým fixed parentem; neinterpretujeme její skóre jako ekonomické zlepšení. Původní parent váhy znají celý1350s prefix, takže jde výhradně o levnou diagnostiku, nikoli nezávislý benchmark.

Výsledek omezuje tuto konkrétní robustní L1 statistiku a lineární reziduální korekci. Nevyvrací obecně směsi sticky centerů ani celý latentní inference směr. Model negeneruje odhady neviditelných objednávek a neidentifikuje organizátorův generátor. Při hypotetickém zapnutí do strategie by bylo nutné znovu ověřit runtime a endogenní změny booku/trades vlastní exekucí; no-action prefix toto neověřuje.

Reusable lever: [diagnose.py](diagnose.py) a [test_diagnostic.py](test_diagnostic.py). Přesná evidence: [diagnostic.json](evidence/diagnostic.json), [commands.json](evidence/commands.json), [tests.txt](evidence/tests.txt), [sourcehashes.json](evidence/sourcehashes.json), [frozen parent](evidence/source/baseline_181377.py). Žádný token ani runner URL nebyl uložen. Žádné vzdálené responses nevznikly. API neexportuje kompletní backend/evaluator identity; zde nebylo ani voláno.

Atribuce všech nových měření: **Dominik Huml / gpt-6-astra / high**, větev při předání `t3/latent-placement-value` (při startu `t3/1740d14e`, název se během práce změnil mimo tento skript). Integraci no-ff a refresh společného katalogu provede parent; tento pracovník nemění sdílené indexy, neposílá submission, nepushuje ani nemerguje.

## Předregistrace konkrétního testu (před novými mírami)

Jediný mechanismus: robustní L1 střed proti clipped mean. Z čerstvých veřejně přijatých placementů v posledních100/500ms počítat na každé straně `median(clipped(price-prev_mid))-mean(clipped(price-prev_mid))`, čtyři souřadnice. Medián je minimizátor absolutní odchylky; změna asymetrie/tailu při stejném průměru dovoluje odlišit dominantní střed. Nejde o tvrzení o generátoru ani o latentní skutečné hodnotě. Veřejná20tick cenzura a parent watermark zůstávají přesně stejné; žádné neviditelné ceny ani CSV pole nevstupují do features. Estimujeme pouze střed pozorovaného cenzorovaného rozdělení.

Label `mid(t+500ms)-mid(t)`. Vlastní korekce ridge0.001 po rezidualizaci vůči15 původním features, konstantě, čtyřem log1p počtům bid/ask100/500ms a původní count confidence. Fit do900/1050/1200s, forward150s, label purge500ms. Stop pokud nejsou alespoň2/3 zlepšení včetně posledního bloku a souhrnná SSE redukce alespoň0.2%. Screening není nezávislý benchmark baseline: původní váhy znají celý1350s prefix. Pokud projde, jediná enabled ekonomická varianta s korekcí fitnutou jen do1350s; exekuce zachována. Žádná druhá varianta ani grid.

Ověření L0: syntetické stejné počty/průměry ale různé mediány; oddělení stran/oken; no-action recorder odmítá send/cancel/modify a vypíná QUOTE/TAKE/SNIPE/IMPJ. Native prefix pouze do1350s. Negativní kontrola přidá jen intenzitu/confidence, robustní korekce musí být ortogonální těmto kontrolám na fit části. Přínos je proti15features+intenzita, nikoli pouze proti nedostatečnému benchmarku.

Novelty: coverage235reportů a přímo insert-information report zkontrolovány; lifecycle/origin/linear anchor ani dva memoryless R1 kernely neopakujeme. Robustní order statistic závisí na celém krátkém empirickém rozdělení, nikoli dalším průměrném anchoru.

Předání: výzkumný commit `0996a328254322ee6a6dca28b8a92e7c3025eef6`. Závěrečný workspace preflight potvrdil stejný přidělený Git root, čistý stav a větev `t3/latent-placement-value`; žádný další checkout nevznikl.
