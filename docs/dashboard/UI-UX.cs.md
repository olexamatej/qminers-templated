# Výzkumný dashboard — návrh UI/UX v1

Stav: návrh pro implementaci, ověřený proti zdrojům na `c672eac`. Jde jen o návrh, žádná aplikace tu zatím není. Dashboard v1 **jen čte**. Nespouští experimenty, nepíše poznámky ani záznamy, nic nenahrává do soutěže a nic neoptimalizuje.

Dashboard odpovídá na dvě otázky:

1. **Experimenty:** jak si vedou pokusy proti konkrétnímu baseline běhu a jak se vyvíjely hypotézy, včetně chyb a nedokončených pokusů.
2. **Trh:** jak se trh choval v čase a co ve stejném časovém řezu dělal vybraný běh.

## 1. Ověřený výchozí stav

| Skutečnost | Zdroj | Dopad na návrh |
| --- | --- | --- |
| Jeden registrovaný dataset `dd4e00e2…`. Má 2 000 000 eventů, gzip `adc91a0e…`, původ i round jsou neznámé a páska je celá prozkoumaná. Splity jsou train / validation / **check**. | [dataset](../../experiments/datasets/dd4e00e281abe50c9a19e16c147ccbc0b5b69835fee567f00136402ef1e01d08.json), [WORKFLOW](../../experiments/WORKFLOW.cs.md) | Kontext datasetu je vždy viditelný. Původ se bere z `provenance`, nikdy z názvu souboru. |
| Tři no-trade běhy `r0-tracker-smoke-C001` (T→V→C) skončily `completed`, všechny metriky jsou 0. Jedna poznámka má závěr `supported`. | [`experiments/runs/`](../../experiments/runs/), [report r0](../../experiments/r0-20261107-112900z-tracker-smoke/README.md) | Výchozí data jsou triviální. Prázdné a nulové stavy musí vypadat jako výsledek, ne jako chyba. |
| Runner nemá pole „baseline“. Baseline existuje jen jako text v reportu. | [`models.py`](../../experiment_tools/models.py) `CandidateSpec` | V v1 vybírá baseline uživatel jako run ID (URL/CLI). Nic se neodhaduje. |
| Logy běhu se zapisují do `<root checkoutu, který běh spustil>/logs/experiments/<run>/` a jsou ignorované Gitem. V tomto worktree chybí. Absolutní cesta je v `request.json → worker_command[-1]`, hashe jsou v `outcome.json → output_sha256`. | [`runner.py`](../../experiment_tools/runner.py) `run_candidate` | „Lokální logy chybí“ je běžný stav. Logy z jiné cesty se přijmou jen tehdy, když sedí hash. |
| `pnl.csv` má sekundové vzorky v absolutních µs pásky (první řádek `27441`) a končí posledním market eventem. `fills.csv` obsahuje jednotlivé matche s kumulovanou cash/inventory. | `runner.worker`, `simulator.pnl_curve` | Všechny grafy sdílí osu **absolutního času pásky**. PnL kandidáta a baseline na stejném segmentu mají stejná časová razítka. |
| `Store.list_runs()` vrací `completed` / `failed` / `unfinished` / `corrupt_or_incomplete`. | [`store.py`](../../experiment_tools/store.py) | Tyto stavy se mapují 1:1. Loader navíc doplní kontroly v §6. |
| Zámek finálu je `experiments/final/<dataset>/opening.json`, dnes neexistuje. `test` lze spustit jen přes `final`. | `runner.open_final`, `models.Segment` | Zamčený test se v UI vykreslí jako prázdný zamčený blok, žádná data se pro něj nečtou. |
| Tržní artefakt `research/data_recheck_20261107/results/grid_1s.csv` má 5 750 sekundových bodů. Čas je v absolutních sekundách pásky, mřížka je `first_event + 0,5 s + k`, hodnoty jsou as-of k poslednímu eventu ≤ bod. Hash `a7acda70…` sedí s `manifest.json`. `summary.json → metadata.uncompressed_sha256 = dd4e00…`. | [REPORT](../../research/data_recheck_20261107/REPORT.cs.md), [manifest](../../research/data_recheck_20261107/results/manifest.json) | V1 artefakt jen čte a přísně ho váže na tento dataset. Grid neobsahuje objem ani počet obchodů za sekundu, takže se nekreslí. |
| Recheck nazývá poslední blok `test`, runner `check`. | `frozen_plan.json`, dataset JSON | V UI se vždy používá název z registrace datasetu (`check`). Názvy souborů z artefaktu se v UI nezobrazují. |
| Stávající `explorer/` čte `metadata.json` simulátorového CLI (`trader`, `data_file`, `latency`, `position_limit`). Runner zapisuje jiný `metadata.json` (`account_mode`, `segment`, `environment`). | `explorer/components/topbar.py` | Explorer na logy runneru nejspíš spadne na `KeyError`. Jde o odvození z kódu, nespouštěno. V1 na explorer neodkazuje. Úprava je mimo rozsah. |
| Prostředí r0 běhů má pydantic 2.14.1, primární `.venv` dnes pydantic 2.14.3. | `request.json`, `.venv` | Kdyby každý rozdíl balíku znamenal nesrovnatelnost, baseline by zastarala kvůli patch verzi. Proto pravidla v §5 rozlišují tvrdé a měkké rozdíly. |

