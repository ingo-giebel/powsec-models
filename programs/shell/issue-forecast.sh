#!/usr/bin/env bash
# Publish today's forecast: seal it, commit and push. Then update the scores.
# A forecast that already exists is never replaced.
#
# Everything runs in a temporary worktree of the published main branch. Unfinished
# work in this checkout can therefore neither change nor block a forecast, and
# commits that have not been pushed stay unpublished.
set -euo pipefail

require_window=yes
deadline=
while [ "$#" -gt 0 ]; do
    case "$1" in
        --allow-outside-scoring-window) require_window=no ;;
        --scoring-deadline-seconds)
            deadline=${2:?Missing --scoring-deadline-seconds value}
            shift ;;
        *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
    shift
done
set --
if [ "$require_window" = yes ]; then
    set -- --require-scoring-window
fi
if [ -n "$deadline" ]; then
    set -- "$@" --scoring-deadline-seconds "$deadline"
fi

# Schedulers often start with a short search path.
PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
project_root=$(CDPATH='' cd -- "$script_dir/../.." && pwd)
work=$(mktemp -d "${TMPDIR:-/tmp}/powsec-forecast.XXXXXX")
export UV_PROJECT_ENVIRONMENT="$work/venv" PYTHONDONTWRITEBYTECODE=1

finish() {
    cd "$project_root"
    rm -rf "$work"
    git worktree prune
    # Show the new forecast in this checkout, unless local work stands in the way.
    if [ "$(git branch --show-current)" != "main" ] ||
        ! git merge --quiet --ff-only origin/main > /dev/null 2>&1; then
        echo "This checkout was not brought up to date" >&2
    fi
}
trap finish EXIT

forecast() {
    uv run --quiet --locked --no-dev --project programs/python \
        python programs/python/forecast.py "$@"
}

# Commit one file and push it. If main has moved, put the commit on top and retry.
publish() {
    git add -- "$1"
    if git diff --cached --quiet; then
        return
    fi
    git commit --quiet -m "$2" -m "Program: commit $program"
    for _ in 1 2 3; do
        if git push --quiet origin HEAD:refs/heads/main; then
            return
        fi
        sleep "${RETRY_SECONDS:-10}"
        git fetch --quiet origin main || continue
        git rebase --quiet origin/main || return 1
    done
    echo "Cannot push $1" >&2
    return 1
}

git -C "$project_root" fetch --quiet origin main
git -C "$project_root" worktree add --quiet --detach "$work/tree" origin/main
cd "$work/tree"
program=$(git rev-parse --short=12 HEAD)

forecast issue "$@" > "$work/forecast.json"
day=$(sed -n 's/^  "data_through": "\([0-9-]*\)",$/\1/p' "$work/forecast.json")
target="forecasts/live/$day.json"
if [ -z "$day" ] || [ -e "$target" ]; then
    echo "No new forecast for '$day'" >&2
    exit 1
fi
mv "$work/forecast.json" "$target"
publish "$target" "data(forecasts): publish the forecast after $day"
echo "Published $target"

# The scores follow separately, so that a failure here cannot delay a forecast.
forecast score forecasts/live > "$work/scores.json"
mv "$work/scores.json" forecasts/scores.json
publish forecasts/scores.json "data(forecasts): update the scores after $day"
