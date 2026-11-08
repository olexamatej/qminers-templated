Zx: plán malých iterácií pre Round 2
Tento dokument je vykonateľný plán pre implementujúceho agenta, nie výsledok výskumu. Všetky nižšie uvedené Zx iterácie sú NEPOTVRDENÉ / not run. Vytvorenie plánu nespúšťa merania, nemení aktívne stratégie ani neschvaľuje submission.

Vstup: používateľom dodaný text „Quantitative Strategy Architecture and Iterative Agent Execution Plans…“, časti I–III a nadpis časti IV. Číselné tvrdenia o volatilite, queue value, očakávanom zrýchlení či PnL sú tvrdenia podkladu, kým ich nepotvrdí konkrétny zdroj alebo meranie. Chýbajúci reading list časti IV nedopĺňaj domnienkami. Pôvodný gpt-plan.md zachovaj bez zmien.

1. Povinné pravidlá vykonávania
Najprv čítaj briefing, AGENTS.md, market-experiment, index, key findings, training, walk-forward, workflow a šablónu. CORE_KNOWLEDGE.md otváraj iba v relevantných sekciách.
Pracuj postupne. Jedna iterácia = jedna izolovaná zmena alebo jeden vopred ohraničený sweep tej istej hypotézy. Najprv dôkaz mechanizmu, potom ladenie, potom kompozícia. Žiadne automatické spojenie všetkých piatich „Baseline Patch 0“ zmien.
Používaj existujúci runner a native simulátor. Zachovaj Python parity, replay windows a source-hash invalidation. Po zmene engine/evaluátora znovu over potrebné kontroly a kompatibilitu baseline.
Každú hypotézu registruj na main pred meraním; implementáciu rob na experimentovej vetve/worktree. Zachovaj cudzie rozpracované súbory. Výsledky všetkých pokusov vrátane zlyhaní dostaň na main mergeom --no-ff. Conventional Commits, počas aktívneho výskumu checkpoint najneskôr každých 30 minút; bez squash/rebase/force-push. Nepushuj ani neposielaj submission iba na základe tohto plánu.
Pri existujúcej kampani upravuj jej existujúci runtime.json; nevytváraj druhý register stavu. Výsledky vlastní runner. catalog --write obnovuje generované pohľady; žiadne ručné status tabuľky ani index-row.md. Tento plán je zoznam úloh, nie druhý živý leaderboard.
Každý pokus musí zaznamenať člena tímu, presné model ID a reasoning effort zo skutočnej session. Skontroluj attribution:; hodnoty nehádaj. Zmena vykonávateľa patrí do novej progress-row.
2. Mená a nadviazanie na existujúcu prácu
Používateľské mená sú Zx1, Zx2, …, vždy s aktuálne doloženým rozhodnutím. Pred prvou registráciou prehľadaj reporty, konfigurácie, hypotézy, research a Git vetvy na kolízie. V čase prípravy plánu sa v prehľadaných research/report MD a runtime súboroch nenašlo Zx<číslo>; súbežná práca môže stav zmeniť. Pri kolízii použi najbližšie voľné číslo a zaznamenaj mapovanie úlohy. Čísla nerecykluj ani pri neúspechu.

Runner ID zostáva v repo formáte: r2-<skutočný UTC timestamp>-zxN-<mechanizmus>. V názve reportu aj candidate ID uveď ZxN; názov nesmie naznačovať potvrdenie pred výsledkami. Parametre jednej hypotézy môžu zdieľať report, ale každá konfigurácia má vlastný immutable candidate a každý pokus nové run ID. Nový mechanizmus má novú hypotézu/report a parent link.

Východiská:

