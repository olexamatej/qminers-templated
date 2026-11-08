#!/usr/bin/env bash
# usage: sprint/laneK/run.sh <name> [ATTR=value ...]  -> sprint/laneK/<name>.py, sprint/runs/laneK-<name>/
set -e
N=$1; shift
uv run python sprint/laneK/variant.py sprint/laneK/$N.py "$@"
uv run exchange-simulator --strategy sprint/laneK/$N.py --backtest $TRAIN --log-dir sprint/runs/laneK-$N --no-logs > sprint/runs/laneK-$N.out 2>&1
grep -E '^pnl=|breach' sprint/runs/laneK-$N.out | tr '\n' ' '; echo " $N"
