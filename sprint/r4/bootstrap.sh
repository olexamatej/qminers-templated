#!/usr/bin/env bash
# Round-N day-zero bootstrap: baselines + FV refit on the new train segment, all in parallel.
# usage: sprint/r4/bootstrap.sh <roundN.csv|roundN.csv.gz> <N>
# Output: sprint/runs/r<N>-*/ and a table (PnL, train halves, penalty). Expect ~5-8 min on 14 cores.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
SRC=$1; N=$2; CSV=data/round$N.csv; TRAIN=data/round${N}_train.csv
uv run python -c "from simulator.simulator import ExchangeSimulator; assert ExchangeSimulator.__module__ == 'simulator._engine_native'" \
  || { echo 'native engine missing: uv run --extra native python build_native.py'; exit 1; }
case "$SRC" in *.gz) [ -s "$CSV" ] || gzip -dc "$SRC" > "$CSV";; *) [ "$SRC" -ef "$CSV" ] || cp "$SRC" "$CSV";; esac
read -r LAST < <(tail -n 1 "$CSV" | cut -d, -f1)
# R2/R3 convention: 60/20/20 by duration (6000 s tape -> 3600/4800). Check against the organizer statement!
TE=$(python3 -c "print(round($LAST*0.6))"); VE=$(python3 -c "print(round($LAST*0.8))"); F0=$(python3 -c "print(round($TE*0.375))")
echo "tape end ${LAST}s  train [0,$TE)  validation [$TE,$VE)  test [$VE,end)  WF fold-0 fit end ${F0}s"
[ -s "$TRAIN" ] || awk -F, -v e="$TE" 'NR==1||$1<e' "$CSV" > "$TRAIN"
echo "sha256 $(sha256sum "$CSV" | cut -c1-64)   (register: uv run python experiment.py dataset --file $SRC --splits <json> --name round-$N-public-<date> --provenance '<who/what/when>')"
# C003 is the recommended R3 candidate; C006 below is a non-promoted research comparator.
E=experiments/r3-20261108-005800z-r2regime-transfer
declare -A S=([c003]=strategies/hybrid_mm_r3_regime_fv.py [c006]=$E/strategy_C006.py [r2regime]=sprint/strats/r2regime.py
              [joint6]=sprint/strats/joint6.py [bo0036]=sprint/strats/bo0036.py [ifj]=sprint/strats/ifj.py)
run() { uv run exchange-simulator --backtest "$TRAIN" --strategy "$2" --log-dir "sprint/runs/r$N-$1" --no-logs >/dev/null 2>"sprint/runs/r$N-$1.err"; }
mkdir -p sprint/runs
for k in "${!S[@]}"; do run "$k" "${S[$k]}" & done
# FV refit on the new tape: fold-0 window (WF-honest) and full train (research refit; no submission recommendation).
for e in "$F0" "$TE"; do ( uv run python sprint/refit/fit.py "$e" "$TRAIN" "_r$N" >"sprint/refit/fit_r${N}_$e.log" 2>&1 \
  && run "c003fit$e" "sprint/refit/c003_r${N}_fit$e.py" ) & done
wait
H=$((TE/2))
printf '%-14s %10s %10s %10s %8s\n' model pnl H1 H2 penalty
for d in sprint/runs/r$N-*/; do k=$(basename "$d"); k=${k#r$N-}
  [ -s "$d/result.json" ] || { printf '%-14s FAILED (see %s.err)\n' "$k" "${d%/}"; continue; }
  read -r pnl pen < <(python3 -c "import json;r=json.load(open('$d/result.json'));print(r['pnl'],r['breach_penalty'])")
  read -r h1 h2 < <(awk -F, -v h="$H" 'NR>1{p[int($1)]=$2;l=$2} END{print p[h], l-p[h]}' "$d/pnl.csv")
  printf '%-14s %10.0f %10.0f %10.0f %8.0f\n' "$k" "$pnl" "$h1" "$h2" "$pen"
done | sort -k2 -nr
echo "Next: WF the top 2 (sprint/wf.sh pattern, new experiment via experiment.py idea), then sprint/README lanes."
