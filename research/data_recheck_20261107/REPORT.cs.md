# Nová data: recheck po pullu — 7. listopadu 2026

[Interaktivní HTML přehled](overview.html)

**Závěr: výhoda trendové sondy ze syntetického starteru se na nový soubor nepřenesla.** Stejný kód při 5 ms latenci ztratil −306 / −144 / −143 tick × lot v prvním, validačním a posledním časovém bloku. Opačný směr v posledním bloku ztratil −154. Silně se změnila hloubka knihy, intenzita a cenová dynamika. Samotné pojmenování `sample.csv.gz` nyní zavádí: obsah už není původní starter; původ stažení a round číslo zatím nejsou doložené.

## Co bylo staženo a co zůstává neznámé

Na začátku čistý `main@87c0211`, tři lokální commity před společným základem a jeden upstream commit. Po přečtení AGENTS, CORE_KNOWLEDGE a wiki HIGH PRIORITY proběhl uživatelem požadovaný `git pull --no-rebase --no-edit origin main`. Vznikl běžný merge **`8ea4bf0`**; žádný rebase, squash, reset ani force-push. Git author/committer identita byla před tvorbou commitů ověřena. Merge mění pouze data, simulator/CLI/modely jsou stejné jako v původním auditu.

Nový obsah dodal týmový commit **`13bf260b6820e1a86d236a0f3ec5bfcd854e9639`**, `chore(data): update sample dataset`. Commit nahrazuje gzip pod existujícím názvem, neobsahuje download manifest, zdrojový odkaz ani round označení. Odlišnost od starteru je prokázaná hashem; **nelze doložit, zda jde o reálná, generovaná, playground či round data**. Pravidelný rozsah limit sizes a symetrie toku samy původ neurčují. Dataset se tedy ve výstupech nazývá „nový/náhradní týmový soubor, původ nepotvrzen“.

| Identita | Původní starter | Nový soubor |
| --- | --- | --- |
| Gzip bytes | 388 653 | 16 009 314 |
| Rozbalené bytes | původní audit | 72 508 697 |
| Řádky | 53 758 | **2 000 000** |
| Čas prvního/posledního eventu [s] | 0 / 3599,000003 | **0,027441 / 5749,896405** |
| Rozsah | 59,983 min | **95,831 min** |
| Gzip SHA-256 | `c5f3538ca9c02362c5d1c4f4724230514df7f9850c3b6b6aaa661aef89e9b5f6` | `adc91a0e8d02003c421f26b215069a7893f355d5ffc37a408ee6fcee31688b7f` |

Rozbalené nové CSV má SHA-256 `dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08`. Reálná inventura `data/` po pullu obsahuje pouze `.gitkeep` a tento nový gzip. Původní starter není dalším souborem v `data/`, zůstává v Git historii a jeho výsledky v [původním auditu](../sample_audit_20261107/REPORT.cs.md).

README, CORE_KNOWLEDGE i původní split manifest popisovaly starý hash. Původní `check_splits.py` na novém souboru **správně skončil `dataset checksum mismatch`**. Není to důkaz poškozených nových dat ani důvod checksum obejít. Cizí split manifest zůstal beze změny; nový recheck má vlastní [metadata](metadata.json) a [plán](frozen_plan.json).

## Zmrazení před analýzou a hranice evidence

Po prvním metadata průchodu (schema, hash, rozsah, počet a časové pořadí) a přečtení prvních 12 řádků vznikl commit **`f6e64ad`** s pevným plánem, ještě před grafy, signály nebo PnL nových dat. Feature signy, horizonty 1/5/10 s, sonda, velikost, držení, cooldown i latence navazují na starý audit. Nebyl fitován model, vybírán vítěz ani proveden grid search.

| Blok | Interval CSV [s], pravý konec otevřený | Sondy |
| --- | --- | --- |
| První / train | `[0,027441; 2874,961923)` | po směru, 5 ms |
| Validation | `[2874,961923; 4312,429164)` | po směru, 5 ms |
| Poslední / test | `[4312,429164; 5749,896406)` | po směru 5/20 ms, proti směru 5 ms |

