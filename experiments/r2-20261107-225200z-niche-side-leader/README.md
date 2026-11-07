# Nesoučasná aktualizace bid a ask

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
| ID / round | r2-20261107-225200z-niche-side-leader / 2 |
| Team member / model / reasoning effort | Dominik Huml / gpt-6-astra / high |
| Parent coordinator | Dominik Huml / gpt-6.1-sol / xhigh |
| Registrace | 2026-11-07, před novým měřením této vlny |
| Baseline | research/ifj_niche_wave_20261107/baseline_181377.py SHA256 e20f087109b8fc9ef5e838a53705512c8c706fa824fd5cdde3c2534dce4b704e |
| Branch | t3/side-cohort-lead-lag (původní tool name t3/c6f92c26); start HEAD c9e03b8c834c69179d5002e200b9ee8f3311f8e8 |

## 1. Hypotéza

Směrový lead-lag cenových kohort může rozlišit stale protistranu od trvalého rozšíření spreadu.

R2 hash88ff641e962540c66fa1cc4a3547585d31838d0929340150690cabb4f3cfb9f4. Výzkum pouze train. Levná diagnostika nejprve prefix do1350s; všechny labely končí před cutoff. Ekonomické běhy pouze autorizovaným vzdáleným runnerem, standard5expanding folds/init0.375, stejné account reset/latency/risk settings. Žádný full API vývoj, nový holdout nebo competition submission.

Nejdřív jeden konkrétní veřejně kauzální mechanismus a negativní kontrola; pracovník před prvním měřením doplní konkrétní feature, label a stop rule. Nejvýše2enabled varianty a1fresh baseline, žádný grid. Pokud fresh kontrola nereprodukuje181377, nejdřív vyřešit rozdíl identity. Úspěch30k pouze při skutečné delta>=30000 proti identické baseline; menší přínos zůstává dílčí. Orientační contribution gate:>=2%,>=4/5pairedwins, penalty<=baseline+250, max sampledDD<=1.10baseline. Slabý nebo nekauzální první test znamená stop.

## 2. Mechanismus a ověření

Navržený, neověřený. První praktický důkaz má přednost před širokým čtením. Pracovník zachová model/source/data identity, přesné atributy gpt-6-astra/high, všechny neúspěchy, source snapshots a skutečné výsledky. No-action recorder musí vypnout všechny akční větve včetně IMPJ a odmítat send/cancel/modify. Změna execution vyžaduje ověření pending/latency/FIFO, nikoli pouze lepší proxy label.

## 3. Výsledky

**STOP / archive — předepsaný screen neprošel.** Žádné enabled varianty ani ekonomické běhy.

| Prefix diagnostika (není PnL) | Potvrzený leader | Opačné pořadí stran |
| --- | ---: | ---: |
| Unikátní epizody | 229 | 224 |
| Signed500ms mid změna | −0.01747 tick | +0.69420 tick |
| Residual vůči fixed baseline pred | −0.04647 tick | +0.04521 tick |
| Dostupná původní protější cena po5ms | 99.5633% | 98.6607% |
| Průměrná dostupná touch qty (podmíněně) | 1167.96 | 583.31 |
| Mid-markout po půlspreadu, dostupné případy | −0.58114 tick | +0.11538 tick |

Matched comparison: **86 párů, residual delta +0.006684 tick**, proti předem
požadovaným >0.10. Neprošly tři gates: absolutní residual, residual nad kontrolou,
a executable mid-markout. Dostupnost likvidity není chybějící podmínka;
naměřený směr je slabý. Raw rozdíl proti kontrole není kauzální odhad a
kontrola sama není nově schválený kandidát. Její vyšší raw markout odpovídá
vyšší baseline predikci; další obrácenou variantu po výsledku nepřidáváme.

**WF foldy / aggregate:** not run, záměrný stop před ekonomikou.
Fresh181377 nebylo opakováno; bez kandidátní ekonomiky neinterpretujeme žádný gain.
**Full:** unavailable — remote API neposkytuje full replay; nové full běhy
navíc nebyly autorizované. Žádná extrapolace, holdout nebo submission.
API také neexportuje kompletní backend build/evaluator hash; žádné nové API receipts nevznikly.

| Pokus | Kdo / model / effort | Skutečný výsledek |
| --- | --- | --- |
| side-leader-prefix-v1 | Dominik Huml / gpt-6-astra / high | 229 epizod, 86 párů; STOP |

