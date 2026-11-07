"""Build the offline Czech overview from measured train results."""
import argparse
import json
from pathlib import Path


def svg_plot(rows,key,title):
    values=[r[key] for r in rows if r[key] is not None]
    low,high=min(values),max(values)
    pad=max((high-low)*.08,.01)
    low-=pad; high+=pad
    def point(r): return (60+r['seconds']/7200*810,225-(r[key]-low)/(high-low)*190)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 280" role="img" aria-label="{title}">',
        '<rect width="900" height="280" fill="white"/><g font-family="sans-serif" font-size="12" fill="#334155">',
        f'<text x="60" y="20" font-size="15">{title} · pouze train</text>']
    for j in range(5):
        y=225-j*47.5; v=low+(high-low)*j/4
        parts.append(f'<path d="M60 {y}H870" stroke="#e2e8f0"/><text x="52" y="{y+4}" text-anchor="end">{v:.2f}</text>')
    for minute in range(0,121,20):
        x=60+minute/120*810
        parts.append(f'<text x="{x}" y="247" text-anchor="middle">{minute}</text>')
    for minute in (40,80):
        x=60+minute/120*810
        parts.append(f'<path d="M{x} 30V225" stroke="#64748b" stroke-dasharray="4 4"/>')
    path=' '.join(f'{point(r)[0]:.2f},{point(r)[1]:.2f}' for r in rows if r[key] is not None)
    parts.append(f'<polyline points="{path}" fill="none" stroke="#2563eb" stroke-width="1.7"/><text x="870" y="268" text-anchor="end">minuty od začátku pásky</text></g></svg>')
    return ''.join(parts)