Poslední hranice je o 1 μs za posledním eventem, aby byl zahrnut. Grid je `first_event+0,5s+k×1s`, as-of pouze poslední event **≤ čas bodu**. Label musí skončit striktně před koncem svého bloku; trailing features používají pouze minulost. Kontrola `signal_table` používá podíly délky se zlomkovými hranicemi do 1 μs od těchto celočíselných hranic; žádný bod/label mřížky mezi nimi neleží. Metadata o přístupu jiných členů týmu nemáme, proto necertifikujeme týmově unseen test. Po této kompletní analýze už je celý soubor prozkoumaný. Opravy zachování missingness a vážení event study neměnily předem zmrazené obchodní sondy.

## Data, order flow a rekonstrukce

Schéma `Time,Operation,OrderId,Side,Volume,Price,Lifespan` souhlasí s parserem. Čas v sekundách, převod na mikrosekundy stejný jako engine. `B` buy / `A` sell, `G` limit / `F` IOC. Insert může křížit; cancel odstraňuje zbývající množství podle ID. Cena exekuce je maker cena, FIFO. Trade match není totéž co agresivní market insert: jeden insert může vytvořit více fillů.

| Typ | Počet |
| --- | ---: |
| Limit buy G | 516 559 |
| Limit sell G | 516 470 |
| IOC buy F | 17 281 |
| IOC sell F | 17 222 |
| Cancel | 932 468 |

Žádný pokles či duplicita timestampu, opakované insert ID, unknown cancel, neplatný lifespan/side ani nekladná insert cena/objem. Žádný cancel payload navíc. Limit inserty zde nekříží. Z **34 503 IOC** má **33 718** alespoň jeden fill, **785** nemá fill. **131 778 trade matchů** vytvoří **3 177 589 lotů** zobchodovaného objemu (buy 1 582 394, sell 1 595 195). Část IOC zůstává nevyplněná; residualy neodpočívají.

```text
34 746 269 inserted
= 2 × 3 177 589 matched + 27 813 303 cancelled remaining
  + 573 438 IOC discarded + 4 350 terminal resting
```

Bilance má residual nula a byla kontrolována **po každém z 2 milionů eventů**. Faktor dva počítá množství odebrané z obou vložených objednávek. Konečné odpočívající orders jsou pravostranně cenzorované; cancelled lifetimes zahrnují jen skutečně zrušené orders.

Limit sizes jsou 20–40 lotů, průměr 30,016 buy / 29,993 sell. IOC je výrazně těžší ocas: medián **41** lotů na obou stranách, průměr 107,599 / 109,837, maximum **6 558 / 21 367**. Velké IOC a změny hloubky proto nesmějí být nahrazeny předpokladem vždy malého jednoho fillu. Medián času do zrušení je 0,500287 s, průměr 0,702855 s, maximum 11,974127 s.

Průměrně **347,826 eventů/s** (starter 14,933), medián 348, p99 409, maximum 444. Interarrival medián **1,901 ms**, průměr 2,875 ms, p99 14,5 ms, maximum 57,458 ms. První a poslední sekundový bin jsou neúplné. Počet eventů není počet nezávislých vzorků.

Recheck používá skutečný engine a oddělenou reference implementaci FIFO s cenovými frontami a explicitními level totals. **Všech 131 778 matchů** souhlasí v čase, maker/taker ID, ceně, množství i znaménku. **3 000 snapshotů** (prvních 1 000, potom každých 1 000 eventů a poslední) souhlasí v jednotlivých veřejných orders a jejich pořadí; počet celých knih navíc souhlasí na kontrolních bodech. Netvrdíme úplné porovnání každého snapshotu jako u malého starteru. Konzervace je ověřena na každém eventu a trade matching u všech matchů. Reference prošla nezávislou kontrolou proti pomalé jednoduché rekonstrukci na 60 × 100 generovaných eventech, včetně plných pořadí po každém eventu.

## LOB, ceny, volatilita a režimy

| Metrika | Starter | Nový soubor |
| --- | ---: | ---: |
| Časově vážený spread [tick] | 2,000 | **1,587765** |
| Event spread rozsah [tick] | 2–2 | **1–4** |
| Časově vážené bid orders | 1,0 | **64,817** |
| Ask orders | 1,0 | **64,723** |
| Bid depth [lot] | 24,720 | **1 935,990** |
| Ask depth [lot] | 24,771 | **1 931,314** |
| SD 1s midpoint změny [tick] | 2,567 | **0,504072** |
| Lag-1 autokorelace 1s změny | 0,58875 | **0,03784** |