## 2. Informační architektura

```text
┌ Hlavička: Qminers výzkum · [Experimenty] [Trh] ·················· Načíst znovu ┐
├ Kontextový řádek (sdílený, jeden řádek textu, ne karty) ──────────────────────┤
│ Dataset replacement-tape-20261107 · dd4e00e2… · 2 000 000 eventů ·             │
│ původ neznámý, celé prozkoumané ⓘ                                              │
│ Split [Train][Validation][Check][Test 🔒]   Baseline 113303…7254ee (train) ✎   │
│ Řez  ▕██████████▏▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔▔ 0:00,0 – 47:55,0  [Celý split] [Vymazat]       │
└────────────────────────────────────────────────────────────────────────────────┘
```

- **Globální stav** (vždy v URL, přežije reload): `tab`, `dataset`, `split`, `baseline`, `run`, `t0_us`, `t1_us`, `overlay`. Například `?tab=trh&split=validation&baseline=…&run=…&t0_us=…&t1_us=…`. Neplatný nebo neznámý parametr se zahodí a zobrazí se upozornění. Žádná hodnota se nedoplňuje odhadem.
- **Dataset** se vybírá ze `experiments/datasets/*.json`. Při jednom datasetu je výběr jen text. ⓘ otevře popover s `provenance`, oběma hashi, hranicemi splitů v µs i čase pásky a vlastností `initial_exposure`.
- **Split** je povinný přepínač. Volba „vše“ v tabulce neexistuje.
- **Baseline** je jedno run ID. Výchozí stav je „Baseline nevybrána“. Lze ji zadat i spouštěcím argumentem `--baseline <run-id>`.
- **Řez** je časový interval `[t0, t1)` v absolutních µs. Ovládá se miniaturou celé pásky s barevnými pásy splitů. V záložce Experimenty se ořízne na zvolený split a UI to oznámí textem „Řez omezen na validation“.
- **Formát času:** v textu `mm:ss,s` od nuly pásky, tooltip ukazuje i přesné µs. Čísla mají českou desetinnou čárku a mezeru jako oddělovač tisíců (Plotly `layout.separators=', '`). Jednotka PnL je `tick·lot`.

## 3. Záložka Experimenty

```text
Desktop ≥ 1200 px
┌ Vývoj hypotéz (320 px) ─┬ Validation · proti baseline 113331…b3c6 ────────────────────┐
│ ▾ r0-…-tracker-smoke    │ ⚠ 2 bez výsledku · 1 poškozený záznam · 1 nesrovnatelný      │
│   r1 „Prázdná starter…“ │                                                              │
│   └ C001  T✓ V✓ C✓      │ Běh             Hyp.  PnL    Δ base  Propad* Pen.  Příkazy/  │
│     závěr: potvrzeno    │                                                     fill ev. │
│ ▸ r1-…-imbalance (3 rev)│ ★ BASELINE C001  r1   0      —       0       0     0 / 0     │
│   r2 důvod: „…“ ← běh X │ C004 ·a91f      r2   +1 240  +1 240  3 100   0     41 / 77   │
│ ▸ …                     │ C003 ·77b2      r1   −310    −310    2 050   0     30 / 52   │
│                         │ ── Nesrovnatelné s baseline (1) ─────────────────────────────│
│ Filtr: [vše][s chybou]  │ C002 ·e0c1      r1   +90     n/a  ⓘ jiný engine               │
│                         │ ── Chyby a nedokončené (3) ──────────────────────────────────│
│ Reporty bez runneru: 0  │ C005 ·5d10  Selhalo: ValueError Source changed…              │
│                         │ C006 ·c2aa  Bez výsledku 3 h (timeout 15 min) → přerušeno?   │
│                         │ ?    ·9f01  Poškozený záznam: request.json není objekt       │
└─────────────────────────┴──────────────────────────────────────── detail běhu → (480 px)
```

**Pás problémů** je první řádek obsahu a jediný souhrn nad tabulkou. Obsahuje jen nenulové počty („2 bez výsledku · 1 poškozený záznam · 1 bez lokálních logů“). Klik na položku vyfiltruje tabulku. Počty platí pro celý dataset, ne jen pro split, aby se chyba neschovala přepnutím splitu. Když problém není, pás ukáže jen tlumený text „Všechny pokusy mají výsledek“.

**Tabulka běhů** obsahuje jen běhy zvoleného datasetu a splitu.

| Sloupec | Obsah a zdroj | Pozn. |
| --- | --- | --- |
| Běh | `candidate` + posledních 6 znaků run ID (mono). Tooltip ukazuje celé ID a `created_utc`. | Řádek baseline je připnutý nahoře a označený ★ BASELINE. |
| Hyp. | revize `rN` z `hypothesis_revision` | Klik vybere hypotézu v levém panelu. |
| PnL | `outcome.metrics.pnl` | Celé číslo, pokud je celé. Bez falešných desetinných míst. |
| Δ base | `pnl − baseline.pnl`, jen pokud je řádek srovnatelný (§5) | Znaménko `+`/`−` je vždy uvedené, barva je až druhotná. |
| Δ v řezu | `PnL(t1) − PnL(t0)` z `pnl.csv` kandidáta minus totéž u baseline | Zobrazí se jen při aktivním řezu a s logy obou běhů, jinak „—“ s důvodem. Hlavička sloupce: „Δ v řezu (sekundové vzorky)“. |
| Propad* | `drawdown_sampled` | Hvězdička vysvětluje, že jde o propad ze sekundových vzorků. Propad mezi vzorky může být větší. |
| Pen. | `breach_penalty` | Nenulová hodnota je zvýrazněná textem. |
| Příkazy / fill ev. | `fills` / `own_fill_events` | Hlavička tooltipu: „vyplněné příkazy / jednotlivé matche; nejde o nezávislé obchody“. Uzavřené cykly pozice jsou až v detailu. |
| \|poz.\| q95 | `abs_inventory_q95` | Tooltip uvádí limit ±100. |
| Závěr | poslední `note.conclusion`: potvrzeno / vyvráceno / nepřesvědčivé / komentář | Bez poznámky „—“. |