def build(results,out):
    s=json.loads(results.read_text())
    template=(Path(__file__).parent/'overview.template.html').read_text()
    out.mkdir(parents=True,exist_ok=True)
    (out/'overview.html').write_text(template.replace('__RESULTS__',json.dumps(s,ensure_ascii=False,allow_nan=False).replace('</','<\\/')))
    for key,title in [('mid','Midpoint [tick]'),('spread','Spread [tick]'),('depth5','Součet hloubky pěti hladin obou stran [lot]')]:
        (out/f'{key}.svg').write_text(svg_plot(s['chart'],key,title))
    b=[x for x in s['blocks'] if x['minutes']==40]
    sig=[x for x in s['signals'] if x['signal']=='touch_imbalance' and x['horizon_seconds']==5]
    q=s['quality'];tw=s['exact_time_weighted'];v=s['volume']
    rows='\n'.join(f"| {i['index']} | {i['events']:,} | {i['mid_change']:+.1f} | {i['spread_grid_mean']:.4f} | {i['sd_return_1s']:.4f} | {i['trade_inserts']:,} |" for i in b)
    sr='\n'.join(f"| {x['block']} | {x['n']:,} | {x['signed_move_ticks']:.4f} | {x['correlation']:.4f} | [{x['cluster_ci_low']:.4f}, {x['cluster_ci_high']:.4f}] |" for x in sig)
    report=f'''# Round 1: nový dataset a kvalita splitů

Výsledek: **120/40/40 minut ponechat.** Dělení je technicky správné a train nabízí dvě postupné 40min kontroly. Zatím nemáme důkaz, že rezervy zastupují všechny režimy nebo že poskytují dost nezávislých obchodních cyklů. Rezervy nebyly tímto přehledem ekonomicky otevřeny.

[HTML přehled](overview.html) · [měření](results-v2/summary.json) · [bloky](results-v2/blocks.csv) · [všechny signály](results-v2/signals.csv).

## Původ a rozsah

Public Round 1 dle týmového importu 68ec02f, Matyasův ~/Downloads/round1.csv. Dashboard download nezávisle neověřen. V aktuálním data/ je round1.csv.gz; starý starter ani náhradní sample zde nejsou souběžným relevantním vstupem. Celkem 4 411 336 eventů za 200 minut; ekonomická analýza pouze prvních {q['rows']:,} eventů, [8661,7200000000) µs. CSV SHA-256 `{s['dataset']}`. Jiný hash sám neprokazuje nepřekrývání se starší páskou; taková kontrola nebyla provedena.

Jde o spotřebitele společné D02 rekonstrukce, **žádný nový průchod raw ekonomickými daty**. Zdroj D02 `947f1fa`; jeho receipt zastavil čtení na Time tokenu první vyřazené řádky. Gzip může uvnitř bufferovat další bytes, ale ekonomická pole rezervy nejsou parserem zpracována. Původní import ověřil celosouborovou identitu; nyní kontrolujeme hashe odvozených train artefaktů. Podrobný D02 summary, source hashe a absolutní umístění jsou v summary.json. Staré výsledky o trendové sondě neplatí automaticky na tento hash.

## Skutečné kontroly a mikrostruktura

- {q['rows']:,} eventů: žádný pokles ani shodný timestamp; žádné opakované insert ID či nekladná/chybějící insert cena nebo objem. As-of source timestamps nejsou nikdy v budoucnosti.
- {s['source']['match_records_checked']:,} market-market matchů souhlasí s nezávislou FIFO referencí; {s['source']['full_and_public_book_checkpoints']:,} kontrol plné a veřejné knihy. Konzervace po každém eventu, reziduál 0. Toto jsou kontroly D02; přehled znovu ověřil hashe, počty, součty a konzervaci odvozených dat.
- {s['event_types']['Insert']:,} insertů, {s['event_types']['Cancel']:,} cancelů. G limitů {s['order_sizes']['G']['n']:,}, F IOC {s['order_sizes']['F']['n']:,}. V train nekříží žádný G insert; v simulátoru křížit smí.
- **{q['unknown_cancel']:,} cancelů ({100*q['unknown_cancel']/s['event_types']['Cancel']:.2f} %) nemá v okamžiku cancelu živý zbytek.** Engine `_remove` vrací None: no-op. Mohou mířit na již vyplněné/odstraněné či neznámé ID. Bez maker lifecycle klasifikace nerozlišujeme důvod; není to samo o sobě vadná páska.
- {s['filled_aggressive_size']['n']:,} agresivních insertů má fill, {q['ioc_without_fill']:,} IOC nemá fill. Objem obchodů {v['matched']:,} lotů; jeden insert může mít více matchů. D02 neexportuje jednotlivé exekuční ceny, proto tento consumer netvrdí jejich rozdělení.
- Bilance: {v['inserted']:,} vložených = 2 × {v['matched']:,} matched + {v['cancelled']:,} cancelovaných + {v['discarded']:,} IOC discarded + {s['terminal_remaining']:,} resting lotů. Faktor 2 je spotřeba obou vložených objednávek.
- Limit size medián {s['order_sizes']['G']['median']:.0f}, p99 {s['order_sizes']['G']['p99']:.0f}, maximum {s['order_sizes']['G']['max']:.0f} lotů; IOC medián {s['order_sizes']['F']['median']:.0f}, maximum {s['order_sizes']['F']['max']:.0f}. Velké ordery nejsou automaticky identita účastníka ani trvalá likvidita.
- Věk pouze skutečně zrušených živých zbytků: medián {s['cancel_age_seconds']['median']:.4f} s, p99 {s['cancel_age_seconds']['p99']:.4f} s. Nejde o nepodmíněnou lifetime všech orderů. {s['terminal_orders']} terminálních orderů je pravostranně cenzorovaných.
- Intenzita {s['timing']['events_per_second']['mean']:.2f} eventů/s, p99 {s['timing']['events_per_second']['p99']:.0f}, maximum {s['timing']['events_per_second']['max']:.0f}. Interarrival medián {s['timing']['interarrival_ms']['median']:.3f} ms, p99 {s['timing']['interarrival_ms']['p99']:.3f} ms. První sekundový bin je nepatrně kratší.

## Kniha, ceny a režimy uvnitř train

Přesný časově vážený spread **{tw['spread']:.4f} ticku**, veřejná hloubka bid/ask {tw['bid_public_depth']:.1f}/{tw['ask_public_depth']:.1f} lotů. Dvoustranná kniha po {tw['two_sided_seconds']:.6f} s z analyzovaných 7199.991339 s; na 100ms gridu chybí midpoint v {q['grid_missing_mid']} z {q['grid_rows']:,} bodů. Spread na gridu 1–4 ticků, medián 1. Depth znamená kumulativní objem přes obsazené cenové hladiny v public 20tick okně, nikoli počet objednávek.

Midpoint na 100ms gridu {s['book']['mid_100ms']['min']:.1f}–{s['book']['mid_100ms']['max']:.1f}. SD 1s změny **{s['returns']['change_1s_ticks']['sd']:.4f} ticku**, log return SD {10000*s['returns']['log_return_1s']['sd']:.4f} bp. Nulových 1s změn {100*s['returns']['zero_fraction']:.2f} %. Realized variation {s['returns']['realized_variation']:.2f} tick². Bez anualizace. Return lag1 ACF {s['returns']['acf'][0]['returns']:.4f}; malé ACF neprokazuje nezávislost ani chybějící podmíněný signál.

| Train blok 40 min | Eventy | Mid konec − začátek [tick] | Spread 100ms | SD 1s [tick] | Inserty s fillem |
| --- | ---: | ---: | ---: | ---: | ---: |
{rows}

Mid změny používají první a poslední platný grid bod uvnitř bloku; rozdíl na hranici mezi body není zahrnut a změny bloků se proto přesně nesčítají do celkové změny. SD v blocích vyřazuje 1s změny přes hranici. V `blocks.csv` jsou také všechny 10min podbloky. Intenzita/spread jsou podobné, směr ceny se mění a SD klesá z 0,9625 na 0,9038 (~6 %). Nelze z jedné cesty vyvozovat intraday sezónnost, nezávislé dny nebo úplný seznam režimů.

![Midpoint](mid.svg)
![Spread](spread.svg)
![Hloubka](depth5.svg)

## Explorativní signály, nikoli obchodní výnos

Předem stanovené signály: touch imbalance `(bid_qty−ask_qty)/(bid_qty+ask_qty)` a přesná kumulativní event OFI změna za poslední 1 s. Cíle změny midpointu za 0,1/1/5 s; signál i target as-of. První sekunda každého bloku warmup, target striktně před koncem stejného 40min bloku. OFI okno s vynechaným oboustranným přechodem je vyřazeno i při výpadku mezi body gridu ({q['ofi_1s_invalid_windows']} neplatných oken celkem včetně počátečního warmup). Missing se nemění na nulu. Žádný fit, žádná optimalizace, nulový predictor má podepsaný pohyb 0. Vše je train exploration; tři bloky se nestávají třemi unseen holdouty.

Imbalance, horizont 5 s:

| Blok | Aktivní překrývající se body | Průměr sign(I) × Δmid [tick] | Corr(I, Δmid) | Přibl. 95% interval pro rovnoměrný průměr minut |
| --- | ---: | ---: | ---: | --- |
{sr}

Všech 18 kombinací (2 signály × 3 horizonty × 3 bloky) je v signals.csv. Intervaly: 40 stejně vážených minutových průměrů na blok, SE=SD minut/√40 a normální násobek 1,96. Jde o diagnostiku; nepokrývají vícenásobné zkoušení, cross-minute závislost ani výběr signálu a nejsou potvrzením alpha. Průměr všech 100ms bodů se může mírně lišit od rovnoměrného průměru minut kvůli purge/missingness. Přibližně 24 tisíc překrývajících se 5s labels není 24 tisíc nezávislých sázek; v 40 min je nejvýše 480 nepřekrývajících se 5s oken, pořád potenciálně závislých.

Imbalance má v train opakovaně kladný efekt přibližně 0,16–0,20 ticku za 5s. Proti spreadu ~1,07 to **nedokazuje ziskovost takeru**. Ani rozdíl signed_move−spread není skutečné PnL. Hypotéza pro další práci: využít signál pro skew/filtrování kotací a měřit adverse selection. Konkrétní ziskovost závisí na FIFO fillech, latenci, inventory a výstupu. OFI v této bezfitové sign diagnostice na 5 s slábne napříč bloky; nepovýšit ho bez ablace.

## Hodnocení zamknutých splitů

1. **Technicky v pořádku:** [0,008661;7200) / [7200;9600) / [9600;11999,999026) s, bez překryvu. Doložené počty 2 646 627 / 882 283 / 882 426 vznikly dřívější Time-only kontrolou; rezervy nebyly tímto přehledem načteny. Rozdíly v event counts nevadí, čas je správná osa pro tyto cíle.
2. **Dobrý vývojový kompromis:** train 0–40 → 40–80 min; pak 0–80 → 80–120 min. Fit/scalery jen v minulosti. Bloky se již popisně prohlížely, proto jsou to vývojové walk-forward kontroly, nikoli čistý závěrečný test. Porovnávat stejné account/risk podmínky a reportovat každý blok zvlášť.
3. **Horizonty se vejdou:** purge 0,1/1/5 s je malý vůči 2400 s; u 5s label vyřadit t ≥7195 s a obdobně na vnitřních hranicích. Pokud label zahrnuje obě 5ms exekuční latence či delší holding, purge podle skutečného posledního použití budoucnosti, ne slepě 5 s. Kauzální feature může používat starší tržní prefix; fit a účetní stav se nepřenášejí svévolně.
4. **Síla důkazu omezená:** train nabízí 18 843/18 891/19 132 agresivních insertů s fillem za blok, ale to nejsou naše obchodní cykly. Četnost příležitostí je vysoká; vlastní fill rate, round trips a jejich závislosti zatím tento overview neměří. 40 min má jen 40 minutových bloků; miliony eventů nezachrání vzácnou strategii.
5. **Reprezentativnost rezerv neznámá:** podobný spread a intenzita uvnitř train neprokazují podobné budoucí režimy. Hranice neposouvat podle nynější ceny, PnL nebo volatility. Samotné `uninspected` není team-wide přístupový audit a jiný hash nevylučuje historický překryv.
6. **Chránit zbývající evidenci:** max 12 unikátních validation konfigurací týmově, před otevřením cohort/baseline/risk/pravidlo výběru zmrazit. Po výběru jeden frozen final kandidát přes centrální runner. Tento přehled nepouští validation/final ani submission. Snapshot stavu jiného vlákna není audit celého týmu.

## Priorita pro tým

1. D08/FIFO/pending-cancel inventář ověřit a měřit základního makeru proti no-trade ve všech třech train blocích. Quantity1 a deklarovaný pracovní cap; engine penalty-free ±100 a hard exposure 1000 nejsou vhodný implicitní pracovní budget.
2. Ablace základní maker → inventory skew → imbalance skew/filtr. Stejná quantity, cap, obnova kotací i cost režim. Logovat markout fillů po 0,1/1/5s, fill ratio, cancel-to-fill, dobu v pozici, terminal sweep, drawdown a penalty.
3. Robustnost na velké odvolatelné ordery: porovnat raw touch imbalance s předem omezeným příspěvkem jednotlivých orderů/hladin. Zatím hypotéza; konkrétní clipping práh nepřizpůsobovat validation.
4. OFI testovat jako přídavný filtr pouze v ablačním páru. Naivní taker spuštěný každým znaménkem je nízká priorita: průměrná odezva je pod nákladovým prahem. Silnější podmíněný ocas však tato analýza nevylučuje.
5. Do validation poslat malou zmrazenou různorodou kohortu až po train stabilitě a risk kontrolách. Při málo round trips přiznat neprůkaznost, ne spotřebovat test dalšími pokusy.

## Simulator a hranice obchodovatelnosti

Ověřeno proti `simulator/simulator.py`: `_process_market_event` (G zbytek restuje, F zaniká; Cancel je ID-based no-op při absenci), `_execute_taker` (FIFO, maker cena, agresivní buy má book_side ask), `run_backtest` (pending před market eventem, pak public callback, EOF drain), `_mark_out_value` (terminal sweep protilehlé market likvidity). CLI nastavuje 5 ms send/cancel/modify, public 20 ticků, fees 0 a inventory penalty. 5ms prodleva pokrývá v průměru 1,84 eventu; jde o nepodmíněnou intenzitu, ne skutečné měření aktivace objednávek. 100ms artefakt nestačí k měření efektu 5ms latence; tu musí pokrýt skutečný replay.

Vlastní trading PnL/fill/adverse-selection replay zde **nebyl proveden**. Výsledky jsou deskriptivní fakta a explorativní signály, nikoli doporučení hotové strategie. Private soutěžní skóre, team-wide exposure audit, nezávislý dashboard původ a repository permissions nebyly ověřeny.

## Reprodukce a skutečné ověření

`analyze.py --artifacts <D02 train-v1> --out <nová-cesta>` kontroluje identitu/interval a všechny hashe; raw CSV neotvírá a odmítá existující výstup. `build_overview.py --results <nová-cesta>/summary.json --out <výstup>` sestaví offline HTML a SVG. Prostředí Python {s['versions']['python']}, numpy {s['versions']['numpy']}, pandas {s['versions']['pandas']}; plné příkazy a skutečné exit statusy viz `verification.txt`. Zdroj analýzy SHA-256 `{s['analysis_sha256']}`.

Přesné příkazy a obnova D02 artefaktů z uchovaného zdrojového commitu jsou v [REPRODUCE.cs.md](REPRODUCE.cs.md). Pro obnovenou D02 produkci použít její nový summary a nové artefakty společně; gzip container hash se může měnit s časem vytvoření. Výsledný ekonomický obsah a semantický grid digest musí odpovídat, nepřepisovat původní receipt. Vlastní skript nepotřebuje síť ani strategii a nevolá validation/final.

Původní results/ je zachovaný první explorativní výstup; results-v2/ je použitý v tomto reportu a navíc vyřazuje OFI okna s chybějícím přechodem a missing-side imbalance. První pokus v2 selhal na read-only numpy view v pandas3 ještě před výstupem; oprava použila funkční np.where a přidala cílenou kontrolu. Nepřepisujeme minulé výsledky.

Přehled splňuje lokální zobrazení; **Devshare publikace blokována**: `doctor --json` vrací ready_for_static=false, transport „Server returned no bounded RPC response“. Publikovaná URL/expiry/review URL proto neexistují. Nebyly sdíleny týmové soubory externě ani spuštěn soutěžní upload.
'''
    (out/'REPORT.cs.md').write_text(report)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--results',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    build(args.results,args.out)
