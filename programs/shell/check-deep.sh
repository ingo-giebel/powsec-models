#!/usr/bin/env bash
# Deep validation lane of PoW Security Models (SD-07, TST-028): runs check-full
# (unless --skip-check-full is explicitly used in --scope mode) and executes
# cargo-mutants inside an isolated copy with unset CARGO_TARGET_DIR,
# parent-aligned .mutants-tmp, and isolated test TMPDIR.
#
# Modes:
#   (no args)                      Default to --changed-since <previous_release_tag>
#   --changed-since <git_ref>      Diff-scoped mutation run against ancestor <git_ref>
#   --scope <scope_id>             Run one scope from configuration/mutation-policy.json
#                                  (defaults --changed-since to previous_release_tag)
#   --workspace                    Full unfiltered clean-tree workspace mutation sweep
#   --plan                         Print selected mutant counts per file and exit 0
#                                  without running check-full.sh or touching receipts
#   --skip-check-full              Allowed only with --scope when check-full.sh already
#                                  passed on the same committed HEAD
#
# A prior summary is removed before validation runs, and a failure leaves an
# incomplete receipt instead of the result of an earlier run.
set -euo pipefail

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
project_root=$(CDPATH='' cd -- "$script_dir/../.." && pwd)
rust_root="$project_root/programs/rust"
policy_path="$project_root/configuration/mutation-policy.json"

step() {
    printf '==> %s\n' "$1"
}

die() {
    printf 'error: %s\n' "$1" >&2
    exit 1
}

usage() {
    cat <<'EOF'
Usage: check-deep.sh [--plan] [--workspace | [--changed-since <git_ref>] [--scope <scope_id>] [--skip-check-full]]
EOF
}

mode_plan=0
mode_workspace=0
skip_check_full=0
changed_since_ref=""
scope_id=""
changed_since_given=0

while [ "$#" -gt 0 ]; do
    case "$1" in
        --plan)
            mode_plan=1
            shift
            ;;
        --workspace)
            mode_workspace=1
            shift
            ;;
        --changed-since)
            if [ "$#" -lt 2 ] || [ -z "${2:-}" ]; then
                die "--changed-since requires a Git revision argument"
            fi
            changed_since_ref="$2"
            changed_since_given=1
            shift 2
            ;;
        --scope)
            if [ "$#" -lt 2 ] || [ -z "${2:-}" ]; then
                die "--scope requires a scope_id argument"
            fi
            scope_id="$2"
            shift 2
            ;;
        --skip-check-full)
            skip_check_full=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            die "unknown argument: $1"
            ;;
    esac
done

if [ "$mode_workspace" -eq 1 ] && { [ "$changed_since_given" -eq 1 ] || [ -n "$scope_id" ]; }; then
    die "--workspace cannot be combined with --changed-since or --scope"
fi
if [ "$skip_check_full" -eq 1 ] && [ -z "$scope_id" ]; then
    die "--skip-check-full is allowed only together with --scope <scope_id>"
fi
if [ "$skip_check_full" -eq 1 ] && [ "$mode_workspace" -eq 1 ]; then
    die "--skip-check-full cannot be combined with --workspace"
fi

if [ ! -f "$policy_path" ]; then
    die "missing mutation policy: $policy_path"
fi

head_sha=$(git -C "$project_root" rev-parse --verify HEAD 2>/dev/null || printf 'unknown')
head_tree_sha=$(git -C "$project_root" rev-parse --verify 'HEAD^{tree}' 2>/dev/null || printf 'unknown')
dirty_output=$(git -C "$project_root" status --porcelain --untracked-files=normal 2>/dev/null || printf 'unknown')

