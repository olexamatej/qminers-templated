# Zakázané a nepovolené podľa dokumentácie

Zdroj: [`docs/Algo Trade Arena Getting Started.pdf`](docs/Algo%20Trade%20Arena%20Getting%20Started.pdf), najmä sekcie **04 · Submissions**, **04 · The exchange**, **04 · Limits**, **03 · First run** a **05 · Explorer**.

Tento súbor zhrňa iba pravidlá uvedené v tomto PDF. Ak existujú ďalšie oficiálne pravidlá súťaže mimo neho, nie sú tu zahrnuté.

## 1. Odovzdaný kód: odmietnutie pred spustením

Podľa sekcie **04 · Submissions → What a submission may use** sa stratégia odmietne ešte pred spustením, ak použije nasledujúce prvky.

### Zakázané moduly

- `os`
- `sys`
- `io`
- `socket`
- `subprocess`
- `threading`
- `importlib`
- `inspect`
- `gc`

**Poznámka:** PDF uvádza za `gc` znak `…`, takže naznačuje, že môžu byť zakázané aj ďalšie moduly, ktoré v dokumente nie sú explicitne pomenované.

### Zakázané funkcie a operácie

- `open`
- `eval`
- `exec`
- `getattr`
- `type`
- prístup k dunder atribútom (`__...__`)
  - **výnimka:** `__init__` je povolený
- `str.format`

### Nepovolené importy a knižnice

Povolené sú iba:

- štandardná knižnica Pythonu 3.13, s výnimkou explicitne zakázaných modulov a operácií,
- `numpy`,
- `pandas`,
- `scipy`,
- `scikit-learn`,
- `from simulator.models import …`,
- `from simulator.strategy import BaseStrategy`.

Z toho vyplýva:

- **Akýkoľvek iný import z `simulator` je zakázaný.**
- **Použitie knižnice mimo uvedeného zoznamu povolených knižníc nie je povolené.**

### Nepovolená štruktúra odovzdania

Odovzdanie musí obsahovať:

- práve jeden súbor `.py`,
- práve jednu podtriedu `BaseStrategy`,
- konštruktor bez ďalších argumentov.

Nie je teda povolené odovzdať viac súborov `.py`, viac podtried `BaseStrategy` alebo stratégiu, ktorej konštruktor vyžaduje argumenty.

## 2. Nepovolené alebo nepodporované obchodné operácie

### Nepodporované typy a hodnoty príkazov

- **Samostatný market príkaz neexistuje.** Povolené typy sú iba:
  - `OrderType.LIMIT`,
  - `OrderType.IOC`.
  - Správanie market príkazu sa získa IOC príkazom s cenou prechádzajúcou cez order book.
- Povolené strany príkazu sú iba `Side.BUY` a `Side.SELL`.
- **Ceny musia byť celé čísla v tickoch.**
- **Veľkosti musia byť celé čísla v lotoch.**
- Desatinné ceny alebo desatinné veľkosti nie sú povolené.

### Zakázané zväčšenie existujúceho príkazu

- `modify_order(order_id, new_quantity)` smie príkaz iba **zmenšiť**.
- Zväčšenie jeho množstva nie je povolené.
- Úprava zachováva pôvodné miesto príkazu vo fronte.

### Príkaz nad limit potenciálnej pozície

Pri príchode príkazu je odmietnutý (`REJECTED`), ak platí:

```text
|I + s·(R + q)| > 1000
```

kde:

- `I` = aktuálna inventúra,
- `R` = veľkosť tvojich resting príkazov na danej strane,
- `q` = veľkosť nového príkazu,
- `s = +1` pre nákup a `s = -1` pre predaj.

### Obchodovanie so sebou samým

- Vlastný nákupný príkaz sa nespáruje s vlastným predajným príkazom.
- Simulátor vlastné príkazy preskočí; self-trade teda nie je možné použiť na vytvorenie obchodu.

## 3. Technické obmedzenia backtestu a exploreru

### Vstupné dáta

- Simulátor číta iba **plain CSV**.
- Súbory `.csv.gz` nie je možné použiť priamo ako backtestovací vstup; najprv sa musia rozbaliť.

### Backtest Explorer

- Explorer potrebuje plné logy.
- Výstup spustený s `--no-logs` Explorer **nedokáže prečítať**.

## 4. Nie je zakázané, ale je penalizované

Toto nie je zákaz stratégie ani dôvod na jej automatické odmietnutie:

- držanie pozície mimo rozsah `[-100, +100]` spôsobuje pokutu **10 000 USD za sekundu**, účtovanú za presný čas strávený mimo rozsahu,
- pokuta sa odpočítava od PnL.

Treba rozlišovať:

- `|I| > 100` počas držania pozície → **penalizácia**,
- prekročenie hranice `1000` pri kontrole prichádzajúceho príkazu → **odmietnutie príkazu**.

## 5. Priprava stratégie

PDF **nezakazuje použitie externej knowledge base alebo inej dokumentácie počas researchu a prípravy stratégie**. Obmedzenia sa vzťahujú na odovzdaný kód a uvedené technické operácie; výsledný súbor musí spĺňať všetky pravidlá vyššie.
