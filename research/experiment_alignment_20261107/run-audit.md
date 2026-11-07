# Audit podmínek běhů

Audit všech 22 dostupných request/outcome záznamů a 25 kandidátů. Žádný final/test request nalezen nebyl; rezervovaná data nebyla čtena. Všechny běhy jsou dokončené a všechny zachycené zdroje odpovídají uloženým SHA-256.

## Co nelze spojit do jednoho žebříčku

- Dva datasety: historická náhradní páska dd4e00… a aktuální Round 1 362e82…. Historický smoke je integrační kontrola, jeho PnL není obchodní výzkum.
- Sedm striktních kohort podle stávajícího experiment.py compare. Round 1 train má čtyři kohorty, které se liší Pythonem/prostředím a/nebo zdrojem enginu.
- Ve všech 22 výsledcích je stejná sada 16 metrik a stejný účetní režim flat-cold-start-market-history-eof-drain-v1. Shodný název metriky ale nenahrazuje shodné prostředí.
- Starý runner nezaznamenával skutečný backend a nezachycoval nativní binárky/build vstupy. Snapshoty bez binárek musely běžet přes Python fallback; tvrdit z nich nativní benchmark nelze.
- Rizikové/obchodní parametry se oprávněně liší jako experimentální zásah. Engine limity zůstávají stejné, ale quantity=200/cap=100 nelze vydávat za zlepšení signálu oproti quantity=1/cap=20.

## Kohorty

| Fingerprint (SHA-256) | Dataset/split | Python | Počet běhů |
| --- | --- | --- | ---: |
| `ca7e0c2c2a0e8961f4aa44b6c24eff16188cc4ff8a95a57f4f51d7d0a8d86e78` | dd4e00e2/train | 3.13.15 | 1 |
| `f53b71c83e59507cc26415141fc3ef34abdd40e12c9f2ab0ac67d9d48d3bd896` | dd4e00e2/validation | 3.13.15 | 1 |
| `e4c7aeea19ccf46356f76c252a08c3b214cebe1e2ecb002941d47c6fbd0c5739` | dd4e00e2/check | 3.13.15 | 1 |
| `dcdf32ae84a37b61bd18420f4e7f568d143b2ca5f5988eadbd108ce15acc9e6f` | 362e8208/train | 3.13.15 | 11 |
| `3c39091afa5c4bc2215f34071f86f7ad7ba69b8bb16a8164657b87a898bbf40a` | 362e8208/train | 3.13.9 | 4 |
| `893c3695126655e72cb1e1deddfb39f228b26ae78c1edd195a5283afda75bae9` | 362e8208/train | 3.13.18 | 3 |
| `3215b4743b7e75644fb92cfa94b31eeb2aecff06f6fdb75f83ad2ed885772ac1` | 362e8208/train | 3.13.15 | 1 |

## Kandidáti a opakování

Pro sjednocení je nutné založit nové neměnné kandidáty zachovávající přesný soubor strategie, parametry a seed každého původního kandidáta; --from starý běh zachová starý engine, nikoli nový společný základ. Všech 25 konfigurací má proti aktuálnímu stromu změněný nejméně jeden zachycený zdroj; nepřepisovat registry.

| Kandidát | Původní úspěšné běhy | Doporučení |
| --- | ---: | --- |
| r0-tracker-smoke-C001 | 3 | ponechat jako historický integrační smoke |
| r1-20261107-121500z-r26-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-r27-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-r28-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-r31-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-r31-C002 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-r31-C003 | 0 | nový kandidát + první train měření; původní neměřený záznam zachovat |
| r1-20261107-121500z-t17-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-t17-C002 | 0 | nový kandidát + první train měření; původní neměřený záznam zachovat |
| r1-20261107-121500z-t18-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-t19-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-t20-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-t20-C002 | 0 | nový kandidát + první train měření; původní neměřený záznam zachovat |
| r1-20261107-121500z-t21-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-121500z-t22-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-123100z-inventory-mm-audit-C000 | 1 | nový kandidát + train opakování |
| r1-20261107-123100z-inventory-mm-audit-C001 | 1 | nový kandidát + train opakování |
| r1-20261107-123100z-inventory-mm-audit-C002 | 1 | nový kandidát + train opakování |
| r1-20261107-123100z-inventory-mm-audit-C003 | 1 | nový kandidát + train opakování |
| r1-20261107-123100z-inventory-mm-audit-C004 | 1 | nový kandidát + train opakování |
| r1-20261107-123500z-mm-capacity-C001 | 0 | nový kandidát + první train měření; původní neměřený záznam zachovat |
| r1-20261107-123500z-mm-capacity-C002 | 0 | nový kandidát + první train měření; původní neměřený záznam zachovat |
| r1-20261107-123500z-mm-capacity-C003 | 1 | nový kandidát + train opakování |
| r1-20261107-123500z-mm-capacity-C004 | 1 | nový kandidát + train opakování |
| r1-20261107-123500z-mm-capacity-C005 | 1 | nový kandidát + train opakování |

## Společný bezpečný protokol

1. Použít pouze dataset 362e8208be1eeec32ad190d097774e26448f0d5149575a8e1b1efd1db1735940, train [8661,7200000000) µs. Validation ani test neotvírat; validation má samostatný limit 12 unikátních konfigurací.
2. Zmrazit jeden aktuální zdroj enginu/runneru a jeden Python/dependency environment. Sestavit a ověřit native před registrací nových kandidátů. Zachytit nativní manifest, všechny jeho zdroje a binárky; skutečný backend vynutit a zaznamenat.
3. Zachovat účet flat/cold start, přehrání market prefixu, EOF drain; depth=20, latency=5ms, max_position=100, max_potential_position=1000, penalty=10000/s, seed z původní konfigurace.
4. Společné metriky: pnl, cash, terminal_markout, breach_penalty, inventory, abs_inventory_q50/q68/q95/q997, fills (unikátní ID), own_fill_events (matche), traded_volume, closed_position_cycles, drawdown_sampled, pnl_se a runtime. pnl_se nepoužívat jako důkaz významnosti, runtime nesrovnávat jako benchmark při souběžné zátěži.
5. Každý experiment hodnotit proti odpovídajícímu no-trade a mechanickému baseline na stejném risku; velikost a limity uvést ve sloupcích. R26/R27/R28 jsou explicitní změny refresh/quantity/cap, nečinit z nich čisté signálové srovnání.
6. Původní výsledky ponechat neměnné a označit historickou kohortu. Nové run ID a poznámky odkazují na předchůdce. Analytické/diagnostické experimenty mají vlastní label/horizon/purge metriky, nevkládat fiktivní trading PnL.

Kompletní evidence, přesné zdrojové fingerprinty, parametry a mapování běhů jsou v audit.json.
