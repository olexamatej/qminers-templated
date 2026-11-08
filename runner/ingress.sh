#!/usr/bin/env bash
# Login-node transport only; evaluations stay inside the Slurm allocation.
set -euo pipefail
umask 077
cd /scratch/project/atr-26-7/xwitpe00/qminers-runner
job=${1:?Usage: ingress.sh SLURM_JOB_ID}
backend_port=${2:-8767}
node=$(squeue -h -j "$job" -o '%N')
[[ "$node" =~ ^cn[0-9]+$ ]] || { echo 'Job must be running on one CPU node' >&2; exit 1; }
ssh -N -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 \
  -L "127.0.0.1:18765:127.0.0.1:$backend_port" "$node" > forward.log 2>&1 &
forward_pid=$!
tools/cloudflared tunnel --no-autoupdate --url http://127.0.0.1:18765 --protocol http2 > tunnel.log 2>&1 &
tunnel_pid=$!
trap 'kill "$forward_pid" "$tunnel_pid" 2>/dev/null || true' EXIT
while kill -0 "$forward_pid" 2>/dev/null && kill -0 "$tunnel_pid" 2>/dev/null; do
  if state=$(timeout 10 squeue -h -j "$job" -o '%T'); then
    [[ "$state" == RUNNING || "$state" == COMPLETING ]] || exit 0
  else
    echo 'Scheduler unavailable; retaining ingress and retrying.' >&2
  fi
  sleep 30
done
exit 1