- **Skupiny jsou pevné:** Srovnatelné → Nesrovnatelné s baseline (s čipem důvodu) → Chyby a nedokončené → Nezařazené (poškozené záznamy bez čitelného splitu, zobrazené v každém splitu).
- **Řazení:** srovnatelné podle Δ sestupně, ostatní skupiny podle času vzniku sestupně. Uživatel může řadit kliknutím na hlavičku, ale jen uvnitř skupiny.
- Když baseline chybí, je zvolený jiný split nebo baseline neexistuje, sloupce Δ zmizí a místo nich se zobrazí řádek s vysvětlením a akcemi (§7). Tabulka se pak řadí podle času, žádné pořadí podle PnL.
- **Test:** chip „Test 🔒“ je neaktivní, dokud neexistuje `opening.json`. Tooltip: „Rezervovaný test se otevírá jen příkazem `experiment.py final`; dashboard ho nespouští.“ Po otevření zobrazí jediný final běh (a jeho retry) bez Δ a bez pořadí. Baseline na testu z principu neexistuje, zámek pustí jen jeden balík. U běhu je trvalá poznámka „Výsledek testu už nelze použít k výběru“.

**Vývoj hypotéz** (levý panel, na mobilu samostatný seznam):

- Strom hypotéza → revize → kandidát → běhy. Hypotéza má název podle `id` a odkaz na `experiments/<id>/README.md`, pokud existuje. Report se otevře uvnitř aplikace přes `dcc.Markdown` bez HTML.
- Revize `rN` ukazuje první 2 řádky `claim`. Revize >1 navíc `change_reason` a `based_on_runs` jako klikací run ID. Tím je vidět, které výsledky vedly ke změně.
- Kandidát nese řetězec splitů podle `parent`: `T✓ V✓ C✗`. Glyf a text odpovídají stavu: ✓ completed, ✗ selhalo, … bez výsledku, ! poškozeno. Číslo PnL se tu nezobrazuje, aby strom nesváděl ke skrytému žebříčku napříč splity.
- Klik na revizi nebo kandidáta filtruje tabulku. Aktivní filtr je vidět jako odstranitelný chip nad tabulkou.

**Detail běhu** (pravý panel 480 px, na mobilu celoobrazovkový list). Otevře se klikem na řádek nebo z URL `run=`. Sekce jdou v tomto pořadí:

1. **Výsledek jednou větou.** Například „PnL +1 240 tick·lot, baseline 0, rozdíl +1 240. 41 vyplněných příkazů v 77 matchích, bez penalizace.“ U chyby místo toho „Selhalo po 12 s: ValueError — Source changed: …“.
2. **PnL kandidát vs baseline** (graf §3.1). Bez logů se zobrazí jen věta „PnL křivka vyžaduje lokální logy“ a cesta, kde je dashboard hledal.
3. **Srovnatelnost:** tabulka pravidel z §5 se značkami ✓/✗/⚠ a hodnotami obou běhů.
4. **Metriky:** `pnl`, `cash`, `inventory`, `terminal_markout`, `breach_penalty`, `drawdown_sampled`, `fills`, `own_fill_events`, `closed_position_cycles`, `traded_volume`, kvantily |pozice| a `pnl_se`. Ke každé metrice patří definice v jedné větě. `pnl_se` je označené „orientační; předpokládá nezávislé sekundové přírůstky“. `closed_position_cycles` je vysvětlené jako „návraty pozice přes nulu, ne nezávislé obchody“.
5. **Původ:** parent řetězec (klikací), `git.head`/`branch`, `tracked_changes` (neprázdné = ⚠ „spuštěno se změnami“), `bundle`, `account_mode`, segment a skutečný konec (`actual_end_us`, `last_market_event_us`). Rozbalitelně také `source_sha256` a prostředí.
6. **Poznámky:** chronologicky, jen ke čtení. Pod nimi je kopírovatelný příkaz `experiment.py note --run <id> …`. Text výslovně říká, že ho dashboard nespouští.
7. **Chyba:** `error.type`, `message`, `exit_code`, `runtime_seconds` a `stderr_tail` v `<pre>` jako escapovaný text se sbalením po 20 řádcích.
8. **Lokální logy:** stav ověřeno / chybí / nesedí hash / příliš velké, plus prohledané cesty.
9. **Akce** (jen navigace): „Ukázat na trhu“ (přepne na Trh, nastaví řez na segment běhu a overlay na tento běh), „Nastavit jako baseline“ a „Kopírovat run ID“.