active.json: HB5 je baseline, HB8 kandidát; historický HB8 headline nie je Round 2 benchmark.
HB8 import/provenance.
HB8 execution / ZB8x, queue, wide, inventory.
historická execution evidencia a queue cancel.
Pri začatí prečítaj aj novšie výsledky týchto pokusov. Nezopakuj ich iba kvôli novému menu. Existujúce meranie prevezmi iba pri preukázateľnej zhode zdrojov, prostredia, nastavení a plánu; inak explicitne vysvetli potrebu nového merania. Rozpracované ZB8x súbory neprepisuj. HB8 originál ponechaj ako zmrazenú kontrolu.

3. Evaluačný kontrakt, ktorý má prednosť pred podkladom
Dataset: Round 2, SHA-256 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4, locked train [67, 3600000000) µs. Round 1 iba historická evidencia. Validation/test sú oddelené potvrdenia zmrazeného kandidáta; tento plán ich neotvára. Podľa Round 2 evidencie už bola celá public páska ekonomicky preskúmaná, preto nepoužívaj tvrdenie „untouched holdout“.

Hlavný benchmark: 5 expanding walk-forward foldov, initial train fraction 0.375, bez --split. Na rovnakom pláne zmeraj HB8 a HB5, prípadne kompatibilné existujúce baseline prevezmi. Každú zmenu porovnaj s izolovaným parentom aj s pôvodnou HB8 kontrolou, ak je porovnanie kompatibilné.

Približné score okná sú [1350,1800), [1800,2250), [2250,2700), [2700,3150), [3150,3600) sekúnd; presné mikrosekundy prevezmi z --plan-only. Každý fold resetuje účet, vlastné objednávky, features a online kalibráciu. Market kniha/FIFO sa rekonštruujú z prefixu bez callbackov stratégie. Súčet resetovaných účtov nie je PnL súvislého účtu.

Dôsledok: T1 [0,1200) nie je skórované OOS okno defaultu. T1/T2/T3 z podkladu používaj ako režimové popisy dát a diagnostiku dostupných score úsekov, s uvedeným pokrytím. Chýbajúce T1 PnL označ not evaluated, nie 0. Nezavádzaj single-window train run ako nový benchmark a nepoužívaj --legacy-replay na obídenie pravidla. Ak je potrebné vyhodnotiť úvodný crash obchodovaním, najprv osobitne špecifikuj forward-only plán s kratším prefixom, fit/warm-up obmedzeniami a znovu zmeraj baseline; bez toho netvrď, že cascade brake prežil prvých 15 minút.

Purged K-fold s 60 s purge z podkladu nie je hlavný benchmark; smie byť vopred zaregistrovanou doplnkovou diagnostikou, keďže používa aj budúce train bloky. Full-train fit a následný replay fit dát nie je OOS.

Pre fixed HB8 zachovaj všetky pôvodné experty a dolož dostupnosť celého artefaktu pred score oknom; použi --fit fixed --model-available-us <doložený čas>. Automatický HB25 fit nepovažuj za refit celého HB8 R/U stacku. Pri zmene features, 103-feature experta, scaleru, lookupu alebo labelu doplň kompatibilný fit recept v spoločnom evaluátore.

V každom folde fituj iba na povolenom prefixe: scaler, clipping nastavenia, regresie, lookupy aj policy. Použi Fold a training_mask(information_start, information_end) z time_splits.py. Zahrň celú feature históriu, label horizont a activation offset, ak patrí do cieľa. Extra embargo u fixed bez offline fitu je 0; u nového fitu deklaruj hodnotu aj skutočné informačné intervaly pred meraním. Univerzálnych 60 s nesupluje kontrolu skutočných intervalov.

