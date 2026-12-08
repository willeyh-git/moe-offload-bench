#!/bin/bash
# Runs 13-19 — radiance engine serving Qwen4-35B-A3B (Q4 iq4r + DFlash2),
# including the q4/q6/q8 cache × 153600/256K context sweep.
#
# Prereqs:
#   * A built radiance at $RADIANCE_REPO/build/bin/radiance.
#   * Unlimited memlock for the pinned host pool — the stock 8 MiB cap makes
#     the server die at the last staging allocation. Set it up once with the
#     radiance perf scripts (radiance-perf-on.sh) or a limits.d drop-in, then
#     start in a fresh login session.
#   * The model container at the relative path in config.yml (see its comment).
#
# The operational wrapper used for the actual runs (nohup + log + /health wait)
# is radiance-start.sh in the perf scripts directory; this is the minimal form.
set -euo pipefail
RAD_REPO="${RADIANCE_REPO:-$HOME/Storage/inference/radiance}"
HERE="$(cd "$(dirname "$0")" && pwd)"
BIN="$RAD_REPO/build/bin/radiance"

[ -x "$BIN" ] || { echo "error: radiance not built: $BIN (set RADIANCE_REPO)" >&2; exit 1; }

ML=$(ulimit -l)
if [ "$ML" != "unlimited" ]; then
    echo "warning: memlock is $ML — the pinned host pool stays swappable and the load" >&2
    echo "         may die at the last staging allocation. Run radiance-perf-on.sh once," >&2
    echo "         then retry in a fresh login session." >&2
fi

cd "$RAD_REPO"   # config.yml's relative model: path resolves from here
exec "$BIN" --config "$HERE/config.yml"