### 3.1 Graf PnL kandidát / baseline

- Graf má dva panely se sdílenou osou x (absolutní čas pásky, rozsah segmentu, řez je zvýrazněný).
  - Horní panel (70 %): PnL kandidáta jako plná schodovitá čára (`line_shape='hv'`) a baseline jako přerušovaná šedá čára.
  - Spodní panel (30 %): rozdíl kandidát − baseline jako plocha kolem nuly.
- Rozdíl se počítá jen bod po bodu na shodných `timestamp_us`. Při neshodě razítek se rozdílový panel nevykreslí a zobrazí se hláška „časové vzorky se neshodují“. Nic se neinterpoluje.
- Poslední bod je finální PnL k poslednímu market eventu. Popisek zní: „EOF doběh příkazů po posledním eventu není v křivce, je ve finálním PnL.“
- Legenda je přímo u konců čar (Kandidát C004, Baseline C001). Tooltip ukazuje čas, obě hodnoty a rozdíl.

## 4. Záložka Trh

```text
Desktop
┌ Cena (mid, bid–ask pás) ─────────────────────────────────────┬ Řez v číslech ──────┐
│  train ░░░░░░░░░░░░░ │ validation ▒▒▒▒▒▒▒ │ check ▓▓▓▓▓▓▓       │ Délka 15:00,0       │
│      ╱╲    ╱╲_╱‾╲  ▲ ▲     ▼                                    │ Mid 9 985 → 10 004  │
│ ‾‾‾╲╱  ╲__╱      ╲╱   ╲__╱‾‾  ▲ nákup běhu  ▼ prodej běhu       │ Min/max 9 966/10 022│
├ Hloubka do 20 ticků: bid ↑ / ask ↓ ────────────────────────────┤ Ø spread 1,59 tick  │
├ Spread [tick] ────────────────────────────────────────────────┤ Ø hloubka 1 936/1 931│
├ Pozice běhu C004 (±100 pásmo) — jen při vybraném běhu ───────────┤ Chybějící body: 1   │
├ PnL běhu vs baseline — jen při vybraném běhu ─────────────────┤ Běh v řezu:         │
└───────────────────────────────────────────────────────────────┴  77 matchů, Δpoz +3 ┘
Zdroj: data_recheck_20261107 · grid_1s a7acda70… ověřeno · 1 s mřížka, as-of ≤ bod ⓘ
Overlay: [žádný běh ▾]  Ukazatel: [Hloubka][Imbalance]
```

- Panely jsou svislé small multiples se sdílenou osou x a společným hover crosshairem. Zoom nebo brush v kterémkoli panelu nastaví globální řez. Dvojklik vrátí řez na „Celý split“, nebo na „Celou dostupnou pásku“, když split není vybrán.
- **Cena:** mid (`mid`) jako čára a bid/ask (`bid`, `ask`) jako jemný pás. Pozadí tvoří pásy splitů s popiskem nahoře a svislé čáry na hranicích. Chybějící mid (`nan`) se vykreslí jako mezera, nic se nedoplňuje.
- **Overlay běhu:** fills z `fills.csv` jako ▲ nákup a ▼ prodej na skutečné ceně matche. Velikost značky roste s `quantity` s ořezem. Nad 5 000 značek v řezu se zobrazí hláška „Zoomni pro zobrazení jednotlivých fillů“ a místo značek histogram počtu matchů po sekundách. Nabídka overlay obsahuje jen `completed` běhy aktuálního datasetu. Řez mimo segment běhu zobrazí text „Běh v tomto řezu neobchodoval / nebyl měřen“. Ten rozlišuje segment běhu (`request.segment`) a fakt, že v řezu nejsou fills.
- **Hloubka:** `bid_total` nad nulou a `ask_total` pod nulou jako zrcadlová plocha. Alternativa je `imbalance` (−1…1) s popisem „odvozený příznak z prvních úrovní, ne signál“. Spread je schodovitý.
- **Pozice a PnL běhu** se zobrazí jen s overlayem. Pozice je schod z kumulovaného `inventory` ve `fills.csv` s vyznačeným pásmem ±100. PnL je stejná řada jako v §3.1, baseline přerušovaně, pokud je srovnatelná.
- **Řez v číslech** je úzký textový seznam, ne karty. Hodnoty se počítají z gridu v řezu a nesou počet bodů. Obchodní objem za sekundu grid nemá, proto se nezobrazuje.

**Zámek testu a artefaktu (povinné, v1):**

- Dataset se segmentem `test` a bez `experiments/final/<dataset>/opening.json`:
  - Osa x končí na `test.start_us`. Za ní je šedý šrafovaný blok „Test zamčen“ bez dat a bez hoveru.
  - Řez ani zoom za tuto hranici nepůjde. Overlay nenabízí žádný final běh.
  - Artefakt, který obsahuje bod `≥ test.start_us`, se **celý odmítne**: „Tržní artefakt obsahuje rezervovaný test — nezobrazeno, předej týmu ke kontrole.“
- Po otevření finálu se test zobrazí s trvalým štítkem „Test otevřen <datum> pro balík <bundle…>; prozkoumán“.
- Dashboard nikdy sám nečte pásku (`data/`, `data/snapshots/`) ani nespouští výpočet artefaktu. Bez platného artefaktu zobrazí empty state (§7).