Ověření: 9 syntetických assertions skutečného detectoru prošlo. Všech25459
prefix snapshotů má stejný mid a spread jako market cache; AST `_features`
je shodné s frozen parentem. SHA recorder source se shoduje s původním
no-action receipt; ten uvádí nulové akce. Re-run ekonomického simulátoru
neproběhl. `catalog --check` v tomto checkoutu hlásí stale `experiments/README.md`.
Koordinátor musí při integraci regenerovat globální katalog; omezení zápisů
jen do vlastního experiment path brání jeho úpravě v tomto workeru.

Reusable lever: [screen.py](screen.py); přesné epizody a pairing v
[evidence/episodes.json](evidence/episodes.json), souhrn a gates v
[evidence/screen.json](evidence/screen.json), source/data provenance v
[evidence/provenance.json](evidence/provenance.json), zmrazený parent
[evidence/baseline.py](evidence/baseline.py), původní cache receipt
[evidence/cache-origin.json](evidence/cache-origin.json), příkazy
[evidence/commands.txt](evidence/commands.txt).

**Rozsah negativního důkazu:** pouze asymetrie100/500ms cenových průměrů
potvrzená po50ms. Kratší sub50ms price-cohort synchronizace ani medián
absolutních cen nebyly změřeny. Použité středy jsou relativní k midu při
insertu, nikoli identifikované agent cohorts. Fixní koeficienty rodiče
byly fitnuté na stejném prefixu: residual je levná in-sample diagnostika,
nikoli nezávislý benchmark. Touch availability není přežití konkrétních
order IDs. OwnIOC mění budoucí book/fills; market-only diagnostika
nezaručuje dosažitelný PnL. Zdrojový prefix/cache byl převzat, jeho
provenance a shoda byly ověřeny výše, nebyl nově zrekonstruován.

## Předregistrace konkrétního testu (před prvním novým měřením)

První levný screen využívá existující no-action prefix recorder (50ms sampling),
nikoli realizovaný book obchodující strategie. Příznaky: `db=ib100-ib500`,
`da=ia100-ia500`, tedy změna středu distribuce čerstvých viditelných
insert cen relativně k předchozímu midu. Netvrdíme identitu agentů.
Stav UP začíná při db>=0.5 a abs(da)<=0.25; DOWN při da<=-0.5 a abs(db)<=0.25.
Potvrzení: stejný stav v dalším vzorku po alespoň50ms, nejvýše150ms,
protější touch nezměněn. Pak pouze jedna epizoda do opuštění stavu
plus500ms cooldown. Kontrola: UP s da>=0.5/abs(db)<=0.25,
DOWN s db<=-0.5/abs(da)<=0.25; stejné potvrzení, odpovídající stale touch.
Žádné výběry retrospektivních skoků.

Labely končí před1350s: signed(mid(t+500ms)-mid(t)), residual vůči
zmrazené baseline predikci, dostupná původní protější cena/qty v t+5ms
z market-only cache (stav před dalším eventem). Pair matching: stejný sign,
spread a signed baseline pred s tolerancí0.25tick; nejbližší aktivita
abs(icnt), abs(f100), abs(f1s), bez opakování kontrol. Deskriptivní
markout po odečtení půlspreadu není PnL.

Falsifiable STOP: méně než30 unikátních potvrzených epizod nebo20 párů,
průměrný directional residual <=0.10tick, přírůstek residualu nad kontrolu
<=0.10tick, dostupnost původní ceny za5ms <50%, nebo průměrný
executable500ms mid-markout <=0. Žádný z těchto neúspěchů nepovede k gridu.
Pokud projde: nejvýše jedna enabled overlay využívající stejné potvrzení
pro malou směrovou fair korekci; její konkrétní amplituda bude zapsána před ekonomikou.
Baseline ekonomika pouze při průchodu screenu; přesný source snapshot+diff před uploadem.

L0 ověření: syntetické posloupnosti pro potvrzení, reset, deduplikaci,
opačnou stranu a časový cutoff; testuje skutečný detector. Runtime-state
harness ani retained model nevytváříme. Ekonomická gate zůstává >=2%,
>=4/5paired wins, penalty<=baseline+250, DD<=1.10baseline.
Novelty check: coverage.json a AstraA řádky125–129 odlišují obecný návrh
burst detectoru od zde měřeného asymetrického stavu; IMPJ používá jediný
improving insert, zde se sleduje trvání asymetrie distribucí.
