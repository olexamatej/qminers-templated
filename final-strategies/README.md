# Historical final strategies

These are byte-identical snapshots of the important historical models, preserved separately from active research. Each strategy remains a single file using only the public simulator API and standard-library mathematics. Exact source commits, paths, SHA-256 hashes and verification are in [provenance.json](provenance.json).

| Round | Preserved model | Role and lineage |
| --- | --- | --- |
| 1 | [HB5](round1/hb5.py) | Historical HB5 take-replace strategy. |
| 1 | [HB8](round1/hb8.py) | Direct HB5 upgrade. Found about twenty minutes after the Round 1 deadline, according to our team retrospective; it was too late to use in that round. |
| 2 | [Regime-switch IFJ joint6](round2/regime_ifj_joint6.py) | Final frozen iteration of the IFJ jumpk2 family, with regular-state IFJ logic and volatile-state controls. Exact submitted source SHA-256 begins `1d9c33c2`; the historical report records submission `48e3a0ce-3e9e-4fae-9919-71066459e741` at 23:09 UTC. |
| 3 | [C003](round3/c003.py) | Regime/FV candidate, retained alongside its residual extension. |
| 3 | [C003 plus prefix-fitted residual](round3/c003_prefix_residual.py) | Exact source whose header identifies this lineage; prefix-fitted R3 residual enabled with weight 0.5. |
| 4 | [OPF/two-window synthesis](round4/round4_synthesis.py) | `Round4Synthesis`, `TAKE_TH = 0.8`: OPF forecast, two-window FV, R3 residual and guarded surgical jump rides. Source is `origin/clean/round4`, not a merge into main. |

## Round 4 identity gap

The requested separate synthesis version **with an executor forecast term has not been located**. The retained synthesis has the exact description "OPF and two-window FV with guarded surgical jump rides" and SHA-256 `fcb312dc01e724f0350e6ef0fb8eeca7a41b16a3238a3f97402e0095b864090d`. Its reachable path history contains the introducing commit `45175dfe2`. It contains no separately named executor forecast term. This archive does not represent it as the missing version.

The branch's [findings](https://github.com/olexamatej/qminers-templated/blob/ca4e16b0128ff6506d5019f4e8c01a494744f460/ROUND4_FINDINGS.md) describe periodic executor observations and separate executor-ride experiments. The [statistics](https://github.com/olexamatej/qminers-templated/blob/ca4e16b0128ff6506d5019f4e8c01a494744f460/ROUND4_STATISTICS.md) document exploratory distribution reconstruction. The [Pareto selection report](https://github.com/olexamatej/qminers-templated/blob/ca4e16b0128ff6506d5019f4e8c01a494744f460/PARETO.md) identifies the preserved synthesis and its measured scope. These links pin the original reports and their supporting scripts/results to an immutable commit. The suggested main commit `9d1a14ef5ddf97b89ecc9a0dad59b9d3b8861e37` contains Round 3 forecast experiments and no Round 4 synthesis file.

## Verification and evidence limits

All six models passed AST compilation, module import and no-argument strategy construction under Python 3.13. Each exported byte sequence was read directly from its recorded Git commit. No fit, new strategy selection, full-tape replay, holdout evaluation or submission was performed for this preservation task. Historical scores remain scoped to their original reports; they are not fresh performance claims.

The Round 2 source and submission provenance are documented in `experiments/r2-20261107-211600z-regime-switch/README.md` at the recorded main commit. The `joint5` name in earlier report sections is superseded by the later round-seven `joint6` freeze and submission. Original model comments and attribution remain intact.