# Load and fail-closed validate configuration/mutation-policy.json against all
# tracked Rust source files under programs/rust/*/src/.
policy_info=$(python3 - "$project_root" "$policy_path" "$scope_id" <<'PY'
import json
import pathlib
import subprocess
import sys

project_root = pathlib.Path(sys.argv[1])
policy_path = pathlib.Path(sys.argv[2])
requested_scope = sys.argv[3]

try:
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
except Exception as exc:
    sys.exit(f"failed to parse mutation policy: {exc}")

if not isinstance(policy, dict):
    sys.exit("mutation policy root must be a JSON object")

required_top = (
    "previous_release_tag",
    "default_test_tool",
    "default_workers",
    "default_build_jobs",
    "default_test_threads",
    "build_timeout_seconds",
    "test_timeout_seconds",
    "scaffolder_lane",
    "test_only_source_files",
    "scopes",
)
for key in required_top:
    if key not in policy:
        sys.exit(f"mutation policy missing required field: {key}")

if policy["scaffolder_lane"] != "deep":
    sys.exit("mutation policy scaffolder_lane must be 'deep'")

test_only = set(policy["test_only_source_files"])
scopes = policy["scopes"]
if not isinstance(scopes, list) or not scopes:
    sys.exit("mutation policy scopes must be a non-empty array")

seen_scopes = {}
file_to_scope = {}
for sc in scopes:
    sid = sc.get("scope_id", "")
    if not sid or sid in seen_scopes:
        sys.exit(f"duplicate or empty scope_id in mutation policy: {sid!r}")
    seen_scopes[sid] = sc
    for path in sc.get("files", []):
        if path in test_only:
            sys.exit(f"file listed in both test_only_source_files and scope {sid}: {path}")
        if path in file_to_scope:
            sys.exit(f"file mapped to multiple scopes ({file_to_scope[path]}, {sid}): {path}")
        file_to_scope[path] = sid

raw_tracked = subprocess.check_output(
    ["git", "-C", str(project_root), "ls-files", "-z", "--", "programs/rust/*/src/*.rs", "programs/rust/*/src/**/*.rs"]
)
tracked_rs = sorted(
    entry.decode("utf-8")
    for entry in set(raw_tracked.split(b"\0")) - {b""}
    if "/src/" in entry.decode("utf-8") and entry.decode("utf-8").endswith(".rs")
)
unmapped = [p for p in tracked_rs if p not in test_only and p not in file_to_scope]
if unmapped:
    sys.exit(
        "unmapped tracked Rust source file(s) under programs/rust/*/src/: "
        + ", ".join(unmapped)
        + ". Add them to configuration/mutation-policy.json."
    )

selected = None
if requested_scope:
    if requested_scope not in seen_scopes:
        sys.exit(f"unknown mutation scope: {requested_scope}")
    selected = seen_scopes[requested_scope]

print(json.dumps({
    "previous_release_tag": policy["previous_release_tag"],
    "default_test_tool": policy["default_test_tool"],
    "default_workers": int(policy["default_workers"]),
    "default_build_jobs": int(policy["default_build_jobs"]),
    "default_test_threads": int(policy["default_test_threads"]),
    "build_timeout_seconds": int(policy["build_timeout_seconds"]),
    "test_timeout_seconds": int(policy["test_timeout_seconds"]),
    "test_only_source_files": sorted(test_only),
    "all_production_files": sorted(file_to_scope.keys()),
    "scope": selected,
}))
PY
) || die "mutation policy validation failed"

eval_policy_field() {
    python3 -c 'import json, sys; d = json.loads(sys.argv[1]); print(d[sys.argv[2]])' "$policy_info" "$1"
}

previous_release_tag=$(eval_policy_field previous_release_tag)
default_test_tool=$(eval_policy_field default_test_tool)
default_workers=$(eval_policy_field default_workers)
build_timeout_seconds=$(eval_policy_field build_timeout_seconds)
test_timeout_seconds=$(eval_policy_field test_timeout_seconds)

qualification_mode="focused"
if [ "$mode_workspace" -eq 1 ]; then
    qualification_mode="workspace"
elif [ "$changed_since_given" -eq 0 ]; then
    changed_since_ref="$previous_release_tag"
fi

base_sha=""
if [ "$mode_workspace" -eq 0 ]; then
    if [ "$head_sha" = "unknown" ]; then
        die "cannot resolve HEAD commit SHA"
    fi
    if ! base_sha=$(git -C "$project_root" rev-parse --verify "${changed_since_ref}^{commit}" 2>/dev/null); then
        die "invalid --changed-since commit ref: $changed_since_ref"
    fi
    if [ "$base_sha" = "$head_sha" ]; then
        die "--changed-since ref resolves to HEAD ($head_sha); strict ancestor required"
    fi
    if ! git -C "$project_root" merge-base --is-ancestor "$base_sha" "$head_sha"; then
        die "--changed-since ref $changed_since_ref ($base_sha) is not a strict ancestor of HEAD ($head_sha)"
    fi
fi

scope_package=""
scope_test_tool="$default_test_tool"
scope_timeout="$test_timeout_seconds"
scope_include_lib="false"
scope_include_bin="false"
declare -a scope_files=()
declare -a scope_rel_files=()
declare -a scope_test_targets=()

