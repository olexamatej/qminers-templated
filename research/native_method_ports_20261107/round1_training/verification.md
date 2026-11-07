# Verification after Round 1 refit

Attribution: olexamatej / gpt-6.1-sol / medium.

- `.venv/bin/python -m unittest tests.test_native_method_ports tests.test_deeplob_lite tests.test_experiment_catalog -q`: 31 tests, OK, one optional Torch test skipped in the standard inference environment.
- `/home/metju/.cache/uv/environments-v2/2797fca834c0b590/f2a7a7957ff2e29d/bin/python -m unittest tests.test_deeplob_lite -q`: 11 tests OK, including Torch 2.9.1+cpu export parity; original output in `torch-test.log`.
- `experiment.py catalog --check`: no stale views after regeneration.
- `git diff --check`: clean.
- Root GLFT, DeepLOB and basket files are byte-identical to their final candidate snapshots; every completed runner outcome confirms native backend.
- All six policy replays pass runner `compare` against the matched no-trade split. Exact position extrema derive from their complete own-fill ledgers and are recorded in immutable notes.

An intermediate catalog test correctly detected stale generated views while new runner records were being added. After regeneration the final check passed. Initial risk-probe implementation referred to `penalty`; corrected to the simulator's `breach_penalty` before the test passed. No PnL-based parameter tuning was performed.
