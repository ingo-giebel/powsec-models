#!/usr/bin/env bash
# Full validation lane of PoW Security Models (SD-07). Paths are resolved
# relative to this script, so the lane works in every checkout.
set -euo pipefail

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
project_root=$(CDPATH='' cd -- "$script_dir/../.." && pwd)

step() {
    printf '==> %s\n' "$1"
}

summary_path="${PROJECT_SCAFFOLDER_FULL_SUMMARY:-$project_root/scratch/full-summary.json}"
head_sha=$(git -C "$project_root" rev-parse --verify HEAD 2>/dev/null || printf 'unknown')
test_tmp=""
candidate="$summary_path.run.$$"

mkdir -p "$(dirname "$summary_path")"
# Invalidate immediately, including runs interrupted before temporary storage is available.
printf '{"schema_version":1,"lane":"full","status":"incomplete","reviewed_head":"%s","error_detail":"lane did not finish"}\n' "$head_sha" > "$candidate"
mv -f "$candidate" "$summary_path"
finish_full() {
    rc=$?
    trap - EXIT
    if [ -n "$test_tmp" ] && ! rm -rf "$test_tmp"; then
        rm -f "$candidate"
        exit 1
    fi
    if [ "$rc" -eq 0 ] || [ "${completed_failure:-0}" -eq 1 ]; then
        mv -f "$candidate" "$summary_path" || exit 1
    else
        rm -f "$candidate"
    fi
    exit "$rc"
}
trap finish_full EXIT
tmp_base="${TMPDIR:-/tmp}"
if git -C "$tmp_base" rev-parse --is-inside-work-tree > /dev/null 2>&1; then
    tmp_base="/tmp"
fi
test_tmp=$(mktemp -d "$tmp_base/scaffolder-lane.XXXXXX")
export TMPDIR="$test_tmp"
export GIT_CEILING_DIRECTORIES="${GIT_CEILING_DIRECTORIES:+$GIT_CEILING_DIRECTORIES:}$test_tmp"
"$script_dir/check-fast.sh"

# The manifest may set coverage_threshold; 70 percent applies otherwise.
threshold=$(sed -n 's/^ *"coverage_threshold": *\([0-9][0-9]*\).*/\1/p' "$project_root/project-manifest.json")
threshold=${threshold:-70}

step "Python figure checks"
(
    cd "$project_root/programs/python"
    export UV_PROJECT_ENVIRONMENT="$test_tmp/figures-venv" MPLCONFIGDIR="$test_tmp/mpl"
    export PYTHONDONTWRITEBYTECODE=1 RUFF_CACHE_DIR="$test_tmp/ruff"
    export COVERAGE_FILE="$test_tmp/.coverage"
    uv run --locked pytest --cov=figures --cov=forecast --cov=figures_coupled_nn --cov=trade_signal --cov-fail-under="$threshold"
    osv-scanner scan source --licenses=Apache-2.0,BSD-2-Clause,BSD-3-Clause,BSL-1.0,ISC,MIT,MIT-0,MPL-2.0,Unicode-3.0,Zlib --lockfile=uv.lock
)

step "Supplementary catalog deterministic verification"
(
    export UV_CACHE_DIR="$test_tmp/uv-cache" PYTHONDONTWRITEBYTECODE=1
    uv venv --python 3.14.11 "$test_tmp/supp-venv"
    uv pip install --python "$test_tmp/supp-venv/bin/python" --require-hashes -r "$project_root/supplementary/requirements.lock"
    "$test_tmp/supp-venv/bin/python" -B "$project_root/supplementary/build_supplementary.py" --verify
)

step "Rust supply chain and coverage"
(
    rust_root="$project_root/programs/rust"
    cd "$rust_root"
    pinned=$(sed -n 's/^channel = "\(.*\)"$/\1/p' "$rust_root/rust-toolchain.toml")
    actual=$(rustc --version 2> /dev/null | cut -d ' ' -f 2 || true)
    if [ "$actual" != "$pinned" ] && command -v rustup > /dev/null 2>&1; then
        if rustup_rustc=$(rustup which --toolchain "$pinned" rustc 2> /dev/null); then
            PATH="$(dirname "$rustup_rustc"):$PATH"
            export PATH
        fi
    fi
    meta_json=$(cargo metadata --no-deps --format-version 1)
    workspace_members=$(printf '%s' "$meta_json" | python3 -c 'import json, sys; print(len(json.load(sys.stdin)["workspace_members"]))')
    if [ "$workspace_members" -eq 0 ]; then
        # The preceding Fast lane checked every source package against workspace membership.
        printf 'No Rust workspace members declared yet (members = []); no package manifest exists below programs/rust; skipping cargo deny and llvm-cov gates.\n'
    else
        cargo deny check
        sysroot=$(rustc --print sysroot)
        host=$(rustc -vV | sed -n 's/^host: //p')
        if [ -z "${LLVM_COV:-}" ] && [ ! -x "$sysroot/lib/rustlib/$host/bin/llvm-cov" ] && command -v brew > /dev/null 2>&1; then
            major=$(rustc -vV | sed -n 's/^LLVM version: \([0-9][0-9]*\).*/\1/p')
            prefix=$(brew --prefix "llvm@$major" 2> /dev/null || true)
            if [ -n "$prefix" ] && [ -x "$prefix/bin/llvm-cov" ]; then
                export LLVM_COV="$prefix/bin/llvm-cov" LLVM_PROFDATA="$prefix/bin/llvm-profdata"
            fi
        fi
        cargo llvm-cov --locked --summary-only --fail-under-lines "$threshold"
    fi
)

printf '{"schema_version":1,"lane":"full","status":"passed","reviewed_head":"%s"}\n' "$head_sha" > "$candidate"
step "check-full passed"