if [ -n "$scope_id" ]; then
    while IFS= read -r line; do
        scope_package="$line"
    done < <(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["scope"]["package"])' "$policy_info")
    scope_test_tool=$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["scope"]["test_tool"])' "$policy_info")
    scope_timeout=$(python3 -c 'import json,sys; print(json.loads(sys.argv[1])["scope"]["timeout_seconds"])' "$policy_info")
    scope_include_lib=$(python3 -c 'import json,sys; print("true" if json.loads(sys.argv[1])["scope"]["include_lib_tests"] else "false")' "$policy_info")
    scope_include_bin=$(python3 -c 'import json,sys; print("true" if json.loads(sys.argv[1])["scope"]["include_bin_tests"] else "false")' "$policy_info")
    while IFS= read -r f; do
        [ -n "$f" ] || continue
        scope_files+=("$f")
        scope_rel_files+=("${f#programs/rust/}")
    done < <(python3 -c 'import json,sys; [print(x) for x in json.loads(sys.argv[1])["scope"]["files"]]' "$policy_info")
    while IFS= read -r t; do
        [ -n "$t" ] || continue
        scope_test_targets+=("$t")
    done < <(python3 -c 'import json,sys; [print(x) for x in json.loads(sys.argv[1])["scope"]["test_targets"]]' "$policy_info")
fi

# Resolve Rust toolchain pin if present.
if [ -f "$rust_root/rust-toolchain.toml" ]; then
    pinned=$(sed -n 's/^channel = "\(.*\)"$/\1/p' "$rust_root/rust-toolchain.toml")
    actual=$(rustc --version 2> /dev/null | cut -d ' ' -f 2 || true)
    if [ -n "$pinned" ] && [ "$actual" != "$pinned" ] && command -v rustup > /dev/null 2>&1; then
        if rustup_rustc=$(rustup which --toolchain "$pinned" rustc 2> /dev/null); then
            PATH="$(dirname "$rustup_rustc"):$PATH"
            export PATH
        fi
    fi
fi

# --plan prints selected mutant counts per file without running check-full.sh or
# touching summary/binding receipts.
if [ "$mode_plan" -eq 1 ]; then
    tmp_base="${TMPDIR:-/tmp}"
    if git -C "$tmp_base" rev-parse --is-inside-work-tree > /dev/null 2>&1; then
        tmp_base="/tmp"
    fi
    plan_tmp=$(mktemp -d "$tmp_base/powsec-models-plan.XXXXXX")
    # shellcheck disable=SC2329
    cleanup_plan() {
        rm -rf "$plan_tmp"
    }
    trap cleanup_plan EXIT

    declare -a list_args=(
        cargo mutants --list --json
        --manifest-path "$rust_root/Cargo.toml"
    )
    if [ "$mode_workspace" -eq 0 ]; then
        patch_file="$plan_tmp/diff.patch"
        if [ -n "$scope_id" ]; then
            git -C "$rust_root" diff --relative --no-ext-diff --no-textconv --no-renames \
                --src-prefix=a/ --dst-prefix=b/ "$base_sha" HEAD -- "${scope_rel_files[@]}" > "$patch_file"
            for rf in "${scope_rel_files[@]}"; do
                list_args+=(-f "$rf")
            done
        else
            declare -a all_rel_files=()
            while IFS= read -r f; do
                [ -n "$f" ] || continue
                all_rel_files+=("${f#programs/rust/}")
            done < <(python3 -c 'import json,sys; [print(x) for x in json.loads(sys.argv[1])["all_production_files"]]' "$policy_info")
            git -C "$rust_root" diff --relative --no-ext-diff --no-textconv --no-renames \
                --src-prefix=a/ --dst-prefix=b/ "$base_sha" HEAD -- "${all_rel_files[@]}" > "$patch_file"
            for rf in "${all_rel_files[@]}"; do
                list_args+=(-f "$rf")
            done
        fi
        if [ ! -s "$patch_file" ]; then
            printf 'mode=plan qualification_mode=%s changed_since=%s base_sha=%s' "$qualification_mode" "$changed_since_ref" "$base_sha"
            if [ -n "$scope_id" ]; then
                printf ' scope=%s' "$scope_id"
            fi
            printf ' total_mutants=0 (empty diff)\n'
            exit 0
        fi
        list_args+=(--in-diff "$patch_file")
    fi

    "${list_args[@]}" > "$plan_tmp/mutants.json"
    python3 - "$plan_tmp/mutants.json" "$qualification_mode" "$changed_since_ref" "$base_sha" "$scope_id" <<'PY'
import collections
import json
import sys

mutants_file, qmode, ref, base_sha, scope_id = sys.argv[1:6]
items = json.load(open(mutants_file, encoding="utf-8"))
counts = collections.Counter(item.get("file", "<unknown>") for item in items)
header = f"mode=plan qualification_mode={qmode}"
if ref:
    header += f" changed_since={ref} base_sha={base_sha}"