4. Opakovateľný cyklus každej iterácie
Prečítaj parent výsledky a urči jeden mechanizmus. Napíš hypotéza → mechanizmus → kritérium vyvrátenia, baseline run, presné parametre a rozpočet ešte pred meraním.
Založ report/drafty, vyplň ich podľa TEMPLATE, registráciu a generovaný katalóg commitni na main. Vytvor experimentovú vetvu/worktree z registrovaného main podľa skillu; dáta a prostredie vo worktree explicitne priprav alebo používaj absolútne shared cesty.
Implementuj mechanizmus za vypínateľným flagom; zachovaj parent variant. Commitni implementáciu alebo zachovaj presný diff pred behom. Publikuj hypotézu a konkrétny candidate.
Over mechanicky relevantné testy a smoke, potom --plan-only, následne benchmark. Instrumentovaný variant musí pri vypnutej instrumentácii zachovať rozhodnutia; over deterministickú zhodu kontrolného replaya.
Ulož všetky run ID a artefakty; compare proti kompatibilnej baseline. Každý failed/timeout/partial batch je evidovaný pokus, nie víťazný subset foldov.
Pridaj interpretáciu cez runner note, doplň report „čo funguje a ako“ a „skutočné výsledky“. Rozhodni archive/inconclusive/promote podľa vopred zvoleného kritéria. Zachovaj aj užitočný zamietnutý mechanizmus.
Obnov katalóg, spusti catalog --check, commitni len vlastné súbory a uzavri vetvu cez --no-ff. Pri promotion over hash testovaného a aktívneho súboru; zmenený artefakt musí byť znovu zmeraný.
Príkazy; zástupné hodnoty nahraď existujúcimi súbormi/ID a pravdivou atribúciou:

uv run python experiment.py doctor --dataset 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4
uv run --extra native python build_native.py
uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'"
uv run python experiment.py new <r2-UTC-zxN-mechanizmus> --dataset 88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4
# Vyplniť report/hypothesis/candidate, registráciu commitnúť, implementovať na vetve.
uv run python experiment.py hypothesis --file experiments/<id>/hypothesis.json
uv run python experiment.py candidate --file experiments/<id>/candidate.json
uv run python experiment.py run --config <published-candidate.json> --folds 5 --initial-train-fraction 0.375 --plan-only
uv run python experiment.py run --config <published-candidate.json> --folds 5 --initial-train-fraction 0.375
uv run python experiment.py compare <candidate-run> --baseline <baseline-run> --json
uv run python experiment.py note --help
uv run python experiment.py catalog --write
uv run python experiment.py catalog --check
Na fixed baseline pridaj doložené --fit fixed --model-available-us … k obom run príkazom. Pre nový fit recept musí runner najprv vedieť recept explicitne vybrať a archivovať; neexistujúci CLI flag nevymýšľaj. Search beží bez plných logov; súčasný rýchly walk-forward neskladá plné fill logy. Potrebnú telemetriu doplň do evaluátora ako kompaktný sidecar alebo použi samostatný frozen replay zhodného score okna s plnými logmi. Diagnostika nesmie svojvoľne rozšíriť dátové okno.

5. Malé implementačné a výskumné úlohy
Každý riadok začína ako NEPOTVRDENÉ / not run. Poradie je závislostné; pokračovanie po zamietnutí rodiča musí používať posledný doložený parent, nie zamietnutý parameter. Technické infra úlohy nemajú vlastné tvrdenie o PnL.