## 5. Pravidla srovnatelnosti (kandidát K vs baseline B)

Obě strany musí mít stav `completed` a projít validací §6. Kontroly běží v tomto pořadí a UI ukáže všechny výsledky, nejen první selhání.

| Pravidlo | Zdroj | Neshoda → |
| --- | --- | --- |
| Stejný dataset | `request.dataset.id` (a stejné `segments`) | Nesrovnatelné: „jiný dataset“ |
| Stejný segment | `request.segment` `{name,start_us,end_us}` | Nesrovnatelné: „jiný split/čas“ |
| Stejný účetní režim | `request.account_mode` | Nesrovnatelné: „jiné účetnictví“ |
| Stejné risk/execution nastavení | `outcome.execution_config` bez cest a logování: `public_depth`, `order_accept_delay_ms`, `max_position`, `max_potential_position`, `position_breach_penalty_per_second` | Nesrovnatelné: „jiný risk/latence“ |
| Stejný engine | `candidate.source_sha256` pro všechny `simulator/*.py` | Nesrovnatelné: „jiný engine“ + rada „baseline zaregistruj jako nového kandidáta se současným enginem“ |
| Stejný Python | `request.environment.python` | Nesrovnatelné: „jiný Python“ |
| Vědecké balíky | `numpy`, `pandas`, `scipy`, `scikit-learn`: obě verze vyplněné a různé | Nesrovnatelné |
| Vědecký balík jen na jedné straně | jedna verze `null` | ⚠ „baseline běžela bez numpy“ |
| Runner | hash `experiment.py`, `experiment_tools/*.py` | ⚠ „jiná verze runneru, stejný account_mode“ |
| Ostatní balíky, `pyproject.toml`, `uv.lock` | `environment.packages`, `source_sha256` | ⚠ seznam rozdílů |
| Čistý strom | `request.git.tracked_changes` neprázdné u K nebo B | ⚠ „spuštěno se změnami v trackovaných souborech“ |
| Test | `segment.name == 'test'` | Nesrovnatelné vždy: „na testu se nesrovnává“ |

Výsledek je „srovnatelné“, „srovnatelné s upozorněním“ (⚠ je vidět v řádku jako tichý symbol, plný text je v detailu) nebo „nesrovnatelné“. Δ se počítá jen u prvních dvou. Baseline sama sebe porovná jako srovnatelnou s Δ = 0. Pravidla jsou čistá funkce nad dvěma záznamy (§8) a tvrdé rozdíly se nedají v UI přepnout na měkké.

## 6. Kontrakt zdrojů dat a bezpečné čtení

Kontrakt platí pro všechny zdroje: jen čtení, cesty relativní ke kořeni repa (`--root`, výchozí je kořen checkoutu dashboardu), ID podle regexu `^[A-Za-z0-9][A-Za-z0-9_-]{0,100}$` a symlinky mimo povolené kořeny se odmítnou. JSON se čte jen do velikosti 5 MiB (poznámka 256 KiB) a musí to být objekt. Čísla musí být konečná. Každá chyba se zachytí **na úrovni jednoho záznamu**, nikdy neshodí celou stránku.

| Zdroj | Povinná pole | Kontrola → stav při selhání |
| --- | --- | --- |
| `experiments/datasets/<sha>.json` | celý `Dataset` | `Dataset.model_validate` a název souboru = `id` → dataset vyřazen a upozornění v kontextu |
| `experiments/hypotheses/<id>/rN.json` | `Hypothesis` | validace a souvislé revize → hypotéza ⚠ „poškozená revize“ |
| `experiments/configs/<cand>.json` | `Candidate` | validace → kandidát ⚠ |
| `experiments/runs/<run>/request.json` | `candidate`, `dataset`, `segment`, `parent`, `final`, `environment`, `account_mode`, `bundle`, `git`, `worker_command` | čitelné a `id` = název adresáře; embedded `dataset` = registrace → jinak **Poškozený záznam** |
| `…/outcome.json` | `status`; u completed `metrics` (všechny klíče z §3) a `execution_config`; u failed `error` | neexistuje → **Bez výsledku**. Pokud `now > created_utc + timeout_seconds + 60 s`, štítek „pravděpodobně přerušeno“, jinak „možná běží“. Chybí pole → **Poškozený záznam**. |
| `…/result.json`, `metadata.json` | kopie výstupu | u completed musí existovat a `result.pnl` = `metrics.pnl` → jinak Poškozený záznam |
| `…/notes/*.json` | `run`, `created_utc`, `text`, `conclusion` | špatná poznámka se přeskočí s ⚠, ostatní zůstanou |
| `experiments/final/<dataset>/opening.json` | `run`, `bundle` | existuje = test otevřen; nečitelný = test zůstane **zamčený** a zobrazí se chyba |
| Lokální logy `pnl.csv`, `fills.csv` | `timestamp_us,elapsed_s,pnl`; `timestamp_us,order_id,side,price,quantity,cash,inventory` | Hledá se v pořadí `<root>/logs/experiments/<run>/`, potom `worker_command[-1]` a nakonec volitelné `--logs-root` (opakovatelné). Soubor se přijme jen při shodě SHA-256 s `output_sha256`. Jinak „nesedí hash“ nebo „chybí“. Limit je 50 MiB na soubor, čas musí neklesat a ležet v segmentu, poslední `pnl` = `metrics.pnl` a poslední `cash`/`inventory` ve fills = metriky. |
| Tržní artefakt v1 | `results/manifest.json`, `summary.json`, `grid_1s.csv` | Platí jen při splnění všech podmínek: sha `grid_1s.csv` a `summary.json` = `manifest.output_hashes`; `summary.metadata.uncompressed_sha256` = `dataset.id`; `rows`, `first_us`, `last_us` souhlasí; sloupce `t_s,mid,bid,ask,bid_total,ask_total,spread,imbalance`; `t_s` roste; zámek testu podle §4. Jinak je stav „artefakt nepatří k datasetu“ / „artefakt změněn“ / „obsahuje test“. Artefakt se registruje v kódu jako mapování `dataset.id → adresář` s očekávaným hashem gridu. Žádné hledání podle názvu. |