if scope_id:
    header += f" scope={scope_id}"
header += f" total_mutants={len(items)}"
print(header)
for path in sorted(counts):
    print(f"  {counts[path]:5d}  {path}")
PY
    exit 0
fi

summary_path="${PROJECT_SCAFFOLDER_MUTANTS_SUMMARY:-$project_root/scratch/mutants-summary.json}"
binding_path="${PROJECT_SCAFFOLDER_MUTANTS_BINDING:-${summary_path%.json}.tree-binding.json}"
allow_dirty="${CHECK_DEEP_ALLOW_DIRTY:-0}"
dirty=false
mutation_started=1
summary_written=0
mutants_rc=0
work_root=""
stage="check-full"

declare -a filter_args=()
if [ "$mode_workspace" -eq 0 ]; then
    filter_args+=(--changed-since "$base_sha")
    if [ -n "$scope_id" ]; then
        filter_args+=(--scope "$scope_id")
    fi
fi

cleanup_deep() {
    shell_rc=$?
    if [ -n "${work_root:-}" ] && ! rm -rf "$work_root"; then
        shell_rc=1
        summary_written=0
        stage="cleanup"
    fi
    if [ "${mutation_started:-0}" -eq 1 ] && [ "${summary_written:-0}" -eq 0 ] && [ -n "${summary_path:-}" ]; then
        rm -f "$binding_path" "$summary_path.run.$$" || true
        mkdir -p "$(dirname "$summary_path")" 2>/dev/null || true
        tmp_incomplete="${summary_path}.tmp.$$"
        python3 - "$tmp_incomplete" "$summary_path" "$head_sha" "$mutants_rc" "$shell_rc" "$stage" "${filter_args[@]+"${filter_args[@]}"}" <<'PY' || rm -f "$tmp_incomplete"
import json, os, sys
tmp_path, out_path, head_sha, mrc, src, stage, *filters = sys.argv[1:]
exit_code = int(mrc) if int(mrc) != 0 else (int(src) if int(src) != 0 else 1)
if stage == "dirty-worktree":
    detail = "working tree has uncommitted or untracked changes; commit candidate first (or set CHECK_DEEP_ALLOW_DIRTY=1 for local pre-commit debugging)"
elif stage == "tree-mismatch":
    detail = "copied mutation inputs do not match the reviewed Git tree"
elif stage == "check-full":
    detail = f"check-full.sh failed with exit code {exit_code} before the mutation run"
elif stage == "cleanup":
    detail = "mutation workspace cleanup failed"
else:
    detail = "mutation run aborted before generating outcome summary"
payload = {
    "schema_version": 1,
    "lane": "deep",
    "status": "incomplete",
    "reviewed_head": head_sha,
    "mutants_exit": exit_code,
    "baseline_passed": False,
    "total_mutants": 0,
    "caught": 0,
    "unviable": 0,
    "missed": 0,
    "timeout": 0,
    "tool_error": 1,
    "filters": filters,
    "error_detail": detail,
    "outcomes": [],
}
with open(tmp_path, "w", encoding="utf-8") as fh:
    json.dump(payload, fh, indent=2)
    fh.write("\n")
os.replace(tmp_path, out_path)
PY
    fi
    exit "$shell_rc"
}
trap cleanup_deep EXIT

# Remove any prior stale summary before anything can fail, so a failed
# validation lane never leaves the receipt of an earlier run behind.
rm -f "$summary_path" "$binding_path"

if [ "$head_sha" = unknown ] || [ "$head_tree_sha" = unknown ] || [ -n "$dirty_output" ]; then
    dirty=true
    if [ "$allow_dirty" != 1 ]; then
        stage="dirty-worktree"
        exit 1
    fi
fi

if [ "$skip_check_full" -eq 0 ]; then
    "$script_dir/check-full.sh" < /dev/null
else
    step "skipping check-full.sh (--skip-check-full in --scope $scope_id)"
fi
stage="mutants"

step "cargo mutants ($qualification_mode${scope_id:+, scope=$scope_id})"
tmp_base="${TMPDIR:-/tmp}"
if git -C "$tmp_base" rev-parse --is-inside-work-tree > /dev/null 2>&1; then
    tmp_base="/tmp"
fi
work_root=$(mktemp -d "$tmp_base/powsec-models-mutants.XXXXXX")
# Only local debugging may include untracked files. Hash the copied inputs before
# any build can generate additional files in the mutation workspace.
python3 - "$project_root" "$work_root/project" "$allow_dirty" <<'PYTHON'
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys

source, dest = map(pathlib.Path, sys.argv[1:3])
dest.mkdir()
args = ["git", "-C", source, "ls-files", "-z", "--cached"]
if sys.argv[3] == "1":
    args.extend(["--others", "--exclude-standard"])
entries = subprocess.check_output([*args, "--", "."])
digests = {}
for entry in set(entries.split(b"\0")) - {b""}:
    rel = pathlib.Path(os.fsdecode(entry))
    path = source / rel
    if not path.is_symlink() and not path.is_file():
        continue
    target = dest / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target, follow_symlinks=False)
    name = rel.as_posix()
    if name.startswith(("programs/rust/", "programs/shell/", ".cargo/", "configuration/")):
        content = os.fsencode(os.readlink(target)) if target.is_symlink() else target.read_bytes()
        digests[name] = hashlib.sha256(content).hexdigest()
with (dest.parent / "copied-digests.json").open("w", encoding="utf-8") as fh:
    json.dump(digests, fh, sort_keys=True)
PYTHON
git -C "$work_root/project" init -q -b main
git -C "$work_root/project" add -f -A
git -C "$work_root/project" -c user.name="Mutation Baseline" -c user.email="mutants@example.invalid" \
    -c commit.gpgsign=false commit -q -m "mutation baseline"
tested_tree_sha=$(git -C "$work_root/project" rev-parse 'HEAD^{tree}')
if [ "$tested_tree_sha" != "$head_tree_sha" ]; then
    dirty=true
    if [ "$allow_dirty" != 1 ]; then
        stage="tree-mismatch"
        exit 1
    fi
fi

# Emit a clean passed receipt when diff-scoped or scoped runs select zero mutants.
emit_zero_mutant_pass() {
    python3 - "$summary_path.run.$$" "$binding_path" "$head_sha" "$head_tree_sha" "$tested_tree_sha" \
        "$dirty" "$work_root" "$qualification_mode" "$scope_id" "$changed_since_ref" "$base_sha" \
        "$scope_package" "$scope_test_tool" "$(IFS=,; printf '%s' "${scope_test_targets[*]+"${scope_test_targets[*]}"}")" \
        "${filter_args[@]+"${filter_args[@]}"}" <<'PY'
import json
import os
import sys

(
    summary_path,
    binding_path,
    head_sha,
    head_tree_sha,
    tested_tree_sha,
    dirty,
    work_root,
    qmode,
    scope_id,
    ref,
    base_sha,
    pkg,
    test_tool,
    targets_csv,
    *filters,
) = sys.argv[1:]

def write_atomic(payload, path):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{path}.tmp.{os.getpid()}"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    os.replace(tmp_path, path)

with open(os.path.join(work_root, "copied-digests.json"), encoding="utf-8") as fh:
    digests = json.load(fh)

binding = {
    "reviewed_head": head_sha,
    "head_tree_sha": head_tree_sha,
    "tested_tree_sha": tested_tree_sha,
    "dirty": dirty == "true",
    "filters": filters,
    "qualification_mode": qmode,
    "scope_id": scope_id or None,
    "changed_since_ref": ref or None,
    "changed_since_sha": base_sha or None,
    "skipped_zero_in_diff": True,
    "package": pkg or None,
    "test_tool": test_tool or None,
    "test_targets": [t for t in targets_csv.split(",") if t],
    "tracked_rust_and_config_sha256": digests,
    "span_outcomes": [],
}
summary = {
    "schema_version": 1,
    "lane": "deep",
    "status": "passed",
    "reviewed_head": head_sha,
    "mutants_exit": 0,
    "baseline_passed": True,
    "total_mutants": 0,
    "caught": 0,
    "unviable": 0,
    "missed": 0,
    "timeout": 0,
    "tool_error": 0,
    "filters": filters,
    "outcomes": [],
}
write_atomic(binding, binding_path)
write_atomic(summary, summary_path)
print("cargo-mutants summary: skipped_zero_in_diff=true, total_mutants=0")
PY
    stage="cleanup"
    if rm -rf "$work_root"; then
        work_root=""
        mv -f "$summary_path.run.$$" "$summary_path"
        summary_written=1
    else
        rm -f "$summary_path.run.$$"
        exit 1
    fi
    step "check-deep passed (zero mutants in diff)"
    exit 0
}

patch_file=""
declare -a mutants_cmd_args=()
declare -a mutants_test_args=(--locked)
declare -a list_check_args=(
    cargo mutants --list --json
    --manifest-path "$work_root/project/programs/rust/Cargo.toml"
)