Časové průměry jsou podmíněné platnou dvoustrannou knihou. Maximum současně odpočívajících orders je **195**, maximum obsazených cenových úrovní na obou stranách dohromady **10**. Veškerá hloubka zde leží v public depth 20 ticků, takže časové průměry viditelné a celkové hloubky souhlasí. Počet objednávek je počet jednotlivých orders, ne počet cenových hladin. Větší počet orders znamená potřebu modelovat skutečnou FIFO frontu před vlastní kotací; pouhý touch nestačí k tvrzení fillu.

Pouze **11 neúplných post-event stavů**, celkem **0,05296 s**, validní kniha po **99,999079 % času**. Původní celočíselná sampling past se nepřenesla: absolutní grid offset 0 má **0 chybějících midpointů z 5 749**, stejně i offsety 0,25/0,5/0,75 s. Hlavní grid relativní k prvnímu eventu má **1 neúplný bod z 5 750**; neposouvá se dodatečně, aby ho obešel. Změny procházející missing bodem se vyřadí. Kvantily a korelace počítají jen platná pozorování/páry.

Grid midpoint má rozsah **9 966–10 022,5** ticku. Platných 1s změn 5 747, průměr +0,000261 ticku, SD 0,504072, min/max −2/+2. Nulových je 41,152 % platných změn. SD 1s log return je 0,000050442 = **0,5044 bazického bodu**. Realized variation 1 460,25 tick² na této mřížce. Žádná anualizace. Return ACF pro lag 1/2/5/10/20: 0,03784 / 0,00634 / 0,01474 / 0,00772 / 0,00739, vždy pouze platné páry.

![Nový midpoint a spread, časové hranice označené čárkovaně.](new_market.png)

Čtvrthodinové bloky mají SD 1s změny přibližně 0,494–0,515 ticku a průměrné grid spready 1,57–1,63. Posuny ceny v blocích −3 / +3 / −26,5 / +3 / +19,5 / +20 / −14 ticku ukazují střídání směru při podobné volatilitě; poslední blok je kratší než 15 min. Jde o popis jedné cesty, ne intraday sezónnost ani nezávislé dny. Úplná tabulka je v [regimes.csv](results/regimes.csv).

## Post-trade efekt a signály

Event study počítá **jednou každý agresivní insert s fillem**, ne každý jeho dílčí match. To brání převážení velkých IOC jen proto, že procházejí více orders. Předchozí audit měl jeden match na IOC, tedy stejné pozorovací jednotky. Target je podepsaná změna midpointu vůči stavu těsně před insertem; ne exekuce za budoucí či minulou cenu. Missing midpoint před nebo po eventu se vynechá, počet použitelných pozorování proto závisí na horizontu.

| Horizont po agresivním insertu | Starter [tick] | Nová data [tick] |
| --- | ---: | ---: |
| 0 s | 0,000 | +0,0494 |
| 1 s | +3,0563 | +0,0154 |
| 5 s | **+10,0530** | **+0,0187** |
| 10 s | +9,1393 | +0,0165 |
| 20 s | +7,2483 | +0,0211 |

V nových datech je malý okamžitý posun a částečný návrat, nikoli mnohatickový pokračující trend ze starteru. To je deskriptivní skutečnost, ne formální identifikace generátoru. Oddělené markouty v summary jsou **vážené match počtem**: po 5 s průměr −0,8706 ticku od ceny příslušného market fillu do midpointu, bez našeho opožděného vstupu a bez následného výstupu. Nesměšovat je s event-weighted tabulkou ani s realizovaným PnL.

Pevný screening: imbalance, 1s momentum, signed trade volume 5s a sampled OFI 1s. Poslední je změna mezi dvěma grid BBO, nikoli plný event OFI. Oproti starému souboru by šlo validní event OFI rekonstruovat téměř všude (1 999 984 dvoustranných přechodů), ale v tomto předem omezeném rechecku se nepřidával nový model ani search.

Následuje `sign(feature) × Δmid za 5s`, jen při nenulovém signálu. **Není to PnL.**

| Feature | Train | Validation | Test | Test 95% blokový interval |
| --- | ---: | ---: | ---: | --- |
| Queue imbalance | **+0,1659** | **+0,1397** | **+0,1575** | **[+0,1069; +0,2109]** |
| Momentum 1s | +0,0392 | −0,0060 | +0,0346 | [−0,0363; +0,1148] |
| Signed trade volume 5s | −0,0199 | −0,0845 | +0,0038 | [−0,0524; +0,0583] |
| Sampled OFI 1s | +0,0935 | +0,0469 | +0,0973 | [+0,0367; +0,1606] |

