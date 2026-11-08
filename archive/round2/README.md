# Round 2 archive

Round 2 experiments, research folders, runner records, configs, hypotheses and experiment-local tests that nothing live still uses. Every path keeps its original layout under `archive/round2/`, and [manifest.json](manifest.json) lists what moved and which Round 2 units stayed in place (and why).

Searches skip this folder through the repo `.ignore`; `python experiment.py catalog` still recognises the archived reports but leaves them out of the live index.

Restore everything (moves files back and repoints doc links):

```sh
python -m tools.archive_round restore
```

Links inside archived files that point outside the archive are not rewritten, so they resolve only after a restore.
