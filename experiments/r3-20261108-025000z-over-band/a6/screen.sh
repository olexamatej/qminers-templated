#!/bin/sh
# usage: sh screen.sh '<params json>' [start end]
cd /Users/Matyas.Krejza/Documents/hackathons/qminers-templated
uv run python experiments/r3-20261108-025000z-over-band/local_run.py "$1" ${2:-0} ${3:-900} | tee -a experiments/r3-20261108-025000z-over-band/a6/local_results.jsonl