A. Audit a merateľná kontrola
Úloha	Jedna zmena / hypotéza	Implementácia a kontrola
Zx1	Získať reprodukovateľnú kontrolu	Zmraziť HB8 a HB5, source/param/data/environment hashe, overiť R/U feature kontrakt a dostupnosť váh, plan-only, päť foldov. Prevziať kompatibilné existujúce runy. Výstup: baseline odkazy, nie nový víťaz.
Zx2	Telemetria nemení obchodnú politiku	Kompaktný observer v evaluátore, oddelený od standalone stratégie. Pred/po instrumentácii rovnaké orders/fills/PnL na kontrolnom okne. Zmerať overhead.
Zx3	Bezpečná rezervácia znižuje race riziko	Samostatne trackovať pending-new/live/pending-modify/pending-cancel. Rezervovať do potvrdenia; test čiastočný fill pred modify/cancel, reject modify a duplicitné private spracovanie. Porovnať pôvodný a safe HB8 bez zmien alpha/sizing.
B. Forecast škála, expert gate, tail a cascade (návrh 1 + Patch 0)
Úloha	Jedna zmena / hypotéza	Implementácia a malý rozpočet
Zx4	Zistiť, či predikcia je skutočne nafúknutá	Diagnostika bounded/flow príspevkov, p95/p99, tail kalibrácie, gate prepnutí, takes/h po foldoch a 300 s blokoch. Žiadny zásah do politiky.
Zx5	Pripraviť kauzálny refit	Fit recept pre skutočný HB8 25/103 kontrakt v experiment_tools/evaluation.py a súvisiacich moduloch; uložiť oba experty aj blend/intercept. Overiť online/offline features a zákaz label leakage na hraniciach.
Zx6	Samotný Round 2 refit pomôže	Najprv rovnaké pôvodné features bez novej normalizácie a bez novej exekúcie, každý fold fit len z prefixu. Toto je kontrola normalizovaného refitu.
Zx7	Normalizácia flow pridá nad refit	Bounded features ponechať, flow normalizovať kauzálnou vlastnou scale EWMA. Fixovať half-life 120 s, floor a prefix-only inicializáciu. Znovu fitovať váhy na rovnakej transformácii; neaplikovať staré váhy na nové jednotky.
Zx8	Robustný target zlepší tail trading	Proti Zx7 meniť iba fit label winsorizáciu ±4.5 ticku; zachovať report aj neclipped label metrík. Nie súčasne Huber regresia a ďalší sweep.
Zx9	Huber expert loss stabilizuje gate	Proti vybranému parent meniť iba squared error na Huber δ=1.5 ticku; zachovať gate deadband/časovanie a matured labels. Logovať prepnutia a tail losses.
Zx10	Saturácia passive shift zníži škodlivé step-backy	Iba fk*c*tanh(pred/c), c=0.9; IOC používa pôvodný výstup. Zmerať queue residence a passive markout. Žiadna zmena take hurdle.
Zx11	Piecewise tail kalibrácia predčí skalár	Sedem bucketov z podkladu, sampling 50 ms, 1 s matured label, clipped innovation ±4, minimálna podpora a konzervatívny fallback. Fixovať take hurdle 0.9 ticku; nesweepovať ho súčasne. Uložiť counts a priebeh kalibrácie.
Zx12	Cascade zvyšuje kvalitu protitrend takes	Presne definovať drift z pevného časového samplingu; EWMA s časovou váhou, rovnaké jednotky numerator/denominator a floor. Najprv iba +0.35 hurdle proti driftu, θ=0.35. Hodnoty z podkladu nepreberať bez kontroly mierky.
Zx13	Throttle pomôže až pri opačnom inventory	Proti Zx12 pridať iba 50 % passive replenishment pri opačnom inventory a abs(I)≥40; potom najviac θ={0.25,0.50} navyše. Úvodný crash netvrdiť ako otestovaný bez osobitného forward plánu.
Normalizačné τ=60 s, „300 s EWMA“ a half-life≥120 s sú v podklade nejednotné. Zx7 používa explicitný half-life 120 s a alpha=1-exp(-ln(2)*dt/120); ďalšia časová konštanta je nová evidovaná varianta. Bucket priory odhaduj z povoleného prefixu alebo doloženého staršieho artefaktu, nie z celej Round 2. Tail-markout expert loss je prípadná nová hypotéza až po Zx9.

