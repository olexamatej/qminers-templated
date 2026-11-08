#!/bin/bash
# usage: run_one.sh <variant_py> <fold> <outdir>; runs refit replay with logs, keeps book/fills/trades/summary
L=/home/dev/.t3/worktrees/qminers-templated/research-r2-information-first
O=$(dirname "$0")
cd $L && PYTHONPATH=$L PYTHONDONTWRITEBYTECODE=1 $L/.venv/bin/python $O/replay_logs_refit.py "$1" "$2" "$3" > "$3.stdout" 2>&1
rc=$?; rm -f "$3/events.csv" "$3/book_deltas.csv" "$3/run.jsonl"; echo "$3 rc=$rc $(tail -1 $3.stdout)"
