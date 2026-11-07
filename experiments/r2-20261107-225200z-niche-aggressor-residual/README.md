# Agresivní LIMIT se zbytkem v knize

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
| ID / round | r2-20261107-225200z-niche-aggressor-residual / 2 |
| Team member / model / reasoning effort | Dominik Huml / gpt-6-astra / high |
| Parent coordinator | Dominik Huml / gpt-6.1-sol / xhigh |
| Registrace | 2026-11-07, před novým měřením této vlny |
| Baseline | research/ifj_niche_wave_20261107/baseline_181377.py SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e |
| Branch | `t3/aggressor-residual-signal` |

## 1. Hypotéza

Veřejné spojení taker ID a nového resting zbytku může odhalit ochotu platit a rozlišit informační sweep od noise.

R2 hash88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Výzkum pouze train. Levná diagnostika nejprve prefix do1350s; všechny labely končí před cutoff. Ekonomické běhy pouze autorizovaným vzdáleným runnerem, standard5expanding folds/init0.375, stejné account reset/latency/risk settings. Žádný full API vývoj, nový holdout nebo competition submission.

Nejdřív jeden konkrétní veřejně kauzální mechanismus a negativní kontrola; pracovník před prvním měřením doplní konkrétní feature, label a stop rule. Nejvýše2enabled varianty a1fresh baseline, žádný grid. Pokud fresh kontrola nereprodukuje181377, nejdřív vyřešit rozdíl identity. Úspěch30k pouze při skutečné delta>=30000 proti identické baseline; menší přínos zůstává dílčí. Orientační contribution gate:>=2%,>=4/5pairedwins, penalty<=baseline+250, max sampledDD<=1.10baseline. Slabý nebo nekauzální první test znamená stop.

## 2. Mechanismus a ověření

Veřejný join ověřen synteticky; na market-only prefixu nemá podporu. První praktický důkaz měl přednost před širokým čtením. Pracovník zachová model/source/data identity, přesné atributy gpt-6-astra/high, všechny neúspěchy, source snapshots a skutečné výsledky. No-action recorder musí vypnout všechny akční větve včetně IMPJ a odmítat send/cancel/modify. Změna execution vyžaduje ověření pending/latency/FIFO, nikoli pouze lepší proxy label.

## 3. Výsledky

**Rozhodnutí: STOP / archive pro tento předregistrovaný mechanismus.** První diskriminační prefix test nalezl0 událostí; následný audit potvrzuje0 joins v celých492207 callbackech. Není to odhad z malého vzorku matched událostí — v prefixu žádné nejsou.

| Důkaz | Výsledek |
| --- | ---: |
| Market trade matches / unikátní taker ID | 42217 /10913 |
| Veřejný taker ID současně resting v snapshotu, všechny callbacky | **0** |
| CSV G inserty / F inserty před1350s | 240461 /11371 |
| Obchodující taker ID podle původního CSV | **10913 F, 0 G** |
| Čerstvé pasivní inserty s platným5–500ms labelem po60s warm-up | 229474 |
| Low-ID nově viditelné kontroly, potenciální depth reveal | 8 |
| Sweep-and-rest matched počty v blocích0–450/450–900/900–1350s | 0 /0 /0 |
| Podmíněný efekt a5ms dosažitelnost této feature | nelze odhadnout, žádné události |
| Native syntetické testy | **3/3 PASS** |

CSV lifespan sloužil až následnému auditu, není vstupem runtime feature. API pole i pořadí matching→rest→callback jsou skutečné: syntetický buy LIMIT25 proti ask10 vytvořil Trade taker ID4 a ve stejném callbacku resting ID4 quantity15. Druhý případ oddělil IOC, passive a reveal. Třetí test navíc ukazuje významný limit závěru: **naše vlastní ask kotace může vytvořit match+rest u G příkazu, který by proti čistě market knize neobchodoval**. Market-only nula proto neprokazuje nulu při aktivní strategii. Takový znak by byl podmíněný na naše vlastní plnění, blízký fill-toxicity oblasti; zde není nově ekonomicky měřen ani vydáván za exogenní orderflow.

