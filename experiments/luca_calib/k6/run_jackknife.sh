#!/usr/bin/env bash
# K6 jackknife (prereg v8 secondary readout): run the sealed driver on the three half-taxa draws in turn.
# Simdirs built by make_simdir.py --half-seed {11,12,13}; family lists = the 800 sampled families matched by KO.
# Caller holds compute.lock.origins. Resumable (run_k6.sh skips finished families).
set -uo pipefail
cd "$(dirname "$0")/.."
for s in 11 12 13; do
  K6_HAVE_LOCK=1 bash k6/run_k6.sh results/k6/half$s results/k6/half$s/family_list.txt results/k6/half${s}_run "${K6_BATCH:-10}" || exit 1
done
