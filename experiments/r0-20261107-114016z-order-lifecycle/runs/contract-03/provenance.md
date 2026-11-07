# Run provenance

Machine-readable provenance: [provenance.json](provenance.json).

```json
{
  "start_utc": "2026-11-07T11:46:32.022688+00:00",
  "elapsed_seconds": 0.39679822099969897,
  "exit_code": 0,
  "code_commit": "e633f89b697e88d75040bf4ae9f15a6bc6bbd895",
  "python": "3.13.18 (main, Oct 26 2026, 14:08:20) [Clang 23.1.3 ]",
  "hashes": {
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/experiments/r0-20261107-114016z-order-lifecycle/runs/contract-03/strategy.py": "ee393f116bd64799b008e4062635c669de658998e0e5a0c1df58b82a0a86e912",
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/experiments/r0-20261107-114016z-order-lifecycle/runs/contract-03/test_lifecycle.py": "9159e40bbe7fcb32cca9bafe3e54e1215bf58948f8e28e5c4e65474035951564",
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/uv.lock": "6f7803004c4c4fe5fbe354b88c4958593bb0673ebe73419aed9e2620d37d1ccc",
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/simulator/simulator.py": "c37b2262186f977df85df783b5422edf67d79d3741936c442084ca2e64e0d4c4",
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/simulator/models.py": "d66d6155376fae92285dae5d749a5c0d58b94a8f1e5dc01a37da6d0ac6974f63",
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/simulator/strategy.py": "464830f41c07153143485f5796cda61b974ee2dc9dd0637f4acee1f8e64083f5",
    "/home/metju/qminers-templated/docs/deep-research-report.md": "05c4984c6deb57c271a8c48296678b2063cb7a6533d9fd33962ef9ad28e13ca5",
    "/home/metju/qminers-templated/docs/gemini-strat.md": "d60ec3080c10aed3658eec71225187c93a65f90eaa7a853183ff70edb705db56"
  },
  "data": "Synthetic tapes embedded verbatim with SHA-256 in traces.json. No economic data or holdout.",
  "config": "5ms / 20 ticks / 100 free / 1000 acceptance / 10000 penalty per second; H=90, except rejection-only H=1100 probe.",
  "baseline": "Explicit expected states and engine inventory/cash on the same tape; economic baseline not applicable.",
  "metadata": "Direct API suite: traces.json contains the original SimulationResult model dumps and explicit config. No CLI metadata.json is generated."
}
```

For direct API suites, original per-scenario SimulationResult dumps, tapes and explicit configs are in `traces.json`; CLI smoke runs retain original `result.json` and `metadata.json`. No economic validation is implied.