C. PriorityRatchet (návrh 2)
Úloha	Jedna zmena / hypotéza	Implementácia a malý rozpočet
Zx14	Zmerať skutočné cancel races	Fills v intervale send-cancel→confirmation, lots, markout, návrat quote na rovnakú cenu do 500 ms. Rozlišovať jednotlivé matches a unique order ID.
Zx15	Reduce-only anchor zníži toxic exposure	Sloty anchor/topup/behind s live/target/pending qty. Fixovať threshold .45, anchor 15, q_ahead<400; najprv shrink bez behind topupu. Test zachovania FIFO aj fill pred aktiváciou modify.
Zx16	Behind quote doplní stratené pasívne príležitosti	Pridať iba behind order na 1 tick za touch. Odoslať až keď konzervatívny worst-case soft-band budget dovolí aj súčasný fill starej qty. Nestačí, že sa zmestí pod hard 1000.
Zx17	Hysterézia uchová front anchor	Replenish pod threshold−.15, potvrdené cancely a idempotentné prechody. Najviac štyri dodatočné one-factor varianty: threshold .35/.55 pri anchor 15, anchor 10/25 pri threshold .45. Bez 3×3 gridu.
D. Order-level queue hazard (návrh 3)
Úloha	Jedna zmena / hypotéza	Implementácia a malý rozpočet
Zx18	Koncentrácia a buffer rozlišujú markout	Touch-only observer q_ahead, sum_sq, n_eff, q_behind, market-only depth. Viac vlastných slotov vyhodnotiť na konkrétny order ID, nie „prvý user v knihe“. Stav 5 ms pred fill hľadať v časovanom buffri; neuvádzať budúcu koncentráciu ako kauzálny vstup.
Zx19	Behind buffer pomôže držať hodnotný quote	Iba bonus 0.12 ticku pri market q_behind≥350; explicitne overiť znamienko v quote formule. Bez anchoru pri touch použiť osobitný join-state.
Zx20	Fragile shield penalty zlepší adverse selection	Pridať iba penalizáciu 0.18 ticku pre market depth<180 alebo n_eff<1.4 a behind<80. Porovnať s bonus-only parent aj kontrolou.
Zx21	Thin opposite discount zlepší takes	Iba take discount .18 pri market opposite≤take_qty+30 a ≤3 orders; nepredpokladať, že vlastný IOC trvalo posunie cenu. Najviac .12/.24 po úspešnej základnej verzii.
E. WideSpread-Snipe (návrh 4)
Úloha	Jedna zmena / hypotéza	Implementácia a malý rozpočet
Zx22	Najprv overiť wide epizódy	Definovať spread z market-only book aj zo shared book vrátane user orders. Logovať oba: vlastná inside quote nesmie sama maskovať režim a opakovane spúšťať nový inside-step.
Zx23	Spread=2 smerová LIMIT zlepší capture	Fixovať θ=.35, fair_k=.65, size podľa safe budget; iba jedna zvýhodnená strana v midpoint ticku. Udržať bid<ask, bez self-cross a bez IOC vo wide režime.
Zx24	Inventory-only improvement je samostatná kontrola	Proti baseline iba reducing-side midpoint pri abs(I)≥55. Porovnať so Zx23; nesčítať účinky bez samostatnej kompozície.
Zx25	Spread≥3 umožní obojstranné improvement	Pridať integer price rule, clamp do spreadu, minimum ask−bid≥1 a explicitné množstvá. Pôvodné vzorce negarantujú spread s−2 pri každom skew. Najviac dve ďalšie one-factor θ=.25/.50; netestovať celý 3×3 grid.
Inside LIMIT nemá zaručený fill ani kladný markout: príchod je až po 5 ms, kniha sa môže dovtedy zmeniť a vlastná quote mení shared touch. Vyhodnocuj aj rejected/crossed-on-arrival LIMIT výsledky podľa reálneho simulátora.

