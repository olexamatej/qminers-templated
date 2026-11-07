# Run provenance

Machine-readable provenance: [provenance.json](provenance.json).

```json
{
  "start_utc": "2026-11-07T11:46:32.803635+00:00",
  "elapsed_seconds": 0.236689451001439,
  "exit_code": 0,
  "role": "candidate",
  "matched_run": "smoke-baseline-01",
  "code_commit": "e633f89b697e88d75040bf4ae9f15a6bc6bbd895",
  "python": "3.13.18 (main, Oct 26 2026, 14:08:20) [Clang 23.1.3 ]",
  "parameters": "H=90; max active=16; passive=True; IOC=False; quantity=1",
  "settings": "CLI: 5ms / depth20 / free100 / acceptance1000 / penalty10000/s",
  "data_origin": "Hand-authored synthetic integration tape; 0\u201332000us; no split, training, tuning or economic inference.",
  "hashes": {
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/experiments/r0-20261107-114016z-order-lifecycle/runs/smoke-candidate-01/strategy.py": "ee393f116bd64799b008e4062635c669de658998e0e5a0c1df58b82a0a86e912",
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/experiments/r0-20261107-114016z-order-lifecycle/runs/smoke-candidate-01/tape.csv": "657817a81083ae97aa37da57e5d466714447cc0c2775a8b3a50e5cd862e65d7e",
    "/tmp/qminers-r0-20261107-114016z-order-lifecycle/uv.lock": "6f7803004c4c4fe5fbe354b88c4958593bb0673ebe73419aed9e2620d37d1ccc"
  }
}
```

For direct API suites, original per-scenario SimulationResult dumps, tapes and explicit configs are in `traces.json`; CLI smoke runs retain original `result.json` and `metadata.json`. No economic validation is implied.
