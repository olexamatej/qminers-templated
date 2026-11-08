# JUMP lane — running log

Attribution: member Dominik Huml · lane lead claude-opus-5-5 (Opus 5.5), reasoning effort xhigh · no workers spawned.
Scratch (offline, single-process): /tmp/r4jump/scripts/*.py, data /tmp/r4jump/*.npz.

## 07:00 setup
- Market-only book replay of data/round4_public.csv (no user orders): /tmp/r4jump/scripts/replay.py -> book.npz (2,398,520 events).
- Instrumented copy hc/v/jump_diag.py = baseline + file recorder (rider triggers R, rider ends E, fills F, regime G) -> /tmp/r4jump/diag.jsonl.
  Behaviour unchanged; measured as a parity control (run 1 of 8).

## 07:03 offline anatomy (market-only book, 126 onsets = first |mid - mid(t-1s)| >= 10 after 5 s without one)
- Baseline rider condition fires 18x (300 ms cooldown). 16/18 in the jump direction at +1 s (mean +37.5 ticks); 15 are 18-60 ms
  before an onset detection; 2 wrong (2942.7 s: -114.5 at 1 s; 2358.2 s: +2 at 1 s, -13 at 5 s).
- Onset blocking (window start-0.3 s .. detect+0.05 s): busy tape (>21 callbacks/100 ms) 79, move/both-sides 29, fires right 15,
  fires wrong 1, other 2.
- Relaxing MAX_EVENTS: 40 -> 448 triggers, P(f1>=5)=0.47 vs P(f1<=-5)=0.07, mean f1 +5.9; 80 -> 1812, mean f1 +4.9.
- Lead wave A: r_ev40 FAIL d=-9,552 dpen=+6,137; r_lb200 -7,264; r_ev10 -7,125; r_mv1/r_mv3/r_sp2/r_sp4/r_slip4 ~0.

## 07:07 diag run (run 1/4 used) — parity and rider anatomy
- `FAIL jump_diag r4 d=+0 (+0.00%) t=+0.00 ... dpen=+0 dfills=+0` -> recorder copy reproduces the baseline exactly.
- Live rider: 15 triggers. 9 at inventory already d*100 (no IOC; one of these, 2942.703 s, is the wrong direction, jump -94 in 100 ms).
  5 flips with fills (200/200/200/96/103 lots at +0.5..+1.3 tick vs mid): ~gain to +5 s 1394 s +22.3k, 5011 s +7.1k, 2170 s +7.2k,
  1178 s +1.7k, 5424 s -0.5k; 2358 s (22 lots) -0.3k; 4262 s (3 lots) +0.1k. Sum +37.6k ~= measured +34k.
- Onset alignment of baseline inventory (126 onsets): start-0.1 s aligned 68 / partial 21 / WRONG 37; at detect 113/9/4; detect+1 s 80/11/35.
- Holding d*100 after detection instead of baseline path: +8.8k (300 ms), +0.02k (1 s), -17k (2 s), -130k (5 s) -> no post-onset lock.
- One-sided cancel bursts (N 1/3 ticks, W 50/100 ms, X 200..800 lots; 657..4113 clusters): mean f1 -1.2..+0.4 -> no signal.

## 07:12 deep inserts
- Visible deep inserts (10..19 ticks behind own touch, qty<1000): 126 clusters, f100ms +2.5, f1s +11.5; baseline aligned 114, partial 3, WRONG 9;
  carry upper bound for d*100 from +5 ms for 150 ms: +7.3k (12 misaligned events, top 464.983 s +2.7k).
- Hidden deep inserts (>=20 ticks, invisible): 63 inserts / 15 clusters, 15/15 followed by >=10-tick 1 s move in their direction (mean +70.2),
  lead to first 5-tick move 8.6..70.5 ms. Insert IDs strictly sequential (1,228,523 inserts) -> ID gaps observable; invisible IDs = 63 hidden
  + 2,211 non-trading IOC. Union precision P(|d1s|>=10) 0.15 vs base 0.084. Burst >=4 invisible IDs in 20 ms: 8 clusters, 8/8 >=10-tick moves,
  but no direction. Baseline aligned at 12/15 hidden clusters; residual = 2942.701 (rider fired the other way 2.3 ms later) and 3146.086 (+18).
  2 events < 5-event bar -> no run.

## 07:14 lead scope update: no oversize/RIDE_TARGET work; only deep-insert signature + missed triggers; <=3 more R4 runs; report by 08:10.
- Wave 1 trimmed to 3 runs (HC_CAP=6): jump_off (control, base hc/v/jump_base.py), jump_di10 (RIDE_DI=10), jump_imp (IMP_TH=99.0 on baseline).
  jump_imp hypothesis: our 1-tick-improved quote inside a wide spread absorbs the clamped insert -> live rider misses (464.95, 814.57, 3146.10 s)
  or fires late (2170.87 s +21 ms, 4262.65 s +28 ms); 5 events, absorbed against-jump fills at onsets 465.0 -2.9k, 814.6 -1.0k, 2170.9 -7.2k,
  4262.7 -0.7k, 3146.1 -0.04k. Counter-evidence: improved (kind +1) fills at spread>=2 over the whole tape: 54 events, 1 s markout -9.6k but
  5 s markout +18.6k.
- Missed-trigger table (126 onsets, window start-0.3 s..detect+0.05 s; gain = upper bound d*100 for 150 ms from precursor vs baseline path):
  busy tape 79 (aligned 62, partial 6, WRONG 11; +3.3k), spread2/move1 25 (14/4/7; +0.8k), live fired right 12, closure not one-sided 5,
  market-only fires but live did not 3 (+5.7k), live fired WRONG 1 (2942.7 s, +18.8k), no closure 1.

## 07:21-07:32 wave 1 results (runs 2-4 of budget)
FAIL jump_di10                          r4 d=   -32,498 (-2.96%) t=-1.27 h1=-8,085 h2=-24,413 segs+=2/5 top=None dpen=+0 dfills=+4 cpu=202s x1.47 {'RIDE_DI': '10'}
FAIL jump_off                           r4 d=        +0 (+0.00%) t=+0.00 h1=+0 h2=+0 segs+=0/5 top=None dpen=+0 dfills=+0 cpu=143s x1.04 {}
FAIL jump_imp                           r4 d=   -34,258 (-3.12%) t=-1.60 h1=-20,050 h2=-14,208 segs+=1/5 top=None dpen=+0 dfills=-113 cpu=173s x1.26 {'IMP_TH': '99.0'}
- jump_di10 loss is concentrated: 5246 s -22.1k (DI at 5242.948 flipped +100 -> -100, up-jump at 5245.9 hit us short), 1544 s -8.7k;
  rest -1.7k. Offline 150 ms window missed the multi-second exposure. Dead; not widened.
- jump_imp: PnL 1,061,985.72 equals the no-rider core PnL to the cent although fills differ (7,080 vs 7,191). Unexplained; not investigated.

## 07:25 lead: round-B base = strategies/ctfv_jump_rider_t1000.py (sha fe9c37a1, R4 1,228,398.69). Fix only if >=5-event evidence.
- hc/v/jumpB_base.py = B + RIDE_OWNFILL (False = exact B): rider trigger sees the touch a market taker would have made had it not
  traded against our inside-spread quote. Made hc/v/jumpB_off.py, hc/v/jumpB_on.py (RIDE_OWNFILL=True). Parity run jumpB_off vs
  --ref ctfv_jump_rider_t1000 (run 5).
- Offline (/tmp/r4jump/scripts/ownfill2.py, baseline diag fills on market-only book): own inside-spread maker-fill events where the
  taker was a market insert: 22 clamp-type (limit that rests in the market-only book) vs 139 IOC. Strategy cannot see the taker type.
  * ideal filter (clamp only, not implementable): +3 triggers, 3/3 right (464.949 +20, 814.571 +45, 4262.646 +20.5 ticks at 1 s).
  * implementable filter (taker fully absorbed by our quote) = jumpB_on: +39 triggers vs no fix: 9 right (+343.5 ticks sum), 5 wrong
    (-132: 1177.502, 3145.677, 3836.024, 4469.879, 4714.174 -62), 25 flat. Decisive precision 9/14 vs base rider 16/18.
  * protect-only alternative (no inside improvement for a short window after the first absorption): a follow-up clamp would rest and
    restore the rider earlier in 3 events (464.95 +9.9 ms, 814.57 +9.2 ms, 2170.87 +15.5 ms); 4262.65 follow-up at +27.8 ms = live
    timing; 3146.10 none. 3 events < 5 -> not built.
- Verdict: no mechanism with clean >=5-event evidence. jumpB_on exists but is NOT recommended for round B (mixed precision; with
  RIDE_TARGET 1000 the 5 wrong-way triggers are expensive).
- 07:36 parity run jumpB_off cancelled before it got a slot (slots held by design-thread reservations and lead B_* runs);
  not needed since jumpB_on is not recommended. R4 runs used by this lane: 4 (jump_diag, jump_off, jump_di10, jump_imp).
