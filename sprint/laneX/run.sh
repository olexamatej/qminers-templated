#!/usr/bin/env bash
# usage: sprint/laneX/run.sh <name> [ATTR=value ...]  -> sprint/laneX/<name>.py, sprint/runs/laneX-<name>/
set -e
N=$1; shift
TRAIN=${TRAIN:-/private/tmp/claude-501/-Users-Matyas-Krejza-Documents-hackathons-qminers-templated/b1505bb6-35ae-4d77-9756-9d95d2dd3ad0/scratchpad/train.csv}
uv run python sprint/laneX/variant.py sprint/laneX/$N.py "$@"
uv run exchange-simulator --strategy sprint/laneX/$N.py --backtest $TRAIN --log-dir sprint/runs/laneX-$N --no-logs > sprint/runs/laneX-$N.out 2>&1
grep -E '^pnl=|breach' sprint/runs/laneX-$N.out | tr '\n' ' '; echo " $N"
