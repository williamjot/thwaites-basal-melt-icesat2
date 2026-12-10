#!/usr/bin/env bash
# Renders every figure into results/figures. Run from the repository root: bash figures/run_all.sh
set -uo pipefail
RS="${RSCRIPT:-Rscript}"
mkdir -p results/logs
fail=0
for f in figures/basal_melt/*.R; do
  n=$(basename "$f" .R)
  if "$RS" "$f" > "results/logs/fig_$n.log" 2>&1; then echo "ok    $f"; else echo "FAIL  $f (results/logs/fig_$n.log)"; fail=1; fi
done
exit $fail
