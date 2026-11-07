# Adaptive wave 2 — registered before measurement

Dominik Huml / gpt-6-astra / high. Uses 24 of 120 preregistered adaptive evaluations.

First 72 variants completed. Best aggregate 172826 (+1144, 3/5 paired wins), gain1/tau60/separate; best 4-win configuration 172231 (+549), gain.5/tau60/pooled. Neither meets the original 2% gate. Fast tau2 variants lose; multiple large clamp settings have identical outcomes, so do not expand those redundant axes.

Hypothesis: slower adaptation avoids noise while retaining regime-specific correction; a smaller correction cap may retain useful signal without overreaction. Freeze 18 variants gain(.5,1,1.5) × tau(30,120,300) × pooled/separate at clamp.25, plus 6 tau60/separate variants gain(.5,1,1.5) × clamp(.05,.1). Exact params: research/ifj_astra_20261107/B_wave2.json.

Same exact IFJ baseline, fixed source coefficients, train-only five reset folds, identical qualification gates. Full-tape remains unavailable; user deferred full-mode implementation. No other mechanism or fit change. All attempts count, including outcomes equal to an earlier policy.

Results: pending at registration.
