#!/usr/bin/env bash
# Publish today's forecast: seal it, update the scores, commit and push.
# A forecast that already exists is never replaced.
set -euo pipefail

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
project_root=$(CDPATH='' cd -- "$script_dir/../.." && pwd)
cd "$project_root"

if [ "$(git branch --show-current)" != "main" ]; then
    echo "Not on main" >&2
    exit 1
fi

work=$(mktemp -d "${TMPDIR:-/tmp}/powsec-forecast.XXXXXX")
trap 'rm -rf "$work"' EXIT
export UV_PROJECT_ENVIRONMENT="$work/venv" PYTHONDONTWRITEBYTECODE=1

forecast() {
    uv run --quiet --locked --no-dev --project programs/python \
        python programs/python/forecast.py "$@"
}

forecast issue > "$work/forecast.json"
day=$(sed -n 's/^  "data_through": "\([0-9-]*\)",$/\1/p' "$work/forecast.json")
target="forecasts/live/$day.json"
if [ -z "$day" ] || [ -e "$target" ]; then
    echo "No new forecast for '$day'" >&2
    exit 1
fi
mv "$work/forecast.json" "$target"
git add -- "$target"
git commit --quiet --only -m "data(forecasts): publish the forecast after $day" -- "$target"
git push --quiet origin main

# The scores follow separately, so that a failure here cannot delay a forecast.
forecast score forecasts/live > "$work/scores.json"
mv "$work/scores.json" forecasts/scores.json
git add -- forecasts/scores.json
if ! git diff --cached --quiet -- forecasts/scores.json; then
    git commit --quiet --only -m "data(forecasts): update the scores after $day" -- forecasts/scores.json
    git push --quiet origin main
fi
echo "Published $target"