F. CKS, lookup a 200 ms (návrh 5)
Úloha	Jedna zmena / hypotéza	Implementácia a malý rozpočet
Zx26	OFI/depth dá prírastok nad existujúce features	Najprv iba touch depth normalizované flow, D0=250, fixovaný model/regularizácia. Overiť definíciu touch depth: priemer vs súčet mení mierku 2×. Count flow škálovať count depth alebo explicitne zdôvodniť jednotky.
Zx27	L5 ratio pridá nový signál	Až potom druhá sada L5 ratios; zaznamenať skutočný počet nových features a online/offline parity. Prefix-only fit každej fold verzie.
Zx28	Empirický microprice lookup pridá hodnotu	3×21×21 buniek z prefixu, counts, shrinkage k jednoduchému prioru a smoothing iba z train buniek. Zadefinovať target/horizont; empirical future-mid table neoznačovať za presnú Stoikov Markov konštrukciu bez jej implementácie.
Zx29	Druhý horizont zlepší timing	Samostatný 200 ms fit adaptér s vlastnými label endpoints; conjunction gate pri .25 ticku. Najviac .15/.35 navyše; porovnať takes markout aj stratené príležitosti a celkový PnL.
G. SurplusTake (návrh 6)
Úloha	Jedna zmena / hypotéza	Implementácia a malý rozpočet
Zx30	Zmerať fill ratio a queue forfeiture	Na send/request a potvrdenie spárovať q_ioc, market opp depth, canceled/reduced passive qty, q_ahead, partial/reject/residual, matured markout. Odhad 0.835 je tvrdenie podkladu, nie garantovaný fill rate.
Zx31	Depth cap pomôže bez queue-cost modelu	Iba q_ioc=min(safe_band, market_opp_touch) a minimum 25; potom samostatná varianta min 40. Depth pri send nie je záruka depth pri aktivácii.
Zx32	Partial retain uchová FIFO hodnotu	Pridať modify retention pri ahead<250. Ak abs(I) worst case prekročí 100, čakať na reduction confirmation; ošetriť fill meniaci remaining medzi send a modify.
Zx33	Queue cost zlepší take surplus	Fixnú fill-probability nahradiť kauzálne doloženým prefix/online odhadom s fallbackom. Definovať M_min v tick-lotoch. Najprv c0=.26 oproti c0=0 pri rovnakom hurdle; iba potom .15/.35 a jedna base hurdle varianta .80.
H. Inventory a terminal (návrh 7)
Úloha	Jedna zmena / hypotéza	Implementácia a malý rozpočet
Zx34	Presne zmerať band a sweep	Penalty duration/amount, time abs(I)≥80/90, race excursions a market-only terminal sweep proti midpointu. Nezamieňať hypotetický sweep v 1200/2400 s za realizovaný PnL.
Zx35	Emergency ejection skráti skutočný breach	Iba abs(I)>100: jeden in-flight reducing IOC, qty z aktuálneho inventory a pending fills. Cena/depth nemusí garantovať fill; riešiť partial/reject aj opakovaný breach, žiadny bezpodmienečný spam.
Zx36	Cubic boundary pomôže bez interior zásahu	Zachovať pôvodný lineárny skew, pridať iba knee=65, κ=.50. Samostatne knee=75 a κ=.30. Interior nezmenený overiť testom; hurdle discount .20 je až ďalšia varianta s novým candidate ID.
Zx37	Terminal taper dá prenositeľnú výhodu	Iba keď je koniec session dostupný z povoleného kontraktu. Najprv 30 s, potom 45 s. Nehardcodovať konce foldov ako obchodný signál; umelé fold EOF nie je live session EOF. Bez doloženého end-time vstupu túto úlohu uzavrieť ako nevhodnú na promotion.
I. Tabular policy a kompozícia (návrh 8)
Úloha	Jedna zmena / hypotéza	Implementácia a malý rozpočet
Zx38	Najprv overiť, že policy je identifikovateľná	Definovať jednu alebo dve side actions, inventory účtovanie, duration kroku, reward/discount, transition support. Baseline replay neobsahuje výsledky nevykonaných akcií; nesmie z neho vzniknúť fiktívny action-conditional kernel.
Zx39	Získať action coverage v train prefixe	Použiť kauzálne simulator counterfactual probes alebo registrované behavior politiky výhradne vo fit prefixe. Uložiť counts na state-action, neistotu a conservative fallback pre sparse bunky. Započítať aj runtime/probe budget.
Zx40	Bellman policy predčí heuristiku	Fit kernel/policy pre každý fold zvlášť; porovnať lookup bez monotone constraints a s odôvodnenými constraints. Poradie hold/ratchet/step/take nie je automaticky monotónne a ask/bid symetria musí rešpektovať inventory. Zastaviť, ak chýba coverage; žiadne tvrdenie o 400 pozorovaniach na každú bunku bez counts.
Zx41	Malá kompozícia zachová samostatné prínosy	Vybrať najviac tri doložené neprekrývajúce sa mechanizmy. Postupne pridať každý a urobiť leave-one-out abláciu; max 6 nových konfigurácií. HB8 pôvodný aj safe parent zostávajú kontroly.
Zx42	Zmrazený kandidát spĺňa runtime a artefakt limity	Vybrať podľa predeclared kritéria alebo ponechať baseline. Overiť standalone file, imports, ≤1 MiB, 1 CPU, ≤2 GB a ≤900 s; zverejniť presný hash, závislosti a limity záverov. Validation/final alebo submission až podľa samostatných platných pravidiel a autorizácie.
6. Kritériá rozhodovania a rozpočet
Pred prvým meraním danej rodiny zamkni konkrétne kritérium; default pre obchodný prínos je súčet fold PnL aspoň +1 %, aspoň 4/5 kladných párových delt, bez vyššej penalty a bez poklesu najhoršieho fold PnL. Reportuj aj drawdown; jeho zhoršenie väčšie než 5 % znamená ponechať ako risk tradeoff, nie automaticky promote. Pri baseline drawdown=0 používaj absolútnu hodnotu a vysvetlenie, nie delenie nulou. Bezpečnostná oprava môže mať vlastné vopred deklarované non-inferiority kritérium a nemusí byť alpha promotion.