if [ "$mode_workspace" -eq 0 ]; then
    patch_file="$work_root/diff.patch"
    if [ -n "$scope_id" ]; then
        git -C "$rust_root" diff --relative --no-ext-diff --no-textconv --no-renames \
            --src-prefix=a/ --dst-prefix=b/ "$base_sha" HEAD -- "${scope_rel_files[@]}" > "$patch_file"
        if [ ! -s "$patch_file" ]; then
            emit_zero_mutant_pass
        fi
        for rf in "${scope_rel_files[@]}"; do
            mutants_cmd_args+=(-f "$rf")
            list_check_args+=(-f "$rf")
        done
        mutants_cmd_args+=(
            --test-workspace false
            --package "$scope_package"
            --test-tool "$scope_test_tool"
            --in-diff "$patch_file"
            --timeout "$scope_timeout"
            --build-timeout "$build_timeout_seconds"
            -j "${CARGO_MUTANTS_JOBS:-$default_workers}"
        )
        list_check_args+=(--in-diff "$patch_file")
        if [ "$scope_include_lib" = "true" ]; then
            mutants_test_args+=(--lib)
        fi
        if [ "$scope_include_bin" = "true" ]; then
            mutants_test_args+=(--bins)
        fi
        for tgt in "${scope_test_targets[@]+"${scope_test_targets[@]}"}"; do
            mutants_test_args+=(--test "$tgt")
        done
    else
        declare -a all_rel_files=()
        while IFS= read -r f; do
            [ -n "$f" ] || continue
            all_rel_files+=("${f#programs/rust/}")
        done < <(python3 -c 'import json,sys; [print(x) for x in json.loads(sys.argv[1])["all_production_files"]]' "$policy_info")
        git -C "$rust_root" diff --relative --no-ext-diff --no-textconv --no-renames \
            --src-prefix=a/ --dst-prefix=b/ "$base_sha" HEAD -- "${all_rel_files[@]}" > "$patch_file"
        if [ ! -s "$patch_file" ]; then
            emit_zero_mutant_pass
        fi
        for rf in "${all_rel_files[@]}"; do
            mutants_cmd_args+=(-f "$rf")
            list_check_args+=(-f "$rf")
        done
        mutants_cmd_args+=(
            --test-tool "$default_test_tool"
            --in-diff "$patch_file"
            --timeout "$test_timeout_seconds"
            --build-timeout "$build_timeout_seconds"
            -j "${CARGO_MUTANTS_JOBS:-$default_workers}"
        )
        list_check_args+=(--in-diff "$patch_file")
    fi

    selected_count=$("${list_check_args[@]}" | python3 -c 'import json, sys; print(len(json.load(sys.stdin)))')
    if [ "$selected_count" -eq 0 ]; then
        emit_zero_mutant_pass
    fi
else
    mutants_cmd_args+=(
        --timeout "$test_timeout_seconds"
        --build-timeout "$build_timeout_seconds"
        -j "${CARGO_MUTANTS_JOBS:-$default_workers}"
    )
fi

mkdir -p "$work_root/bin" "$work_root/test-tmp" "$work_root/project/.mutants-tmp"
real_cargo=$(command -v cargo)
cat > "$work_root/bin/cargo" <<EOF
#!/usr/bin/env bash
if [ "\${1:-}" = "mutants" ] && command -v cargo-mutants >/dev/null 2>&1; then
    shift
    export CARGO="$work_root/bin/cargo"
    exec cargo-mutants mutants "\$@"
fi
export CARGO="$real_cargo"
run_tmp=\$(mktemp -d "$work_root/test-tmp/run.XXXXXX") || exit 1
export TMPDIR="\$run_tmp"
trap 'rm -rf "\$run_tmp" || exit 1' EXIT
"$real_cargo" "\$@"
EOF
chmod +x "$work_root/bin/cargo"

TMPDIR="$work_root/project/.mutants-tmp" CARGO="$work_root/bin/cargo" PATH="$work_root/bin:$PATH" env -u CARGO_TARGET_DIR -u PROJECT_SCAFFOLDER_FAST_SUMMARY -u PROJECT_SCAFFOLDER_FULL_SUMMARY -u PROJECT_SCAFFOLDER_MUTANTS_SUMMARY cargo mutants \
    --manifest-path "$work_root/project/programs/rust/Cargo.toml" \
    --copy-target true \
    --baseline=run \
    -o "$work_root/out" \
    "${mutants_cmd_args[@]}" -- "${mutants_test_args[@]}" < /dev/null || mutants_rc=$?

