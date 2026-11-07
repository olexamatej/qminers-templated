# Strategie pro další kolo

Aktivní modely určuje [active.json](active.json). Pět samostatných souborů je přímo v tomto adresáři; `template_strategy.py` je technický základ pro nový experiment. Kód kandidátů patří do jejich experimentu. Do tohoto adresáře patří až vybraná reference se zdrojem a hashem v registru.

Staré modely jsou v [archivu Round 1](archive/round1/README.md). Jejich kód se při přesunu nezměnil. Původní experimenty, run records a source snapshoty zůstávají na původních místech.

Začni [key findings](../experiments/KEY_FINDINGS.cs.md), [společnými baseline výsledky](../experiments/r1-20261107-175800z-walk-forward-baselines/RESULTS.cs.md) a [výchozí evaluací](../experiments/WALK_FORWARD.cs.md).

[Round 2 PnL maximizer](hybrid_mm_r2_pnlmax.py): highest aggregate PnL among 47 train expanding-WF settings, 107900 vs 97133 baseline. [Evidence and selection limits](../experiments/r2-20261107-210000z-pnl-max/README.md). Public-data overfitting accepted; private performance unmeasured.

[Round 2 hindsight IOC oracle](round2_hindsight_ioc.py): 1,502,597.57 net PnL on the exact full public tape, ending flat. Only IOC trades; future knowledge embedded as a callback-index schedule. [Evidence and limits](../experiments/r2-20261107-212100z-oracle-impact/README.md). This is a tape-specific oracle reference.