Imbalance korelace s 5s targetem je v testu **0,1654** (1s target **0,3527**); směrová shoda na nenulových predikcích a pohybech je pro 5s 57,30 %. Imbalance má tedy kauzální predikční diagnostiku, ale průměrný pohyb kolem **0,15 ticku** je hluboko pod typickým roundtrip spread nákladem kolem **1,59 ticku**. Není tím otestovaná cost-gated threshold strategie ani pasivní maker.

Intervaly používají stejné 60s blokové bootstrapy jako starý audit, 2 000 resamplů, seed 20261107. V testu přibližně 25 bloků; mezi bloky může zůstat závislost a nebyla provedena korekce na čtyři features a tři horizonty. Žádné p-hodnoty nebo důkaz obecného edge. Výběr dalšího výzkumu podle této tabulky z ní činí vývojový podklad.

![Zánik následného trendu a ztráta na roundtrip stejné pevné sondy.](edge_comparison.png)

## Exekuce: pět předem daných běhů, žádná optimalizace

Použit beze změny `PulseProbe` z původního auditu, jehož SHA je zmrazen v plánu a ověřen runnerem. Žádné strategie ostatních nebyly upravené. Pro každý blok se kniha přehrává od začátku; mimo daný interval se neotevírá inventory. Jeden lot IOC za **pozorovaný** touch, limit se po dobu latence neposouvá podle budoucího touch, držení alespoň 5 s, po uzavření 10 s cooldown, žádný druhý příkaz během čekání, konec nových vstupů 60 s před koncem. Latence 5 ms, zátěž 20 ms pouze pro poslední blok. Opačný směr byl také zmrazen předem.

| Blok / varianta | Uzavřené cykly | PnL [tick × lot] | Průměr / cyklus | Podíl kladných cyklů |
| --- | ---: | ---: | ---: | ---: |
| Train, po směru 5 ms | 186 | **−306** | −1,6452 | 4,30 % |
| Validation, po směru 5 ms | 91 | **−144** | −1,5824 | 2,20 % |
| Test, po směru 5 ms | 91 | **−143** | −1,5714 | 8,79 % |
| Test, po směru 20 ms | 91 | **−129** | −1,4176 | 4,40 % |
| Test, proti směru 5 ms | 91 | **−154** | −1,6923 | 3,30 % |
| No-trade, celý tape | 0 | **0** | — | — |

Všech pět běhů skončilo flat, bez rejectů, nevyplněných IOC a penalizace. Všechny fills leží uvnitř vlastního bloku. Cash přesně odpovídá součtu `−sign×price×quantity` v [fill ledgerech](results/probes.csv); při flat je cash rovna PnL. Absolutní inventory nejvýše jeden lot; nejde o test hard limitů, velkých pozic nebo maker fillů. Lepší PnL při 20 ms není důkaz výhody pomalosti: změní se načasování konkrétních fillů a zavření. Obě varianty jsou ztrátové.

Původní poslední blok měl +334 na 39 cyklech, +8,564/cyklus. Nový má jinou délku, četnost a tržní proces; nesrovnávat pouze celkové PnL a ignorovat jmenovatele. Předem daná procedura nyní jednoznačně neprokazuje obchodovatelnou trendovou výhodu.

Při dodatečném hypotetickém poplatku 0,1 / 0,5 za vyplněný lot vychází poslední 5ms blok **−161,2 / −234**, 20ms **−147,2 / −220**. Lokální engine účtuje skutečné explicitní fees **0**; jde o odečet z pevného ledgeru, bez zpětné reakce politiky. Spread i pohyb ceny jsou již ve fill cenách, znovu se neodečítají. PnL není peněžní měna ani private soutěžní score.

## Co udělat dál

