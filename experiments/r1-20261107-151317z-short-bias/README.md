# r1-20261107-151317z-short-bias — Short-biased HB1 maker (persistent short inventory target)

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: Padias · claude-opus-5-5 · low.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

| Běh | Kandidát | Kdo / model / effort | Data / část | Stav | PnL | Vzorkovaný propad | Pokuta |
| --- | --- | --- | --- | --- | ---: | ---: | ---: |
| [20261107T151456636307Z-96e228033569](../runs/20261107T151456636307Z-96e228033569/outcome.json) | r1-20261107-151317z-short-bias-S50 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151456638800Z-fa4a6682aa9a](../runs/20261107T151456638800Z-fa4a6682aa9a/outcome.json) | r1-20261107-151317z-short-bias-S25 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151456649028Z-4ddbc9268eb3](../runs/20261107T151456649028Z-4ddbc9268eb3/outcome.json) | r1-20261107-151317z-short-bias-S75 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151456682661Z-a420a5f6016c](../runs/20261107T151456682661Z-a420a5f6016c/outcome.json) | r1-20261107-151317z-short-bias-L50 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151456883978Z-3cce197f733b](../runs/20261107T151456883978Z-3cce197f733b/outcome.json) | r1-20261107-151317z-short-bias-Z0 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151456950431Z-3386ff018296](../runs/20261107T151456950431Z-3386ff018296/outcome.json) | r1-20261107-151317z-short-bias-S50E | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151523915115Z-839f50969763](../runs/20261107T151523915115Z-839f50969763/outcome.json) | r1-20261107-151317z-short-bias-S25 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151523915115Z-ab3f8f1425cc](../runs/20261107T151523915115Z-ab3f8f1425cc/outcome.json) | r1-20261107-151317z-short-bias-S50 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151523919888Z-62ae1cee2fa6](../runs/20261107T151523919888Z-62ae1cee2fa6/outcome.json) | r1-20261107-151317z-short-bias-S75 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151523929943Z-740fba63daa3](../runs/20261107T151523929943Z-740fba63daa3/outcome.json) | r1-20261107-151317z-short-bias-L50 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151523939370Z-6167cdd4fb9c](../runs/20261107T151523939370Z-6167cdd4fb9c/outcome.json) | r1-20261107-151317z-short-bias-Z0 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151523948834Z-51b51f3eb82f](../runs/20261107T151523948834Z-51b51f3eb82f/outcome.json) | r1-20261107-151317z-short-bias-S50E | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151534329216Z-27d6fa0a05d2](../runs/20261107T151534329216Z-27d6fa0a05d2/outcome.json) | r1-20261107-151317z-short-bias-S50 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151534329218Z-6cbd9736c09f](../runs/20261107T151534329218Z-6cbd9736c09f/outcome.json) | r1-20261107-151317z-short-bias-S25 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151534329448Z-d73504c50dc5](../runs/20261107T151534329448Z-d73504c50dc5/outcome.json) | r1-20261107-151317z-short-bias-S75 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151534343612Z-8e8985aaf188](../runs/20261107T151534343612Z-8e8985aaf188/outcome.json) | r1-20261107-151317z-short-bias-L50 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151534350735Z-74eef8f10876](../runs/20261107T151534350735Z-74eef8f10876/outcome.json) | r1-20261107-151317z-short-bias-S50E | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151534360634Z-0a64e0a5c19c](../runs/20261107T151534360634Z-0a64e0a5c19c/outcome.json) | r1-20261107-151317z-short-bias-Z0 | Padias · claude-opus-5-5 · low | 362e8208 / train | Selhalo | — | — | — |
| [20261107T151614925746Z-8a4a315f00da](../runs/20261107T151614925746Z-8a4a315f00da/outcome.json) | r1-20261107-151317z-short-bias-S50v2 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 206609 | 1063 | 371.57 |
| [20261107T151614925760Z-e0490abdf1e9](../runs/20261107T151614925760Z-e0490abdf1e9/outcome.json) | r1-20261107-151317z-short-bias-S25v2 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 207662 | 1050 | 717.9 |
| [20261107T151614930693Z-0ef6b27ef4d4](../runs/20261107T151614930693Z-0ef6b27ef4d4/outcome.json) | r1-20261107-151317z-short-bias-Z0v2 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 207906 | 885 | 321.57 |
| [20261107T151614937909Z-57d4646b4876](../runs/20261107T151614937909Z-57d4646b4876/outcome.json) | r1-20261107-151317z-short-bias-S75v2 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 196118 | 1117 | 221.57 |
| [20261107T151614953521Z-da10cd5fdb40](../runs/20261107T151614953521Z-da10cd5fdb40/outcome.json) | r1-20261107-151317z-short-bias-L50v2 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 204808 | 686 | 200 |
| [20261107T151614963355Z-d81654daa9d1](../runs/20261107T151614963355Z-d81654daa9d1/outcome.json) | r1-20261107-151317z-short-bias-S50Ev2 | Padias · claude-opus-5-5 · low | 362e8208 / train | Dokončeno | 334190 | 773 | 50 |
| [20261107T151726412010Z-cc0e75436c39](../runs/20261107T151726412010Z-cc0e75436c39/outcome.json) | r1-20261107-151317z-short-bias-S50Ev2 | Padias · claude-opus-5-5 · low | 362e8208 / validation | Dokončeno | 112972 | 660 | 50 |

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

| Field | Value |
| --- | --- |
| ID / round | r1-20261107-151317z-short-bias / Round 1 |
| Member / model / reasoning effort | Padias / `claude-opus-5-5` / `low` |
| Branch | `experiments/r1-20261107-151317z-short-bias` |
| Created / updated | 2026-11-07 15:13 UTC / 2026-11-07 15:20 UTC |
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

**Rejected.** No short target beats HB1 on train; the best variant also loses on validation. Run records: `experiments/runs/` (candidates `…-short-bias-*v2`; the first `S25…S50E` candidates failed before trading because the strategy did not yet accept runner params — kept as failed records).

| Candidate | INV_TARGET | INV_SKEW | Train PnL | vs HB1 336 372 | Validation PnL |
| --- | ---: | ---: | ---: | ---: | ---: |
| S50E | −50 | 0 | 334 190 | −0.6 % | 112 972 (−1.6 % vs 114 846) |
| S25 | −25 | 0.01 | 207 662 | −38 % | not run |
| S50 | −50 | 0.01 | 206 609 | −39 % | not run |
| S75 | −75 | 0.01 | 196 118 | −42 % | not run |
| L50 (long control) | +50 | 0.01 | 204 808 | −39 % | not run |
| Z0 (skew-only ablation) | 0 | 0.01 | 207 906 | −38 % | not run |

Observations:
- The 0.01 tick/lot fair-value skew alone costs ~130 k on train (Z0); short vs long targets on top of it are within ~4 % of each other, so there is **no shorting edge** distinguishable from the skew geometry. Deeper short (−75) is worst: less short headroom in the ±100 band.
- Shifting only the inc/red edge reference to −50 (S50E) is close to neutral but negative on both splits.
- Interpretation: HB1 earns from spread capture with near-flat inventory; a persistent directional inventory adds variance without drift payoff on this tape. Validation was used only for the single best train variant.
- Not tried (would be a new hypothesis): conditional shorting, e.g. reduce-only short takes when the 1 s forecast is strongly negative.
