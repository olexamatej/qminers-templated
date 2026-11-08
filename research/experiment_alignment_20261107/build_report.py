"""Render alignment evidence without changing immutable runs or original archives."""
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATASET = '362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940'


def read(path):
    return json.loads(path.read_text())


def number(value):
    if value is None:
        return 'N/A'
    return f'{value:.6g}' if isinstance(value, float) else str(value)


def link(path, base, label):
    import os
    return f'[{label}]({os.path.relpath(path, base)})'


def alias_label(alias):
    label = alias['label']
    match = re.match(r'r[01]-\d{8}-\d{6}z-(.*)-(C\d+)$', label)
    if match:
        return match[1].upper() + ' ' + match[2]
    if '/' in label:
        return label
    return label


def trade_table(rows, base, baseline, t18, detailed=False):
    headers = ['Konfigurace / původní označení', 'Nový run', 'PnL', 'Δ no-trade',
               'Δ T18', 'DD sampled', 'Penalty', 'Fills ID / matche / lots',
               'PnL/lot', 'Koncová I', 'abs(I) q50 / q68 / q95 / q99.7',
               'Cash / terminal sweep', 'Cykly', 'Runtime s / exit']
    lines = ['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |']
    for row in rows:
        outcome = row['outcome']
        m = outcome['metrics']
        short = row['candidate'].rsplit('-', 1)[-1]
        aliases = ', '.join(alias_label(a) for a in row['aliases'])
        label = f'**{short}** {aliases}'
        run = link(ROOT / 'experiments/runs' / row['run'] / 'outcome.json', base, row['run'])
        values = [label, run, number(m['pnl']), number(m['pnl'] - baseline),
                  number(m['pnl'] - t18), number(m['drawdown_sampled']),
                  number(m['breach_penalty']),
                  ' / '.join(number(m[k]) for k in ['fills', 'own_fill_events', 'traded_volume']),
                  number(row['pnl_per_traded_lot']), number(m['inventory']),
                  ' / '.join(number(m['abs_inventory_' + q]) for q in ['q50', 'q68', 'q95', 'q997']),
                  number(m['cash']) + ' / ' + number(m['terminal_markout']),
                  number(m['closed_position_cycles']),
                  f'{outcome["runtime_seconds"]:.3f} / {outcome["exit_code"]}']
        lines.append('| ' + ' | '.join(values) + ' |')
    return '\n'.join(lines)


def resolved(row):
    settings = row.get('resolved_strategy_settings', {})
    values = dict(row['effective_params'])
    values.update(settings.get('class_constants', {}))
    for name, fields in settings.get('dataclasses', {}).items():
        values.update({name + '.' + key: value for key, value in fields.items()})
    values.update(settings.get('module_constants', {}))
    return values


def risk_table(rows):
    lines = ['| Konfigurace | Explicitně rozlišený risk a parametry strategie |', '| --- | --- |']
    for row in rows:
        settings = resolved(row)
        if settings:
            params = '; '.join(f'`{k}={json.dumps(v, ensure_ascii=False)}`' for k, v in sorted(settings.items()))
        elif row['outcome']['strategy_class'] == 'TrendFollowerStrategy':
            params = 'Frozen source: IOC `quantity=1`, nejvýše jeden in-flight order, zákaz stejné strany dvakrát za sebou; vlastní inventory cap není v politice definován (platí engine risk). Konstruktor `{}`.'
        elif row['outcome']['strategy_class'] == 'TemplateStrategy':
            params = 'No-trade; žádné příkazy, params `{}`.'
        else:
            params = 'Konstruktor `{}`, bez zachycených konfiguračních konstant; přesná pravidla jsou ve frozen source daného runu. Risk není odvozen z prázdného slovníku.'
        lines.append('| ' + row['candidate'].rsplit('-', 1)[-1] + ' | ' + params + ' |')
    return '\n'.join(lines)


