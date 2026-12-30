#!/usr/bin/env bash
# Publish a fully validated live snapshot without staging anything in this checkout.
set -euo pipefail
PATH="$PATH:/opt/homebrew/bin:/usr/local/bin"
script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
root=$(CDPATH='' cd -- "$script_dir/../.." && pwd)
if [ "$#" -ne 0 ] && { [ "$#" -ne 2 ] || [ "$1" != --live-dir ]; }; then
    echo 'Usage: publish-live-line.sh [--live-dir DIR]' >&2
    exit 2
fi

git -C "$root" fetch --quiet origin main
work=$(mktemp -d "${TMPDIR:-/tmp}/powsec-live.XXXXXX")
tree="$work/tree"
trap '
    if [ -e "$tree/.git" ]; then
        git -C "$root" worktree remove --force "$tree"
    fi
    rmdir "$work"
' EXIT
git -C "$root" worktree add --quiet --detach "$tree" origin/main
record=research/strategy-live
python3.14 -B "$tree/programs/python/publish_live_line.py" "$@" --target-dir "$tree/$record"
git -C "$tree" add -- "$record/log.jsonl" "$record/receipts.jsonl"
if git -C "$tree" diff --cached --quiet; then
    echo 'No new live lines'
    exit 0
fi
git -C "$tree" commit --quiet -m 'data(research): publish live decisions and receipts'
for attempt in 1 2 3; do
    if git -C "$tree" push --quiet origin HEAD:refs/heads/main; then
        echo 'Published live decisions and receipts'
        exit 0
    fi
    if [ "$attempt" -eq 3 ]; then
        break
    fi
    git -C "$tree" fetch --quiet origin main
    # Never merge concurrent edits to the record. A fresh run must validate them.
    if ! git -C "$tree" diff --quiet HEAD^ origin/main -- "$record/log.jsonl" "$record/receipts.jsonl"; then
        echo 'Published live record changed; retry with a fresh snapshot' >&2
        exit 1
    fi
    git -C "$tree" rebase --quiet origin/main
done
echo 'Cannot push live decisions and receipts' >&2
exit 1