- `Store.list_runs()` je pro stav běhů zdrojem pravdy. Dashboard ho importuje a sám nepřepisuje jeho logiku. Rozšířené kontroly přidává ve vlastní vrstvě nad výsledkem. Ze `Store` smí volat jen čtecí metody (`dataset`, `candidate`, `hypothesis`, `request`, `list_runs`, `history`). Metody `register_*`, `add_*`, `restore_dataset`, `publish` ani `run_candidate` nesmí volat.
- Cache je klíčovaná `(cesta, size, mtime_ns)`. Tlačítko „Načíst znovu“ znovu načte vše. Automatický polling ani file watcher v1 nemá.
- Bezpečnost: server běží na `127.0.0.1`, `debug=False` (lze zapnout přepínačem), `serve_locally=True`, bez CDN a externích fontů. Všechen text z JSON se vykresluje jako text. `dcc.Markdown` má `dangerously_allow_html=False` a jen relativní cesty uvnitř repa.

## 7. Prázdné, načítací a chybové stavy

| Situace | Co uživatel uvidí | Akce |
| --- | --- | --- |
| Žádný dataset | „V `experiments/datasets/` není registrovaný dataset.“ + odkaz na WORKFLOW §1 | — |
| Žádné běhy ve splitu | „Pro <split> zatím není žádný pokus.“ Strom hypotéz zůstává. | — |
| Baseline nevybrána | Řádek nad tabulkou: „Vyber baseline běh — Δ se bez ní nepočítá.“ | Výběr z completed běhů splitu, seřazených podle času. Nabídka nic nepředvybírá. |
| Baseline z jiného splitu | „Baseline je z train. Pro validation vyber baseline na validation.“ | Když existuje běh téhož kandidáta v `parent` řetězci baseline, nabídne se tlačítko „Použít <run> (týž zmrazený kandidát)“. Spustí se jen klikem. |
| Baseline neexistuje / není completed | „Baseline <id> nebyla nalezena / skončila chybou.“ Δ se skryje. | Změnit baseline |
| Vše nesrovnatelné | Skupina Srovnatelné ukáže „Žádný běh není srovnatelný s baseline — důvody v řádcích níže.“ | — |
| Nulové výsledky (r0) | Normální čísla `0`. Detail: „Bez obchodů; křivka PnL je konstantní 0.“ | — |
| Chybí logy | V tabulce tichý symbol „bez logů“. V detailu cesty a výchozí vysvětlení „Logy jsou ignorované Gitem; zkopíruj `logs/experiments/<run>/` z checkoutu, který běh spustil, nebo předej `--logs-root`.“ | — |
| Logy nesedí s hashem | ⚠ „Lokální logy neodpovídají záznamu — nepoužity.“ | — |
| Tržní artefakt chybí / patří jinému datasetu / změněn / obsahuje test | Prázdná plocha grafu s jednou větou podle stavu a hashem. Overlay fills se dál zobrazí bez tržního pozadí, osa x je segment běhu. | Text, že předpočet je samostatný offline krok (§9), ne akce dashboardu. |
| Načítání | Tabulka: 6 skeleton řádků. Grafy: `dcc.Loading` s textem „Ověřuji hash a načítám PnL…“. Nikdy globální spinner přes celou stránku. | — |
| Neočekávaná chyba callbacku | Inline červený rámeček panelu: „Panel se nepodařilo vykreslit: <typ>“. Ostatní panely zůstanou funkční. | Načíst znovu |

## 8. Vizuální systém

Vychází z tmavého tématu stávajícího exploreru (`explorer/assets/style.css`), aby oba nástroje působily jako jeden. Nevznikají KPI karty, hierarchii nese typografie, zarovnání a jedna akcentní barva.

| Token | Hodnota | Použití |
| --- | --- | --- |
| `--bg` / `--surface` / `--border` | `#0d1117` / `#161b22` / `#30363d` | pozadí, panely, linky tabulky |
| `--text` / `--muted` | `#e6edf3` / `#8b949e` | text, popisky a jednotky |
| `--accent` (kandidát, vybraný běh, focus) | `#58a6ff` | jediná sytá barva UI |
| baseline | `#8b949e`, přerušovaná 1,5 px | referenční čáry |
| Δ kladné / záporné | `#3fb950` / `#f0883e` (ne červená, aby se ztráta nepletla s chybou) | vždy spolu se znaménkem |
| nákup ▲ / prodej ▼ | `#3fb950` / `#f85149` | tvar kóduje stranu i bez barvy |
| pásy splitů | train `#1f6feb`, validation `#a371f7`, check `#d29922`, vše s 8 % opacity; test šedé šrafování | pozadí časových grafů |
| stav: selhalo / bez výsledku / poškozeno / nesrovnatelné | `#f85149` / `#d29922` / `#db61a2` / `--muted` | vždy text + glyf (✗ … ! ≠). Úspěch nemá badge. |