def evidence_for(node):
    fresh = HERE / 'diagnostics-results-v3' / (node.lower() + '.json')
    if node == 'D04':
        native = HERE / 'diagnostics-d04-native/d04-summary.json'
        if native.exists() and read(native)['status'] == 'completed':
            return native, 'Nová nativní TRAIN rekonstrukce a D04 analýza dokončena; spojeno všech 2 646 627 eventů a 225 286 matchů.'
        return fresh, 'Původní scalar D02 adaptér blokován: nemá maker/taker identitu potřebnou pro lifetime.'
    if fresh.exists():
        descriptions = {
            'D07': 'Nově změřen event study, s oddělenými vahami eventů/objemu, missing a purge na 40min hranicích. Nejde o strategii po 5ms exekuci.',
            'S10': 'Nově změřen touch versus top-k depth na společných příkladech a horizontech; rozdíl není PnL.',
            'S12': 'Nově změřen podepsaný agresivní objem na 0.1/1/5s cílech a třech train blocích.',
            'S14': 'Nově změřena kauzální reversion feature včetně warmup, missing a skupin spreadu; bez tradingového PnL.',
            'S15': 'Nově změřen expanding OLS: touch versus touch plus cancel/replenishment. Jde o postupné hodnocení uvnitř train, nikoli rezervovanou validation. Malý MSE přínos není potvrzená obchodní výhoda.',
            'S16': 'Nově změřeny signály na společné masce ve spread/volatility skupinách. Volatility median je popisné rozdělení daného train bloku, nikoli kauzálně fitovaný predikční klasifikátor.'}
        return fresh, descriptions.get(node, 'Nová analytická evidence; bez tradingového PnL.')
    old = {
        'D01': ('experiments/ROUND1_SPLITS.cs.md', 'Původní metadata a hranice zachovány; tato kontrola není ekonomické měření.'),
        'D02': ('experiments/r1-20261107-121500z-d02/summary.json', 'Původní nezávisle FIFO ověřený D02 producent a jeho train artefakty zachovány; nový trading engine se nevydává za znovu změřený původní producer.'),
        'D03': ('experiments/r1-20261107-121500z-d03/results.measure.json', 'Původní train časování zachováno; čekání na další callback není skutečná private aktivace.'),
        'D05': ('experiments/r1-20261107-121500z-d05/results.measure.json', 'Původní train spread/depth evidence zachována; event-time a grid váhy se nemíchají.'),
        'D06': ('experiments/r1-20261107-121500z-d06/train-analysis.json', 'Původní popisná train volatilita/ACF zachována; překrývající labely nejsou nezávislé příležitosti.'),
        'D08': ('experiments/r1-20261107-121500z-d08/verification.json', 'Řízené lifecycle ověření je technická evidence; ekonomická páska pro D08 není potřebná.'),
        'S09': ('experiments/r1-20261107-121500z-s09/analysis-result.json', 'Původní train touch evidence zachována. Párové srovnání s OFI obsahuje S11, nikoli rozdíl samostatných tabulek.'),
        'S11': ('experiments/r1-20261107-121500z-s11/analysis-d02-train-v1.json', 'Původní párové S11/S09 měření na společné masce zachováno; neprokázalo převahu OFI nad touch.'),
        'S13': ('experiments/r1-20261107-121500z-s13/train-analysis.json', 'Původní train momentum evidence je dostupná přímo v artefaktu; původní prázdný text výsledků ji neinterpretoval.')}
    if node in old:
        path, message = old[node]
        return ROOT / path, message
    return None, None