analyze_rc=0
python3 - "$work_root/out/mutants.out/outcomes.json" "$summary_path.run.$$" "$head_sha" "$mutants_rc" "$work_root" "$project_root" \
    "$binding_path" "$head_tree_sha" "$tested_tree_sha" "$dirty" \
    "$qualification_mode" "$scope_id" "$changed_since_ref" "$base_sha" \
    "$scope_package" "$scope_test_tool" "$(IFS=,; printf '%s' "${scope_test_targets[*]+"${scope_test_targets[*]}"}")" \
    "${filter_args[@]+"${filter_args[@]}"}" <<'PY' || analyze_rc=$?
import json
import os
import re
import sys

(
    outcomes_file,
    summary_path,
    head_sha,
    mutants_rc_raw,
    work_root,
    project_root,
    binding_path,
    head_tree_sha,
    tested_tree_sha,
    dirty,
    qmode,
    scope_id,
    ref,
    base_sha,
    pkg,
    test_tool,
    targets_csv,
    *filters,
) = sys.argv[1:]
mutants_rc = int(mutants_rc_raw)
ansi_re = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
cargo_fail_re = re.compile(r"(?m)^test (\S+) \.\.\. FAILED\b")
nextest_fail_re = re.compile(r"(?m)^\s*FAIL \[[^\]]*\] (?:\([^)]+\)\s+)?(\S+)\s+(\S+)")

def scrub(value):
    text = str(value or "")
    for secret_prefix in (work_root, project_root):
        if secret_prefix:
            text = text.replace(secret_prefix, "<redacted>")
    return text

def write_atomic(payload, path=summary_path):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = f"{path}.tmp.{os.getpid()}"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2)
        fh.write("\n")
    os.replace(tmp_path, path)

if not os.path.isfile(outcomes_file):
    detail = f"cargo-mutants exited {mutants_rc} without writing outcomes.json"
    write_atomic({
        "schema_version": 1,
        "lane": "deep",
        "status": "incomplete",
        "reviewed_head": head_sha,
        "mutants_exit": mutants_rc,
        "baseline_passed": False,
        "total_mutants": 0,
        "caught": 0,
        "unviable": 0,
        "missed": 0,
        "timeout": 0,
        "tool_error": 1,
        "filters": [scrub(arg) for arg in filters],
        "error_detail": detail,
        "outcomes": [],
    })
    print(detail, file=sys.stderr)
    sys.exit(1)

try:
    data = json.loads(open(outcomes_file, encoding="utf-8").read())
except Exception as exc:
    detail = f"unreadable outcomes.json after cargo-mutants exit {mutants_rc}: {scrub(exc)}"
    write_atomic({
        "schema_version": 1,
        "lane": "deep",
        "status": "incomplete",
        "reviewed_head": head_sha,
        "mutants_exit": mutants_rc,
        "baseline_passed": False,
        "total_mutants": 0,
        "caught": 0,
        "unviable": 0,
        "missed": 0,
        "timeout": 0,
        "tool_error": 1,
        "filters": [scrub(arg) for arg in filters],
        "error_detail": detail,
        "outcomes": [],
    })
    print(detail, file=sys.stderr)
    sys.exit(1)

entries = data.get("outcomes", [])
outcomes_dir = os.path.dirname(outcomes_file)

def is_baseline(item):
    sc = item.get("scenario")
    return sc == "Baseline" or (isinstance(sc, str) and "Baseline" in sc)

baselines = [item for item in entries if is_baseline(item)]
baseline_passed = bool(baselines) and all(item.get("summary") == "Success" for item in baselines)

mutants = [item for item in entries if not is_baseline(item)]
caught = sum(1 for item in mutants if item.get("summary") == "CaughtMutant")
unviable = sum(1 for item in mutants if item.get("summary") == "Unviable")
missed = sum(1 for item in mutants if item.get("summary") == "MissedMutant")
timed_out = sum(1 for item in mutants if "Timeout" in str(item.get("summary", "")))
tool_error = sum(
    1
    for item in mutants
    if item.get("summary") not in ("CaughtMutant", "Unviable", "MissedMutant")
    and "Timeout" not in str(item.get("summary", ""))
)