- **Typografie:** systémový sans (`system-ui, -apple-system, 'Segoe UI', sans-serif`), ID a hashe v `ui-monospace, SFMono-Regular, Menlo, monospace`. Čísla mají `font-variant-numeric: tabular-nums` a v tabulce jsou zarovnaná vpravo. Velikosti: 20 px záložky a název, 15 px nadpis sekce, 13 px tabulka a text, 12 px popisky a osy. Řez písma 400/600, nic tučnějšího.
- **Rozestupy:** škála 4/8/12/16/24/32. Řádek tabulky má výšku 32 px a padding 8×12. Mezi panely je mezera 12 px, okraj stránky 16 px. Hustota je záměrně vyšší, jde o pracovní nástroj.
- **Grafy:** Plotly `template='plotly_dark'` s průhledným pozadím jako v exploreru, mřížka jen na ose y (`#21262d`), žádné 3D ani dvojité osy y, legenda přímo u konce řady, `hovermode='x unified'`.
- **Přístupnost:** kontrast textu ≥ 4,5:1, focus ring 2 px `--accent`. Záložky, split a tabulka se ovládají klávesnicí (Tab, šipky, Enter otevře detail, Esc ho zavře). Stav nikdy nekóduje jen barva.

**Responzivita:**

- **≥ 1200 px:** třísloupcové Experimenty (strom 320 | tabulka | detail 480 jako panel). Trh: grafy + boční „Řez v číslech“ 240 px.
- **768–1199 px:** strom se sbalí do rozbalovacího filtru nad tabulkou a detail se otevře jako překryvný panel přes 60 % šířky.
- **< 768 px:**
  - Kontext je jeden řádek („Validation · baseline …42d6 · celý split“) s tlačítkem „Upravit“, které otevře list s volbami.
  - Tabulka je seznam karet řádků se třemi hodnotami (běh, Δ, stav). Detail je celoobrazovkový se šipkou zpět.
  - Trh: panely pod sebou po 240 px, „Řez v číslech“ pod grafy. Řez se nastavuje tlačítky (celý split, ¼ splitu, kolem vybraného fillu ±60 s), ne tažením. Overlay je dostupný, hustota značek je omezena stejným pravidlem.

## 9. Technologie a hranice změn

- **Stack:** použije se stávající Dash 4 + Plotly z `pyproject.toml`, žádný nový frontend stack. Data jsou malá (≤ 5 750 bodů na řadu), takže `plotly-resampler` ani pandas nejsou potřeba. Datová vrstva používá jen stdlib `json`/`csv`/`hashlib` a pydantic modely z `experiment_tools.models`, takže se testuje bez Dash.
- **Nový balík `dashboard/`, explorer se nemění:**
  - `dashboard/sources.py`: čtení a validace §6, bez Dash.
  - `dashboard/compare.py`: čistá funkce `compare(k, b) -> Comparison(level, checks[])`.
  - `dashboard/market.py`: adaptér artefaktu a zámek testu.
  - `dashboard/app.py`: layout a callbacky.
  - `dashboard/assets/style.css`: tokeny §8.
- **Spuštění:** v `pyproject.toml` přibude `[project.scripts] research-dashboard = "dashboard.app:main"` a balík se přidá do `packages.find`. Parametry: `--root`, `--logs-root` (opakovatelné), `--baseline`, `--port 8051` (8050 má explorer) a `--debug`.
- **Mimo v1** (samostatné pozdější úkoly, každý s vlastním schválením):
  1. Pole `baseline_run` v hypotéze nebo kandidátovi v runneru, aby baseline byla deklarovaná před výsledky. Jde o změnu schématu runneru.
  2. Offline builder tržního artefaktu pro nové datasety: `dashboard-market build --dataset <sha>` zapisuje do ignorovaného `data/market/<sha>/` grid + manifest s hashem vstupu a generátoru. Builder čte pásku jen do `test.start_us`, dokud test není otevřený, a spouští se výslovně, ne z UI.
  3. Explorer kompatibilní s logy runneru.
  4. Swimlane časová osa pokusů.
  5. Objem obchodů za sekundu.

## 10. Rozsah první implementace

1. `sources.py` + `compare.py` + testy (§11). Bez UI.
2. Záložka Experimenty: kontext, split, baseline z URL/CLI, pás problémů, seskupená tabulka a detail běhu (sekce 1, 3–9). Graf PnL až s logy.
3. Graf PnL kandidát/baseline s ověřením hashů logů.
4. Záložka Trh: cena / hloubka / spread z v1 artefaktu, pásy splitů, řez a overlay fills, pozice a PnL běhu, „Řez v číslech“. Zámek testu je součástí tohoto kroku, ne pozdější přílohou.
5. Responzivní CSS a stavy z §7.

## 11. Akceptační kritéria a ověření

