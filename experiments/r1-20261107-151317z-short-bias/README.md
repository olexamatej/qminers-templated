# r1-20261107-151317z-short-bias — Short-biased HB1 maker (persistent short inventory target)

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-151317z-short-bias / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `low` |
| Branch | `experiments/r1-20261107-151317z-short-bias` |
| Created / updated | 2026-11-07 15:13 UTC |
| Parent and sources | [hybrid-mm](../r1-20261107-135000z-hybrid-mm/README.md) HB1 `hybrid_mm_hb1.py` (SHA-256 `02e34839…`) |
| Baseline | HB1 runs already recorded: train 336 372, validation 114 846 (same engine/settings). `strategy.py` with `INV_TARGET=0` is byte-for-byte HB1 logic. |
| Experimental / promoted code | `strategy.py` on the experiment branch / none |

## 1. Hypothesis

Written before any measurement: **If the HB1 maker treats a negative inventory `INV_TARGET` (−25/−50/−75 lots, inside the penalty-free ±100 band) as its neutral point — reduce-side edge applied relative to the target, optional fair-value skew `INV_SKEW` around it — then PnL improves vs HB1 on both train and validation, because a persistent short earns any downward drift/negative markout of the instrument while the maker keeps its spread capture.**

- Target / horizon: no new prediction model; inventory policy only.
- Change vs parent: `INV_TARGET` (inventory reference for asymmetric edges and skew), `INV_SKEW` around it. Default `INV_TARGET=0, INV_SKEW=0` = HB1.
- Control: mirrored `INV_TARGET=+50` (long bias). If long and short both help, the gain is from the edge geometry, not shorting; if only short helps on train but not validation, it is in-sample drift.
- Success criterion: a short target beats HB1 by ≥2 % on **both** train and validation, penalty < 0.5 % of PnL, and the +50 control does not. Otherwise reject.
- Data and access: Round 1 hash `362e8208…`, locked train `[0.008661, 7200)` and validation `[7200, 9600)`; test reserve not opened. Prior full-tape access exists (see briefing), so validation is not a clean holdout.
- Caveat stated up front: drift capture on a single tape is unlikely to transfer to private data; the result is primarily a check on whether short exposure is free money here.

## 2. Mechanism

Proposed, not yet verified. `d = inv − INV_TARGET` replaces `inv` in the EDGE_INC/EDGE_RED side choice and in `fair −= INV_SKEW·d`. The ±100 band and unwind logic are unchanged, so the short target leaves only `100 − |target|` of short headroom.

## 3. Results

Pending.