Předregistrovaný minimum-count gate>=200 selhal. Žádná enabled varianta, žádný forecast coefficient ani následný threshold search. Použitelný lever: `probe.py::detect` veřejný join, `probe.py` prefix-only recorder/audit a `test_probe.py` tři kauzální/native příklady. Originální baseline snapshot, zdrojové hashe, skutečný native module hash, commands, stdout a test výstup jsou v `evidence/`.

**WF:** baseline fresh ani candidate neprovedeny, foldy a aggregate unavailable; ekonomický gate se po prefix stopu neaktivoval.181377 je pouze rodičem dodaná reference, zde nereprodukovaná, žádný candidate gain netvrdíme. **Full:** unavailable; žádný nový full replay nebyl povolen, vzdálené API dle dodaného kontraktu full nepodporuje. Žádná extrapolace WF/full. Remote backend/evaluator hash API kompletně neexportuje; v tomto pokusu však žádný remote job ani request nevznikl.

No-action native prefix končí před1350s, fills=volume=PnL=0; to je invariant recorderu, nikoli ekonomický výsledek. Prefix array zůstává `/tmp/aggressor-residual-prefix.npz`, lze reprodukovat skriptem. Pro výpočet kontrol byly použity parent fixed1350weights, takže ani nenulový proxy efekt by nebyl nezávislý benchmark. Závěr nevyžaduje žádný odhad organizátorského generátoru.

Attribution všech nových pokusů: Dominik Huml / gpt-6-astra / high. Integraci no-ff a refresh centrálního katalogu ponechávám parentovi podle zadání; žádný push, merge, PR, holdout ani submission.

### Předregistrace konkrétního testu, 2026-11-07 22:57 UTC

Skutečná branch `t3/aggressor-residual-signal`, base `c9e03b8c`; autor Dominik Huml / gpt-6-astra / high. Git author i committer ověřeny proti existující konfiguraci.

Feature: veřejný market taker ID z trades v aktuálním callbacku shodný s novým market resting ID. Směr z book_side; resting limit a zbytek množství jsou pozorované, ne odhad IOC residualu. Kontrola: nový pasivní insert bez shodného trade ID; depth reveal oddělen jako znovu viditelné ID pod dosavadním maximem. ID slouží jen k joinu/čerstvosti, nikdy participant identitě. Sweep zde znamená agresivní match+rest, nikoli nutně více cenových úrovní.

Label: signed mid(t+500ms)-mid(t+5ms), oba stavy as-of, všechny labely končí před1350s. Podmínění kontrol na signed baseline pred v půltickových binech a přesný spread. Četnost, 5ms dosažitelnost (zbývající pohyb po latenci) a matched rozdíl jsou prefix diagnostika, nikoli PnL. Parent weights jsou fitované na celém1350prefixu, tudíž nejde o nezávislý benchmark.

Stop rule před novou mírou: >=200 sweep-and-rest událostí, >=100 matched událostí; průměrný signed rozdíl proti pasivním insertům >=0.10 tick po5ms a kladný ve>=2/3 časových blocích450s včetně posledního. Jinak STOP bez ekonomické varianty. Pokud projde, nejvýše jedna enabled forecast overlay se směrovou korekcí drženou100ms, velikost odhadnutá pouze z prefixu a cap0.5tick; baseline kontrola musí reprodukovat181377. Contribution gate uveden výše zůstává v platnosti.

L0 verification: syntetická veřejná callback sekvence musí rozlišit match+rest, čistý passive, IOC bez resting zbytku a depth reveal; no-action recorder zakáže send/cancel/modify a IMPJ. Zdroj simulator/models.py:201 a simulator/simulator.py:1185,1275 potvrzuje veřejné join fields a callback po matchingu. Novelty: coverage obsahuje generic sweep follow/continuation; related r2-20261107-211300z-sweep-continuation měl0/54 zlepšení, ale nepodmiňoval na residual join.

Závěrečná kontrola: `git diff --check` PASS,3/3 native/public tests PASS. `experiment.py catalog --check` vrací1: stale `experiments/README.md`; parent musí při integraci spustit `catalog --write`. Centrální index jsem neměnil kvůli výslovnému omezení zápisů na vlastní experiment path. Přesný výstup v `evidence/catalog-check.txt`.
