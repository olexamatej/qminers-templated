# Vol-regime momentum taker

<!-- experiment-catalog:begin -->
## Aktuální stav a uložené běhy

Tuto část vytváří `python experiment.py catalog --write`. Stav se sem ručně nepíše.

Kdo / model / reasoning effort: neuvedeno.

Tento pokus není řízený kampaní. Závěr a případné ruční důkazy jsou v textu reportu.

V tomto checkoutu nejsou uložené vývojové běhy runneru pro tento pokus. Analytické, technické nebo starší ruční důkazy mohou být dostupné výše nebo níže v reportu.

Tabulka zahrnuje všechny dostupné vývojové pokusy včetně chyb. Výsledky testovací rezervy nečte. Čísla z různých podmínek nejsou automaticky srovnatelná.
<!-- experiment-catalog:end -->

- Experiment ID: `r2-20261107-201000z-vol-momentum-taker`
- Branch: `experiments/r2-20261107-201000z-vol-momentum-taker`
- Status: archived (negative result — taker never beats `hybrid_mm_hb5_r2vol + EDGE2`)
- Owner: olexamatej + Pi agent (`nvidia/Qwen3.8-Flash-Next-NVFP4`)

## 1. Hypothesis and mechanism

**Hypothesis.** In the locked Round 2 train segment, high short-term volatility
regimes have momentum persistence large enough that paying spread + fees to
cross the book (aggressive IOC) is profitable, whereas in low-vol regimes the
same trades lose to spread. A volatility-gated momentum taker should therefore
beat the low-vol maker baseline in the gate-active intervals without the
adverse-selection cost in calm intervals.

**Mechanism (causal, evaluated on expanding walk-forward).**
- Vol state: causal trailing realized vol (RMS of 1 s mid changes) over `VOL_WIN` (30 s default).
- Direction: mid change over `MOM_WIN_S` (2/5/10 s) must be ≥ `ENTRY_TICKS` and be confirmed by the sign of aggressive trade flow (market-order taker-side volume from the trade feed) over the same window (`FLOW_MIN` lots).
- Entry: IOC at the touch when both conditions hold, adding toward `±POS` (`POS ≤ 100`), only while vol ≥ `VOL_ON`.
- Exit: trailing stop `TRAIL` ticks from the best exit-side touch since entry, timeout `HOLD_S`, or momentum reversal.
- No forecast model, no cross-round transfer — pure causal tape reaction.

## 2. Protocol

- Expanding walk-forward, five folds, initial train fraction 0.375 (project default), train-only.
- Remote (`strategy_r2vol.py` overlays): `qminers-remote-sweep` (per-fold refit), request `20261107T162503423945Z-e2a742243825`, official runner.
- Local crash/parity checks only (`tools/wf_sweep.py --setattr`, frozen weights): baseline `hybrid_mm_hb5_r2vol` parity 96355 local / 97133 remote; `EDGE2=1.0` 103573 remote.

## 3. Results and decision

### Standalone taker (no maker) — local, frozen weights, best 5-fold totals

| Config | Total | Note |
| --- | --- | --- |
| m10 e6 both-dir | −3 185 | shorts destroy fold 1 (crash fold) |
| long-only m10 e6 pos100 | +9 520 | |
| long-only mw5 e4 pos100 | +19 029 | plateau; mw5e4 variants 18.1–19.1k |
| + trail 2/5 | −2 112 / −350k | tight trail fatal (re-entry churn) |
| + tp 8/15, hold 90, dir −1 | −789 / +788 / −8 809 / −8 300 | all worse |

Standalone ceiling ≈ 19 k ⇒ cannot beat the 32.7 k (old) or 97.1 k (team) baselines alone ⇒ overlay required.

### Overlay on `hybrid_mm_hb5_r2vol` (team baseline) — remote, per-fold refit

Key controls: parity `TK_ON=0` → **97 133**; `EDGE2=1.0` → **103 573**;
`VG_NOTAKE` alone (suppress forecast takes while gated) → **89 978** (forecast takes under the gate are worth ≈ +13.6 k, mostly fold 1).

| Variant (all +EDGE2 unless noted) | Remote total | Fold PNLS |
| --- | --- | --- |
| taker replaces forecast takes (hold 60 s) | −1 170 … −21 821 (hold 15/60; TK_VOL 0/2.5) | fold 1 −66 k … +11 k |
| taker replaces takes, hold 45 s | 82 749 | [27083, 11347, 8972, **18580**, 16767] — only fold 3 beats edge2 |
| taker + trail 5/10 | −140 778 / −140 255 | trailing-stop re-entry churn, fatal |
| coexistent add-on (takes kept, no hold exit, best size gates) | **102 555** (r-c24) | [29510, 24868, 12121, 17586, 18470] |
| coexistent add-on (other sizes/windows) | 98 080 – 101 890 | never ≥ 103 573 |

47 taker configs + 3 controls on the official runner (`sweep/tk_stage{1..4}_remote.jsonl`).

**Decision: ARCHIVE (negative result).** The vol-gated momentum taker never
reaches the team baseline `hybrid_mm_hb5_r2vol + EDGE2=1.0` (103 573). The
gate regime is already monetized better by the calibrated forecast IOC take;
raw tape momentum under the gate adds interference (band/room competition with
takes, crash-regime bounces that mean-revert within the hold window).
Best taker config (r-c24, `TK_VOL=2.0, TK_ENTRY=6, TK_QUI=30`, no exits) is
−1 018 vs edge2 with no fold win. Default `TK_ON=0` keeps exact parity.
One reusable fact: **the gated regime's value is in forecast-driven taking**
(VG_NOTAKE control) — future taker ideas must be forecast-conditioned, not
raw-momentum. Trailing stops on 100-lot IOC positions re-enter into the same
shock and are fatal (−140 k twice).

Ran: Pi agent on `nvidia/Qwen3.8-Flash-Next-NVFP4` (reasoning effort: session default).

## 4. Artifacts

- `strategy.py` — standalone momentum taker (sweep-able constants; local-only).
- `strategy_r2vol.py` — r2vol + taker overlay behind `TK_*` switches (`TK_ON=0` = exact parity).
- `overlay.py`, `tools/*` — offline tape analysis + standalone experiments.
- `sweep/*.jsonl` — all measured configurations (local + remote, incl. failures).