Metoda podle `feature-verification`: **pravidlo / riziko / metoda / pozorovatelný výsledek**. Testy jsou v `tests/test_dashboard_*.py` (unittest jako `tests/test_experiments.py`). Dočasný store se staví v `tempfile` přes skutečné `Store`/`run_candidate` na mini pásce z existujících testů, nebo ručně zapsanými JSON pro poškozené případy. Spouští se `.venv/bin/python -m unittest discover -s tests -v`. Ověření UI se dělá v prohlížeči nad lokálním serverem.

| # | Pravidlo | Metoda | Pozorovatelný výsledek |
| --- | --- | --- | --- |
| A1 | Každý adresář v `runs/` je vidět | L0 příklady: completed, failed, bez outcome (čerstvý i starší než timeout), nečitelný `request.json`, `outcome` bez `metrics`, `result.pnl ≠ metrics.pnl` | Počet řádků = počet adresářů. Stavy a štítky odpovídají §6 a pás problémů má správné počty. |
| A2 | Srovnatelnost | L1 vlastnosti nad `compare` | `compare(x,x)` je srovnatelné s Δ 0. Výsledek je symetrický vůči úrovni. Změna kteréhokoli tvrdého pole (dataset, segment, account_mode, každé risk pole, hash `simulator/*`, Python, různé verze numpy) → nesrovnatelné. Změna jen měkkého pole → ⚠, nikdy nesrovnatelné. Test segment → vždy nesrovnatelné. |
| A3 | Žádný žebříček přes splity | L0 nad funkcí, která sestavuje tabulku | Pro každý vstup obsahuje tabulka jen řádky jednoho splitu. Žádná funkce nevrací pořadí přes více splitů. Bez baseline se řadí podle času. |
| A4 | Baseline je explicitní | L0 | Bez `baseline` v URL/CLI se nic nepředvybere a Δ se nezobrazí. Neexistující nebo failed baseline → vysvětlení podle §7. Návrh z parent řetězce se nepoužije bez kliknutí. |
| A5 | Lokální logy | L0 | Chybějící logy → stav „chybí“ a metriky z `outcome` zůstanou vidět. Změněný byte v `pnl.csv` → „nesedí hash“ a graf se nevykreslí. Logy přes `worker_command[-1]` se shodným hashem se přijmou. Δ v řezu = rozdíl vzorků na shodných časech. |
| A6 | Zámek testu (lock test) | L0 + stavové případy: dataset s `test` bez/s `opening.json`, nečitelný `opening.json` | Bez otevření: `market.load()` nevrátí žádný bod `≥ test.start_us`. Řez se ořízne na hranici a artefakt s bodem v testu je odmítnut celý. Čtení souborů se ověří patchnutým `open`/`Path.open`: žádné čtení `data/` ani `data/snapshots/`. Po otevření se test zobrazí se štítkem. Nečitelný zámek = zamčeno. |
| A7 | Artefakt patří datasetu | L0 | Změněný hash gridu, jiný `uncompressed_sha256`, jiné `rows`/`first_us` → odmítnuto s konkrétním důvodem. Platný v1 artefakt pro `dd4e00…` → přijat. |
| A8 | Jen čtení | L0 | Po načtení všech pohledů a callbacků nad dočasným store se nezmění žádná cesta (porovná se snapshot `(path, size, mtime_ns, sha)` celého stromu). Žádné volání `subprocess` ani zápisových metod `Store` (mock vyhodí výjimku). |
| A9 | Odolnost | L0 | Poškozený JSON, symlink ven, nekonečné číslo nebo soubor nad limitem shodí jen svůj záznam, ostatní řádky se vykreslí. |
| A10 | Poctivé popisky | L0 kontrola textu komponent | Propad je označený „sekundové vzorky“. Fills a fill eventy mají vysvětlení „nejde o nezávislé obchody“. Dataset ukazuje `provenance` a nikde se nezobrazuje původ odvozený z `sample` v názvu souboru. Poslední blok současného datasetu se jmenuje `check`. |
| A11 | UI v prohlížeči | L0 browser při 1440×900 a 390×844 | Přepnutí záložky zachová dataset, split, baseline a řez (URL i po reloadu). Klik na řádek otevře detail. „Ukázat na trhu“ nastaví řez a overlay. Klávesnice: Tab/Enter/Esc. Na mobilu se nic nevykreslí mimo viewport. |
| A12 | Skutečná data | L0 nad repem | Načtou se 3 r0 běhy jako completed s PnL 0 a 1 poznámkou „potvrzeno“. V tomto worktree se zobrazí „lokální logy chybí“, pokud není dostupná cesta z `worker_command`. Trh pro `dd4e00…` načte 5 750 bodů. |

## 12. Priority pro implementačního workera

1. Nejdřív datová vrstva a A1–A9 bez UI. Na správnosti `compare` a zámku testu stojí vše ostatní.
2. Tabulka Experimenty se skupinami a pásem problémů. Chyby se nesmí ztratit.
3. Detail běhu a PnL graf s ověřením logů.
4. Trh: artefakt, zámek, řez a overlay.
5. Až nakonec vizuální doladění a mobil.

Neměnit `experiment.py`, `experiment_tools/`, `experiments/**`, `research/**`, `strategies/**` ani `explorer/**`. Do repa nepřidávat žádné logy ani data.
