# Doplnění kampaně po TRAIN overview, 2026-11-07

Zdroj: `research/round1_overview_20261107/REPORT.cs.md` a `results-v2/`,
již na main v 7e12cd8 / 7e60980. Reuse D02; nedělat duplicitní analýzu.
S09 a overview mají odlišné warmup/masky; S09 versus OFI není párová
ablace oddělených tabulek. Výsledky nejsou nové měření koordinátora.

T18/T20/T21/T22 mají quantity1, cap20, refresh100000us, stejný engine,
fee0 a account. Každý srovnávací pár musí mít tyto hodnoty explicitně.
T21 proti T18 testuje filtr na základním makeru; neprokazuje přídavek nad T20.
Spojení strategií potřebuje nový kandidát a nový párový experiment.

Priorita: R29/R30 ze skutečného T18 ledgeru, tři předem dané 40min TRAIN
bloky, expozice, terminal sweep. Continuous příspěvky jsou rozdíly téže
PnL řady. Resetované flat-start replaye se neprezentují jako continuous účet.
Markouty musí spojit skutečné filly s tržním stavem v čase fill+h pro
h=0.1/1/5s, s missing/censoring počty a blokovou nejistotou. Grid100ms
nenahrazuje přesný event-time markout. Další volný event-stream slot má
přednost pro tuto diagnostiku. Aktuální R29/R30 task přesné markouty nedělá.

Nové IDs rezervované pro doplňkový DAG rev2 (původní uzly neměnit):

- R33: raw T21 proti touch imbalance se součtem min(quantity,14) pro každý
  jednotlivý market-owned order na touch. Práh14 je TRAIN median velikosti
  limit orderu z overview; jedna varianta, žádný sweep. Stejný risk/execution.
  Hypotéza: omezený příspěvek sníží citlivost na obří odvolatelné ordery;
  nejde o důkaz spoofingu. Před implementací/měřením registrovat report a
  tracker hypotézu. Prepare závisí na T21.prepare, evaluate i na T21.measure.
- T34: T20 plus přesný raw T21 filtr, nový kandidát proti nezměněnému T20;
  izoluje příspěvek imbalance nad skew. Před začátkem vlastní registrace.
  Prepare závisí na T20/T21.prepare, evaluate na T20.measure.
  Neodvozovat PnL součtem rodičů.
- R30M: přesné fill markouty z existujících ledgerů; nová revize evidence
  R30, ne přepis původního výsledku. Vstupy T18.measure a D02.measure,
  případně skutečné own-book logy, pokud baseline market path nestačí;
  tento rozdíl explicitně popsat. Čtyři nové fáze prepare/measure/evaluate/integrate.

Každé nové ID má čtyři fáze. Žádný nový uzel se nedispatchuje před doplněním
strojového DAGu, registrací a slot allocation. OFI porovnávat na stejné
validity/missingness masce i stejném risk/execution; S11 má párový consumer.
Validation stále zavřená, 0/12; cohort a risk/výběr zmrazit před otevřením.
Test pouze jeden frozen final v kanonickém checkoutu; žádné submission.
