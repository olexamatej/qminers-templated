#!/bin/sh
# Sequential CV batches from the main checkout (data/ and the native build live there).
# Usage: sh batch.sh 'TAG|PARAMS_JSON|GRID_JSON' ...
MAIN=/Users/Matyas.Krejza/Documents/hackathons/qminers-templated
CV="$(cd "$(dirname "$0")" && pwd)/cv.py"
cd "$MAIN" || exit 1
for spec in "$@"; do
  tag=$(printf '%s' "$spec" | cut -d'|' -f1)
  params=$(printf '%s' "$spec" | cut -d'|' -f2)
  grid=$(printf '%s' "$spec" | cut -d'|' -f3)
  uv run python "$CV" --tag "$tag" --params "${params:-{\}}" --grid "${grid:-{\}}" --workers 3 2>&1
done
