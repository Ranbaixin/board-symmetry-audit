#!/usr/bin/env bash
# Run with bash replay.sh SOURCE_DIRECTORY NEW_PRIVATE_DIRECTORY
# Optional SDK_PYTHON points to a Python executable with the listed packages.
set -eu -o pipefail
umask 077
if [ "$#" -ne 2 ]; then
    echo "Use bash replay.sh SOURCE_DIRECTORY NEW_PRIVATE_DIRECTORY" >&2
    exit 2
fi
here="$(cd "$(dirname "$0")" && pwd)"
src="$(cd "$1" && pwd)"
mkdir "$2"
base="$(cd "$2" && pwd)"
export HOME="$base/profile" XDG_CONFIG_HOME="$base/profile/config"
export TMPDIR="$base/tmp" XDG_CACHE_HOME="$base/cache" XDG_DATA_HOME="$base/profile/share"
mkdir -p "$HOME" "$XDG_CONFIG_HOME" "$TMPDIR" "$XDG_CACHE_HOME" "$XDG_DATA_HOME"
unset OPENML_APIKEY OPENML_API_KEY OPENML_CONFIG_DIRECTORY PYTHONOPTIMIZE
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1
py="${PYTHON:-python3}"
agg="$base/tables"
"$py" -B "$here/evaluate.py" "$src" "$agg"
"$py" -B "$here/capacity.py" "$src" "$agg"
"$py" -B "$here/invariance.py" "$agg"
"$py" -B "$here/whole_folds.py" "$src" "$agg"
"$py" -B "$here/whole_check.py" "$src" "$agg"
for f in population subgroups risk capacity invariance orbit_folds; do
    cmp "$agg/$f.json" "$here/aggregates/$f.json"
done
if [ -n "${SDK_PYTHON:-}" ]; then
    "$SDK_PYTHON" -B "$here/sdk.py" "$src" "$base/sdk"
    cmp "$base/sdk/checked.json" "$here/aggregates/sdk_verified.json"
    "$py" -IB "$here/recheck.py" "$src" "$agg" "$base/sdk"
else
    "$py" -IB "$here/recheck.py" "$src" "$agg"
fi
echo "Aggregate replay agrees byte for byte."