Mechanizmové brány sú navyše: ratchet cieľ −50 % race lots; queue rules cieľ +.03 ticku volume-weighted passive markout; tail/timing/surplus cieľ lepší net take markout bez zhoršenia celkového PnL; wide sleeve kladná párová delta v dostupných wide segmentoch. Sú to rozhodovacie ciele, nie sľúbené výsledky. Neprítomnosť udalostí alebo málo fillov = inconclusive.

Každá úloha najprv jedna základná implementácia a celý 5-fold batch. Dodatočné vyššie uvedené varianty sa spúšťajú iba ak mechanizmus podporuje telemetria a nenaráža na risk/runtime; inak archive a pokračuj ďalšou nezávislou hypotézou. Žiadne ďalšie automatické rozširovanie gridov. Každý nový pokus započítaj do tuning budgetu vrátane neúspešného a opakovaného po oprave. Rovnaký plán baseline možno reuse pri dokázanej kompatibilite; zmena evaluačných zdrojov môže vyžadovať novú baseline.

Prínos ostáva development evidence na preskúmanom public trhu; 4/5 foldov ani mnoho callbackov nie je dôkaz štatistickej nezávislosti alebo private zisku.

7. Povinná evidencia a definície telemetrie
Runner vlastní experiments/runs/<run-id>/request.json, frozen source/, outcome.json a folds/<n>/ s fit/result/metadata/PnL podľa skutočného typu runu. Nezakladaj druhý archív rovnakých výsledkov v reporte. Kompaktné nové telemetry sidecars musia byť jednoznačne spojené s run/fold ID, zdrojovým hashom a definíciou metrík; veľké arrays/logy nechaj ignorované s reprodukčným príkazom a hashom vstupu. Ak observer ešte metriky nevie získať, uveď unavailable, nie odhad vydávaný za výsledok.

