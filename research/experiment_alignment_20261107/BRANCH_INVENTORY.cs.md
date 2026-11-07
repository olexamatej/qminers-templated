# Rozsah evidence v dalších větvích

Původní main obsahoval 39 experimentových reportů; nynější main má 40 včetně nového společného auditu. Prohlédnutí metadat všech 48 lokálních větví našlo0 dalších ID. Doplnění 10 lokálně uložených remote refs odhalilo dalších 38 ID (30 playground,8 Round1), která na main nejsou. Celkem je ve sjednocení současného main a těchto refs 78 reportových ID.

Přesné vlastnící refs, commitové tipy, reportové Git blob ID a SHA256 i zdrojové blob identity jsou v [branch-inventory.json](branch-inventory.json). Jde o metadata archiv: obsahy ekonomických výsledků nebyly zobrazeny, data se neotevřela a síťový fetch neproběhl. Dostupné remote refs nemusí být aktuální.

Stávající přeměření25variant tedy nepokrývá všechny reporty uložené v dalších cached větvích. Tyto další pokusy nejsou označeny za přeměřené ani sjednocené. Podle nejnovějšího pokynu uživatele se rozsah nerozšiřoval o registrace ani běhy. Historický hindsight report je mezi těmito ID; jeho full-Round1 přístup dokládá samostatný exposure audit.

Další ID:

- `r0-20261107-114016z-order-lifecycle`
- `r0-20261107-114016z-validation-harness`
- `r0-20261107-114338z-l1-ofi`
- `r0-20261107-114338z-market-trade-flow`
- `r0-20261107-114338z-one-lot-passive`
- `r0-20261107-114338z-passive-inventory-skew`
- `r0-20261107-114338z-qi-withdrawal`
- `r0-20261107-114421z-queue-conditioned-cancel`
- `r0-20261107-114421z-queue-persistence`
- `r0-20261107-115523z-inventory-participation`
- `r0-20261107-115523z-inventory-price-skew`
- `r0-20261107-115523z-risk-ioc-valve`
- `r0-20261107-115523z-size-robustness`
- `r0-20261107-115622z-cost-gated-ioc`
- `r0-20261107-120000z-deeplob-lite`
- `r0-20261107-120000z-glft-event-ofi`
- `r0-20261107-120000z-offline-basket`
- `r0-20261107-121533z-glft-correctness-audit`
- `r0-20261107-121533z-glft-passive-comparison`
- `r0-20261107-121533z-linear-l1-alpha`
- `r0-20261107-121533z-mlofi-increment`
- `r0-20261107-121533z-qas-alpha-price`
- `r0-20261107-121533z-qas-inventory-price`
- `r0-20261107-123500z-glft-correctness-audit`
- `r0-20261107-123500z-glft-passive-comparison`
- `r0-20261107-123500z-integration-artifacts`
- `r0-20261107-123500z-linear-l1-alpha`
- `r0-20261107-123500z-mlofi-increment`
- `r0-20261107-123500z-qas-alpha-price`
- `r0-20261107-123500z-qas-inventory-price`
- `r1-20261107-121554z-pnl-bound`
- `r1-20261107-122133z-executable-hindsight`
- `r1-20261107-125300z-alpha-mm-combos`
- `r1-20261107-125300z-ridge-mid-signal`
- `r1-20261107-130600z-queue-mm`
- `r1-20261107-131000z-improve-ablation`
- `r1-20261107-131000z-maker-validation-pair`
- `r1-20261107-131000z-modify-shrink-pull`