1. **Potvrdit původ souboru.** Týmový commit dokládá doručení, nikoli číslo kola nebo reálný/generovaný původ. Připojit download metadata; hash zachovat jako identitu. Nerozšířit závěr na jiné epizody.
2. **Trendovou sondu nepřenášet jako doporučenou soutěžní strategii.** Neotáčet ji automaticky: kontrola opačného směru také prohrává. Vyšší pozice ani větší model neřeší chybějící pohyb po nákladech.
3. **Omezeně otestovat inventory-aware kotování s imbalance proti stejné baseline bez signálu.** Malý predikovaný pohyb může upravovat cenu nebo jednostranné riziko kotace; zde je to hypotéza. Nutné skutečné FIFO fills, cancel latency, markouty, koncová inventory a stejná risk kapacita. Žádná maker profitability zatím nebyla ověřena.
4. **Nový další kandidát potřebuje novou předem zmrazenou validaci/rezervu.** Tento soubor je už analyzovaný včetně poslední čtvrtiny. Použít další dosud neprozkoumaná data nebo transparentně pokračovat ve vývoji a rozlišovat private hodnocení pořadatelů.

## Reprodukce a ověření

```bash
cd /home/dev/projects/personal/qminers-templated
# Stejné izolované prostředí jako při předchozím auditu, requirements.txt zůstává platné.
/tmp/qminers-sample-analysis-20261107-venv/bin/python -B \
  research/data_recheck_20261107/recheck.py
MPLCONFIGDIR=/tmp/qminers-mpl /tmp/qminers-sample-analysis-20261107-venv/bin/python -B \
  research/data_recheck_20261107/present.py
/tmp/qminers-sample-analysis-20261107-venv/bin/python -B -m pytest -q -p no:cacheprovider \
  research/data_recheck_20261107/test_recheck.py research/sample_audit_20261107/test_analysis.py
```

Pro vlastní prostředí vytvořit Python 3.13 venv a instalovat [původní requirements](../sample_audit_20261107/requirements.txt). Skutečné verze: Python 3.13.15, NumPy 2.5.4, Pydantic 2.14.1, Matplotlib 3.11.2 a pytest 9.2.0. Raw CSV se dočasně rozbalí do `/tmp`, nic se neuploaduje. Runner ověří komprimovaný i rozbalený hash, zpracuje data bez držení všech CSV slovníků, uchová kompaktní číselnou historii pro markouty. Není submission soubor ani certifikace 2GB sandboxu. Výsledky původního auditu se nepřepisují.

Reprodukce do jiného místa: `recheck.py --out /tmp/qminers-replacement-reproduction-20261107`; výsledkový adresář porovnat po bajtech. `present.py` vytváří dva páry PNG/SVG a samostatné HTML bez internetu ze stejných uložených čísel. Jeho kontrola není nový obchodní pokus.

**13 pytest případů prošlo**: původních 9 příkladů/properties enginu a kauzálních labelů, plus nový FIFO reference-oracle na 6 000 generovaných eventech, tickově omezená viditelnost a cancel residual, missing-safe korelace a jedna event-study jednotka na více fillů. **3 projektové submit testy prošly s mockovanou sítí**, neproběhl upload. Původní split checker byl spuštěn a očekávaně odmítl nový hash; původních 8 split testů se neprohlašuje za ověření těchto nových dat. [Záznam ověření](verification.txt) obsahuje finální reprodukci a HTML consumer checks.

Technické pokusy: první kompletní nový průchod zachytil 1 missing grid bod a korelace s NaN zabránila validní JSON serializaci. Opravené jsou pouze společné platné páry a počty, chybějící hodnota se zachovává. Další kontrola oddělila match-weighted markouty od event-weighted event study: několik fillů stejného agresora nesmí být vydáváno za nezávislé agresivní impulsy. Sondy zůstaly beze změny. Ztrátové běhy jsou všechny uchované; nic se nevymazalo kvůli výsledku.

Zdroje: [CORE_KNOWLEDGE](../../CORE_KNOWLEDGE.md), [simulator](../../simulator/simulator.py), [CLI](../../simulator/main.py), [modely](../../simulator/models.py), [wiki index](../../../my-quant/wiki/index.md), [HIGH PRIORITY pravidla](../../../my-quant/wiki/sources/arena-dashboard-info-2026.md), [týmový eval protokol](../evaluation_protocol_20261107/PROTOCOL.cs.md). Identita nasazeného serveru, privacy repo a Read přístup `antoninkriz` zůstávají neověřené. Žádní další agenti nebyli spuštěni. Devshare doctor znovu hlásí `ready_for_static=false` a neodpovídající server; není k dispozici ověřená publikovaná URL ani expiry. HTML a data se externě nesdílí.