Metrika	Presná požiadavka
PnL, drawdown, penalty	Per fold aj agregát, párové delty, score intervaly, účet resetovaný. Nikdy nefabrikovať spojitú PnL krivku zo samostatných účtov.
Predikcia a gates	SD/p95/p99, bounded/flow príspevok, tail counts/kalibrácia, expert loss a prepnutia; label timestamp a matured stav.
Passive fill markout	side*(mid(t+1s)-fill_price), volume-weighted tick/lot aj event-weighted; skutočný mid zdroj explicitne uviesť.
IOC markout	Oddeliť signed mid move od send/activation a net markout od fill price. Pri druhej definícii je spread už zaplatený; ďalších .50 ticku znovu neodčítavať.
IOC fill rate	Celkové filled lots / requested lots, takes/h podľa reálneho score času; odlíšiť orders, matches a lots.
Race fills	Lots po cancel send pred cancel confirmation; modify-in-flight fills osobitne. Reject/missing order nie je úspešné zmenšenie.
Wide PnL	Episode tag z market-only aj shared spread; príspevok po tagu nie je automaticky kauzálna PnL sleeve. Kauzálny prínos preukazuje párová ablácia.
Queue state	Konkrétne vlastné ID, market-only ahead/behind, n_eff, čas odčítania a odstup od fill; žiadne budúce features.
Inventory	Time abs(I)≥80/90, max exposure, pending worst case, penalty duration, sweep cost s definovaným znamienkom.
Runtime	Wall time celého batch aj foldov, callback mean/p95 ak merateľné, max RSS a observer overhead. Ciele <120 µs a <500 MB z podkladu sú nezaručené pracovné rezervy, hard limity ostávajú 900 s/2 GB.
Chýbajúce labels	Na EOF nedozreté 1 s/200 ms markouty vylúčiť a spočítať; neprenášať ich do ďalšieho foldu.
Každý report musí uzavrieť: čo sme predpokladali; čo sa implementovalo; čo presne prebehlo; všetky výsledky/parametre a run odkazy; čo hypotézu podporuje/vyvracia; obmedzenia; rozhodnutie a nasledujúci malý krok. Čísla „900 takes/h“, „.26 tick queue value“, „3 sekundy Bellman“ a podobné nepoužívaj ako lokálne fakty bez dôkazu.

8. Cielené overenie implementácie
Lifecycle: v simulator/simulator.py over _activate_modify, cancel a hard-limit kontrolu; natívnu implementáciu porovnaj na riadenom scenári. Reduce-only platí pre remaining qty v čase aktivácie, nie v čase send. Nepredpokladaj súčasné úspešné potvrdenie dvoch akcií iba preto, že boli poslané v rovnakom callbacku.
Feature/fit: offline-online parity, budúca perturbácia nesmie meniť skoršie predikcie, training-mask vyradí cezhraničné labels/history, scaler/lookup/policy sa resetujú podľa kontraktu.
Quote state: viac user slots na rovnakom price, empty side, partial fill, pending cancel/modify, rejects, oneskorené callbacks, duplikované signály; žiadne inventory spracovanie dvakrát.
Relevancia testov: rozšír existujúce tests/test_experiment_workflow.py, tests/test_experiments.py, native testy a príslušné mechanické scenáre iba podľa zmeny. Pri runner/catalog zásahu aj tests/test_experiment_catalog.py. Nepíš testy kopírujúce implementáciu bez kontroly správania.
Po source zmene invaliduj native build podľa existujúceho hash mechanizmu. Python reference používaj cez QMINERS_PYTHON=1 iba na parity, nie na bežný search.
Hotový plán umožňuje agentovi začať Zx1 a pokračovať po malých overiteľných krokoch. Samotný tento dokument nepotvrdzuje žiadnu Zx stratégiu.

use the remote runner if possible, if not, run locally