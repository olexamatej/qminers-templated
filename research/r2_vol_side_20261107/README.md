# VOL21 side ablation implementation

Attribution: Dominik Huml / gpt-6.1-sol / low.

Hypothesis for lead's subsequent registered WF: distinguish VOL21's restriction of new inventory risk from its restriction of reducing/flip fills. No economic conclusion or promotion here. Economic WF is scoped exclusively to R2 refit `hb25-ols-v1`; default file weights are used only for technical parity. Lead owns registration and WF; worker only prepares artifacts and bounded implementation checks.

Parent: `experiments/r2-20261107-193000z-information-first/variants/tsl0_vol21.py` in read-only lead checkout `/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first`, SHA-256 `d0dd49d0312a65dbd86162713886daa742ea68f5e288e99d962bb9221577b495`.

`VOL_SIDE=0` preserves both-side widening; `1` widens buy for inv>=0 and sell for inv<=0; `2` widens buy for inv<0 and sell for inv>0. Thus at zero both sides are increasing and neither reducing. Classification is by pre-order inventory, matching EDGE_INC/EDGE_RED; a reducing order can cross zero. Defaults of the two candidate artifacts are 1 and 2; set their class/instance flag to 0 for baseline mode. Only flag declaration and conditions around VOL_EDGE additions differ from parent (`inc.diff`, `red.diff`).

Verification L0: actual widening block extracted through AST, 60 synthetic examples across both files, all three modes, inventory -100/-1/0/1/100, and volatility at/beyond threshold. Exact source restoration verifies the bounded diff. One native replay of inc with instance VOL_SIDE=0 on R2 train F2 [1800000032,2250000024) us: PnL -8008.0, fills 647, volume 71046. All SimulationResult metrics exactly match baseline stored run `20261107T200914760734Z-bfdb92a2692a`, fold 2. Baseline snapshot, request source hash, data hash, execution config and window are checked before comparison. Config and full results are in `verification.json`. No replay of modes 1/2, no WF, validation or test.

Execution used lead `.venv/bin/python`, PYTHONPATH=lead and PYTHONDONTWRITEBYTECODE=1, native backend confirmed. Command from this worktree: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first /home/dev/.t3/worktrees/qminers-templated/research-r2-information-first/.venv/bin/python research/r2_vol_side_20261107/verify.py`.

Evidence caveat: initial post-replay full-dict assertion failed because runner adds `drawdown_sampled`, absent from SimulationResult. Actual result was recovered verbatim from that assertion's tool output into `replay-result.json`; comparison was corrected to compare every returned SimulationResult metric. Finalization used `verify.py --check-saved-result` and performed no further replay. Runner-only drawdown was not verified. Future default invocations save raw replay output before asserting. This is bounded parity evidence, not a profitability benchmark for the new modes.