def build():
    plan = read(HERE / 'plan.json')
    results = read(HERE / 'results.json')
    audit = read(HERE / 'report-audit.json')
    run_audit = read(HERE / 'run-audit.json')
    rows = results['results']
    if not results['all_completed'] or results['comparison_error'] is not None:
        raise ValueError('Completed common cohort is required before rendering final conclusions')
    baseline_row = next(r for r in rows if r['candidate'] == plan['baseline'])
    t18_row = next(r for r in rows if any(a['label'] == 'r1-20261107-121500z-t18-C001' for a in r['aliases']))
    baseline = baseline_row['outcome']['metrics']['pnl']
    t18 = t18_row['outcome']['metrics']['pnl']
    mapping = {r['id']: [] for r in audit['reports']}
    for row in rows:
        for alias in row['aliases']:
            report_id = re.sub(r'-r\d+$', '', alias['hypothesis_revision'])
            if report_id in mapping and row not in mapping[report_id]:
                mapping[report_id].append(row)
            source = alias['original_strategy']
            if source.startswith('experiments/r1-20261107-125907z-legacy-mm/'):
                key = 'r1-20261107-125907z-legacy-mm'
                if row not in mapping[key]:
                    mapping[key].append(row)
    diagnostic_index = read(HERE / 'trading-diagnostics/index.json')
    risk_directory = sorted((HERE / 'risk-checks').glob('*/plan.json'))[-1].parent
    risk_receipts = {name: risk_directory / ('r32-v2.json' if name == 'R32' else 'r25.json') for name in ['R25', 'R32']}
    report = f'''# Audit a sjednocení experimentů — 7. 11. 2026

**{len(rows)} z {len(rows)} nových nativních TRAIN běhů dokončeno; strict compare přijal společný kontext.** {plan['input_count']} vstupních konfigurací a zdrojů se mapuje na {plan['candidate_count']} unikátních zmrazených konfigurací. Zachováno všech 39 původních reportů v přesných archivech a inventarizováno 15 historických výzkumných reportů/protokolů. Snapshot auditu v 13:19 UTC zachytil původních {len(run_audit['cohorts'])} kohort, které se lišily daty, splity, prostředím nebo zdroji enginu; jejich čísla se nepovažují za jednu srovnatelnou tabulku.

[Protokol před přeměřením](PROTOCOL.cs.md) · [všechny aliasy a parametry](plan.json) · [nové skutečné výsledky a strict comparison](results.json) · [audit původních běhů](run-audit.md) · [audit 39 reportů](report-audit.json) · [15 historických reportů](legacy-reports.json).

Hlavní zjištění: původní výsledky nebyly jednou srovnatelnou sadou. Nyní má každá existující obchodní konfigurace nový společný replay a explicitní risk; chybějící analytické pokusy mají vlastní receipts. R31 je dokončen pro všechny tři seedy. Rezervované části nebyly tímto přeměřením otevřeny a žádná strategie se tímto auditem nepromuje.

Rozsah sjednocení je původních 39 reportů na main (nyní 40 včetně tohoto auditu). Závěrečná [inventura větví](BRANCH_INVENTORY.cs.md) našla v lokálně uložených remote refs dalších 38 historických ID; [index](branch-inventory.json) zachovává refs, commity a hashe zdrojů. Tyto další pokusy byly pouze zaindexovány, nikoli přeměřeny nebo sjednoceny. Synchronizaci a push řeší jiné vlákno; tento audit neprovádí fetch ani nové běhy z těchto refs.

## Společné podmínky

Dataset `{DATASET}`, pouze TRAIN `[8661,7200000000)` µs, vždy 2 646 627 eventů. Backend `simulator._engine_native` byl ověřen ve workeru i výsledku každého běhu. Stejné execution zdroje, nativní binární hash, Python 3.13.15 a závislosti; detailní strict context je v `results.json`.

FIFO, latence 5 ms, public depth 20 ticků, fees 0, penalty-free pásmo ±100, hard potential limit 1000, penalty 10 000/s. Účet `flat-cold-start-market-history-eof-drain-v1`: market prefix bez strategie, nový účet/stav na začátku, warmup uvnitř úseku, původní EOF doběh a terminální sweep. Skutečný konec a execution config jsou u každého outcome.

Strategické cap10/cap20/cap95/cap100, quantity1/2/200 a exekuční politiky se záměrně liší. Společný engine neznamená shodný risk ani izolovaný přínos signálu. Parametry jsou explicitně rozepsány níže. `fills` počítá order IDs, `own_fill_events` matche, `traded_volume` lots. Drawdown a inventory kvantily jsou vzorkované; cykly nejsou nezávislé obchody. Runtime při {results['workers']} souběžných workerech není benchmark rychlosti. `pnl_se` se nepoužívá jako významnost.

## Všech 25 nových běhů

Δ T18 používá nový běh `{t18_row['run']}`. Značky A001–A025 odkazují na neměnný plán; zkrácené názvy jsou původní aliasy, každý úplný run má odkaz na skutečný outcome. PnL/lot nulové baseline je N/A. Žádný řádek nebyl vybrán podle vítězného výsledku.

{trade_table(rows, HERE, baseline, t18)}

## Explicitní parametry a risk

{risk_table(rows)}

Úplné zdroje a aliasy jsou v [plánu](plan.json); každý run má vlastní `request.json`, `source/`, `metadata.json`, `result.json` a `outcome.json`. Prázdný konstruktor neznamená chybějící strategické konstanty; kde jsou v dataclass/class constants, tabulka je uvádí.

## Analytické a technické experimenty

Tyto kontroly se neslévají s tradingovým PnL. Společným relevantním podkladem jsou kauzální D02 train artefakty. Jejich historický market-only Python producent má původní nezávislé FIFO ověření; použití artefaktů netvrdí, že producent byl znovu spuštěn novým nativním enginem. Grid labely, event study a skutečný fill markout se uvádějí odděleně.

| Experiment | Konkrétní receipt | Stav a omezení |
| --- | --- | --- |
'''
    for node in ['D01','D02','D03','D04','D05','D06','D07','D08','S09','S10','S11','S12','S13','S14','S15','S16']:
        path, message = evidence_for(node)
        report += f'| {node} | {link(path, HERE, path.name)} | {message} |\n'
    report+='''
Nové `diagnostics-results-v3` jsou finální receipts; předchozí neúplné diagnostické pokusy jsou zachovány v ignorovaných logs a původní reporty v přesných archivech. V3 opravuje D07 purge na 40min hranicích a práci s chybějícím aktuálním mid; S15 fit čeká také na skutečné uplynutí horizontu. Každý výstup nese vstupní/source hashe a missing/purge počty. S16 používá popisné rozdělení podle volatility daného bloku; nejde o live kauzální režimový model. S15 postupné vnitrotrain hodnocení není rezervovaná validation.

## Závěry a zbývající rozsah

Všechny tři plánované R31 seedy 11/23/47 jsou nyní skutečně přehrány; původní dva seedy zůstávají historií. Pravděpodobnosti jsou původní zmrazené parametry, ne nové ladění. Všechny varianty se reportují, žádný seed se nevybírá podle PnL.

R25 má samostatné latency stress receipts mimo jednotnou 5ms kohortu; R32 je explicitně retrospektivní srovnání jednotlivých změn na již pozorovaném train, nikoli factorial rozklad kombinované strategie. Konkrétní stav a odkazy jsou níže. Certified-pnl zůstává koncept bez kompletního dokázaného oracle certifikátu; netvrdíme dokončené ekonomické měření této odlišné otázky.

Toto je reprodukce a srovnatelné měření na známém train. Nejde o statistický důkaz, private skóre ani nové povýšení strategie. Dřívější validation expozice v mm-capacity zůstává hlášena; dřívější celopáskový přístup je nyní doložen zachovanou provenance a zachycenými zdroji z c7aeb3f: hash odpovídá přesnému Round 1 a poslední zpracovaný market čas dosahuje konce pásky. Jde o historickou expozici rezervy, která vyvrací týmovou unseen garanci. Tato kontrola nečetla testové ekonomické výsledky ani raw tape. Podrobnosti: [audit expozice](EXPOSURE_AUDIT.cs.md) a [strojový receipt](exposure-audit.json). Neměnný manifest a splity zůstaly zachovány. Tento audit neotevřel validation, test, final ani soutěžní submission.

## Ověření a reprodukce

```bash
.venv/bin/python -m unittest discover -s research/experiment_alignment_20261107 -p test_alignment.py -v
.venv/bin/python -m unittest discover -s research/experiment_alignment_20261107 -p test_diagnostics.py -v
.venv/bin/python research/experiment_alignment_20261107/build_report.py
python experiment.py catalog --check
```

Kontroly alignment ověřují přesné bajty všech 39 archivů, strukturu a odkazy reportů, manifest, všechny aliasy a konkrétní request/outcome společné kohorty. Výsledky běhů nejsou odhadnuty z testů. Cesty v byte-identických archivech zůstávají původní a vyhodnocují se vůči původnímu adresáři experimentu.
'''
    report += '\n## Diagnostiky skutečných nových běhů\n\n'
    report += 'R29 fee stress a R30 continuous blokové příspěvky jsou hotové pro všech 25 běhů; konkrétní receipt pro každý run je v [indexu](trading-diagnostics/index.json). R30M event-time fill markout 0.1/1/5 s byl změřen pro šest předem uvedených politik (T18, T20, inventory cap100/cap20, current a legacy). U zbývajících 19 politik není tato dodatečná diagnostika změřena; základní tradingové metriky jsou kompletní pro všech 25. Markout není PnL ani market-wide alpha.\n\n'
    report += 'Hypotetický fee 0.1/lot mění T18 2836 na 1078.8, T20 1590 na -54 a inventory cap20 87906 na 47842.6. Jde o postprocessing nezměněných fillů, nikoli nový engine run s fees.\n\n'
    for node, receipt in risk_receipts.items():
        status = read(receipt)['status'] if receipt.exists() else 'pending'
        report += f'{node}: **{status}**, ' + (link(receipt, HERE, receipt.name) if receipt.exists() else 'receipt dosud nevznikl') + '.\n\n'
    report += 'R25 používá stejný T18 source/params a pouze záměrně mění latenci 5→10/20/25/50 ms; nepatří do strict 5ms comparison. PnL postupně 2836/2813/2640/2260/1967, penalty vždy 0: původní 10/20ms podmínka je podpořena pouze na známém train. R32 ukazuje všech osm kontrol/variant bez dodatečného výběru; autoritativní r32-v2.json opravuje textovou délku OFI okna na 100ms, původní neměnný r32.json a mechanism-correction.json zůstávají zachovány. Změna size na2 zvedla absolutní PnL, nikoli izolovaný signál.\n\n'
    report += '## Zachycené nativní sestavení\n\n[Archiv native payload](native-artifacts.tar.gz) a [hashy/ABI manifest](native-artifacts.json) zachovávají čtyři původní binární moduly a jejich build manifest sdílené všemi 25 snapshots. ABI je CPython 3.13/Linux x86_64. Pro obnovení chybějících ignored binárních souborů konkrétního snapshotu použij:\n\n```bash\ntar -xzf research/experiment_alignment_20261107/native-artifacts.tar.gz -C experiments/runs/<run-id>/source/\n```\n\nJiné sestavení/prostředí vyžaduje nový candidate/run; starý důkaz se nepřepisuje. Archiv ani hash sám neprokazují správnost modelu nebo přenos na jiný systém.\n'
    report += '\n## Souběžná validation jiného workflow\n\nBěhem auditu byla do main začleněna samostatná [validation.decision.json](../round1_execution_20261107/validation.decision.json) podle [frozen protokolu](../round1_execution_20261107/validation.frozen.json): C004, T20 a no-trade, vybrán C004. Jde o jiný split a původní execution cohort; tyto tři výsledky nevstupují do společného 25řádkového TRAIN srovnání a tento audit je znovu nepřehrává. Neplatí tedy globální tvrzení, že tým validation nikdy neotevřel. Existující výběr se tímto auditem nepřepisuje. Tvrzení frozen protokolu o předchozí expozici je třeba číst spolu s hlášenou mm-capacity expozicí a auditovaným původem.\n'
    trading_files = [ROOT / item[key] for key in ['r29','r30'] for item in diagnostic_index['fee_and_block_diagnostics']]
    trading_files += [ROOT / item['r30m'] for item in diagnostic_index['markouts']]
    if trading_files:
        report += '\nÚplné mapování všech diagnostických receipts: [trading-diagnostics/index.json](trading-diagnostics/index.json).\n'
    (HERE / 'REPORT.cs.md').write_text(report)
    for item in audit['reports']:
        path = ROOT / item['report']
        text = path.read_text()
        node = item['id'].rsplit('-', 1)[-1].upper()
        specific = mapping[item['id']]
        block = '<!-- alignment-evidence:begin -->\n'
        block += 'Aktuální společné vyhodnocení 7. 11. 2026; původní hypotéza a všechny historické výsledky zůstávají v nezměněném archivu.\n\n'
        if specific:
            block += f'Nově dokončeno **{len(specific)}** zmrazených konfigurací na společném nativním Round 1 train; všechny requesty jsou train/!final a strict compare přijal společný kontext.\n\n'
            block += trade_table(specific, path.parent, baseline, t18) + '\n\n'
            block += 'Přesné efektivní parametry a risk: ' + link(HERE / 'plan.json', path.parent, 'neměnný plán včetně aliasů') + '. Rozdílné cap/size nejsou izolovaný signál.\n'
            if node == 'R31':
                block += '\nVšechny tři seedy 11/23/47 byly dokončeny. Hodnotí se společně, bez výběru vítězného seedu; starý neúplný pokus je historie.\n'
        else:
            receipt, message = evidence_for(node)
            if node in ['R25', 'R32']:
                receipt = risk_receipts[node]
                if receipt.exists():
                    status = read(receipt)['status']
                    message = ('Samostatný latency stress 10/20/25/50 ms versus 5ms T18; záměrně mimo společnou 5ms kohortu.' if node == 'R25' else 'Retrospektivní train ablace osmi kontrol/variant; nejde o factorial rozklad kombinované strategie ani unseen důkaz. Autoritativní r32-v2.json opravuje textový popis OFI okna na100ms; původní receipt zůstává neměnný.')
                    block += f'Nový stav: **{status}**. ' + message + '\n\nDůkaz: ' + link(receipt,path.parent,receipt.name) + '.\n'
                else:
                    block += 'Měření probíhá podle ' + link(risk_directory / 'plan.json',path.parent,'zmrazeného stress plánu') + '; výsledkový receipt dosud nevznikl.\n'
            elif receipt:
                block += message + '\n\nDůkaz: ' + link(receipt, path.parent, receipt.name) + '.\n'
            elif node in ['R29','R30'] or 'r30m' in item['id']:
                own_files = [p for p in trading_files if node.lower() + '.json' == p.name.lower() or ('r30m' in item['id'] and p.name.lower() == 'r30m.json')]
                if own_files:
                    block += 'Nové diagnostické receipts konkrétních společných běhů: ' + ' · '.join(link(p,path.parent,p.parent.name + '/' + p.name) for p in own_files) + '. Nejde o další strategický replay ani nezávislý PnL.\n'
                else:
                    old_name = 'markout_measure.json' if 'r30m' in item['id'] else 'results.measure.json'
                    block += 'Původní diagnostická evidence zachována: ' + link(path.parent / old_name,path.parent,old_name) + '.\n'
                    block += 'Společný nový T18 zdroj: ' + link(ROOT / 'experiments/runs' / t18_row['run'] / 'outcome.json',path.parent,t18_row['run']) + '. Starý diagnostický výstup se nevydává za znovu vypočtený nad novým během.\n'
            elif 'overview-splits' in item['id']:
                receipt=ROOT/'research/round1_overview_20261107/results-v2/summary.json'
                block+='Původní train-only market overview zachován: '+link(receipt,path.parent,'results-v2/summary.json')+'. Nejde o nový trading run ani otevření rezervy.\n'
            elif node in ['R25','R32'] or 'certified-pnl' in item['id']:
                block+='**not performed**: kompletní proveditelná implementace této otázky není doložena. Původní koncept je zachován v '+link(path.parent/'archive/20261107-before-alignment.md',path.parent,'původní předregistraci')+'. Audit nepřidává smyšlený run, PnL ani certifikát.\n'
            else:
                raise ValueError('Unmapped original report ' + item['id'])
        if 'certified-pnl' in item['id'] or node == 'D01':
            block += '\nHistorický full-Round1 přístup z c7aeb3f je nyní doložen shodným hash datasetu a posledním zpracovaným časem na konci celé pásky; původní prohlášení uninspected není týmovou unseen garancí. Audit nečetl ekonomické výsledky testu. Důkaz: ' + link(HERE / 'EXPOSURE_AUDIT.cs.md',path.parent,'audit historické expozice') + ' a ' + link(HERE / 'exposure-audit.json',path.parent,'metadata/source receipt') + '.\n'
        block+='\nSpolečné podmínky, definice metrik a omezení: '+link(HERE/'REPORT.cs.md',path.parent,'úplný audit')+'. Train evidence není unseen výhoda, významnost ani nové povýšení.\n<!-- alignment-evidence:end -->\n'
        text=re.sub(r'(?<=## Výsledky a závěr\n).*?(?=\n## Historie a důkazy)', '\n'+block, text, flags=re.S)
        path.write_text(text)
    umbrella = ROOT / 'experiments/r1-20261107-132300z-alignment/README.md'
    old = umbrella.read_text()
    catalog = re.search(r'<!-- experiment-catalog:begin -->.*?<!-- experiment-catalog:end -->', old, re.S)
    hypothesis = 'Existující politiky lze reprodukovat na jediném Round 1 train se stejným enginem, účetnictvím a metrikami. Kritérium: všechny proveditelné politiky mají zachycené vstupy, dokončený běh a strict compare se stejnou cohort. Změny risku jsou explicitní, nikoli signal-only srovnání. Nejde o novou hypotézu ziskovosti.'
    umbrella.write_text('# Jednotná reprodukce a audit experimentů\n\n## Hypotéza\n\n' + hypothesis + '\n\n## Mechanismus\n\nZmrazení existujících konfigurací, deduplikace přes zdroj/parametry/seed a nový nativní train replay. Žádný nový tuning.\n\n## Podmínky a metriky\n\n' + link(HERE / 'PROTOCOL.cs.md', umbrella.parent, 'Předem zmrazený společný protokol') + '; všechny metriky a rozdíly risku jsou v ' + link(HERE / 'REPORT.cs.md', umbrella.parent, 'úplném auditu') + '.\n\n## Výsledky a závěr\n\n34 vstupů, 25/25 nových dokončených konfigurací, strict compare přijat. Původních 39 reportů přesně archivováno; 15 historických reportů/protokolů inventarizováno. Všechny tři R31 seedy dokončeny. Train evidence, bez nové propagace nebo tvrzení významnosti.\n\n' + link(HERE / 'results.json', umbrella.parent, 'Všechny konkrétní nové runy a metriky') + ' · ' + link(HERE / 'trading-diagnostics/index.json', umbrella.parent, 'R29/R30/R30M receipts') + '.\n\n## Historie a důkazy\n\n' + link(HERE / 'plan.json', umbrella.parent, 'Zmrazené vstupy a aliasy') + ' · ' + link(HERE / 'report-audit.json', umbrella.parent, 'Původní reporty a archivní hashe') + ' · ' + link(HERE / 'run-audit.json', umbrella.parent, 'Původních sedm kohort') + '.\n\n' + (catalog.group(0) + '\n' if catalog else ''))
    print(f'Rendered {len(rows)} rows and {len(audit["reports"])} specific report evidence sections')


if __name__ == '__main__':
    build()