records = []
span_outcomes = []
for item in mutants:
    sc = item.get("scenario")
    mut = sc.get("Mutant", {}) if isinstance(sc, dict) else {}
    span = mut.get("span") or {}
    start = span.get("start") or {}
    end = span.get("end") or {}
    fn_obj = mut.get("function")
    fn_name = fn_obj.get("function_name", "") if isinstance(fn_obj, dict) else str(fn_obj or "")
    failing_tests = set()
    candidates = []
    if item.get("log_path"):
        candidates.append(item["log_path"])
    for phase in item.get("phase_results") or []:
        if isinstance(phase, dict) and phase.get("log_path"):
            candidates.append(phase["log_path"])
    for rel_log in candidates:
        for candidate_path in (
            os.path.join(outcomes_dir, str(rel_log)),
            os.path.join(outcomes_dir, "log", os.path.basename(str(rel_log))),
        ):
            if os.path.isfile(candidate_path):
                raw_log = open(candidate_path, encoding="utf-8", errors="replace").read()
                clean_log = ansi_re.sub("", raw_log)
                failing_tests.update(cargo_fail_re.findall(clean_log))
                for binary_name, test_name in nextest_fail_re.findall(clean_log):
                    failing_tests.add(f"{binary_name}::{test_name}")
                break
    record = {
        "package": scrub(mut.get("package", "")),
        "file": scrub(mut.get("file", "")),
        "function": scrub(fn_name),
        "replacement": scrub(mut.get("replacement", "")),
        "summary": str(item.get("summary", "")),
        "failing_tests": sorted(failing_tests),
    }
    line = start.get("line", mut.get("line"))
    records.append({**record, "line": line})
    span_outcomes.append({
        **record,
        "start_line": line,
        "start_column": start.get("column"),
        "end_line": end.get("line"),
        "end_column": end.get("column"),
    })

viable = len(mutants) - unviable
all_unviable_only = len(mutants) > 0 and viable == 0 and missed == 0
passed = (
    baseline_passed
    and missed == 0
    and timed_out == 0
    and tool_error == 0
    and mutants_rc == 0
    and (all_unviable_only or caught > 0)
)
payload = {
    "schema_version": 1,
    "lane": "deep",
    "status": "passed" if passed else "failed",
    "reviewed_head": head_sha,
    "mutants_exit": mutants_rc,
    "baseline_passed": baseline_passed,
    "total_mutants": len(mutants),
    "caught": caught,
    "unviable": unviable,
    "missed": missed,
    "timeout": timed_out,
    "tool_error": tool_error,
    "filters": [scrub(arg) for arg in filters],
    "outcomes": records,
}
if not passed:
    reasons = []
    if not baseline_passed:
        reasons.append("unmutated baseline failed or was absent")
    if viable > 0 and caught == 0:
        reasons.append("no viable mutant was caught by tests")
    if len(mutants) == 0:
        reasons.append("no mutants were evaluated")
    if missed > 0:
        reasons.append(f"{missed} mutant(s) missed")
    if timed_out > 0:
        reasons.append(f"{timed_out} mutant(s) timed out")
    if tool_error > 0:
        reasons.append(f"{tool_error} mutant(s) ended with tool_error")
    if mutants_rc != 0 and not reasons:
        reasons.append(f"cargo-mutants exited with code {mutants_rc}")
    payload["error_detail"] = "; ".join(reasons)

with open(os.path.join(work_root, "copied-digests.json"), encoding="utf-8") as fh:
    digests = json.load(fh)
write_atomic({
    "reviewed_head": head_sha,
    "head_tree_sha": head_tree_sha,
    "tested_tree_sha": tested_tree_sha,
    "dirty": dirty == "true",
    "filters": payload["filters"],
    "qualification_mode": qmode,
    "scope_id": scope_id or None,
    "changed_since_ref": ref or None,
    "changed_since_sha": base_sha or None,
    "skipped_zero_in_diff": False,
    "package": pkg or None,
    "test_tool": test_tool or None,
    "test_targets": [t for t in targets_csv.split(",") if t],
    "tracked_rust_and_config_sha256": digests,
    "span_outcomes": span_outcomes,
}, binding_path)
write_atomic(payload)
baseline_label = "passed" if baseline_passed else "failed"
print(
    f"cargo-mutants summary: baseline={baseline_label}, caught={caught}, missed={missed}, timeout={timed_out}, unviable={unviable}, tool_error={tool_error}"
)
if not passed:
    print(payload.get("error_detail", "mutation gate failed"), file=sys.stderr)
    sys.exit(1)
PY

if [ -f "$summary_path.run.$$" ]; then
    stage="cleanup"
    if rm -rf "$work_root"; then
        work_root=""
        mv -f "$summary_path.run.$$" "$summary_path"
        summary_written=1
    else
        rm -f "$summary_path.run.$$"
        exit 1
    fi
fi
if [ "$analyze_rc" -ne 0 ]; then
    exit "$analyze_rc"
fi

step "check-deep passed"
