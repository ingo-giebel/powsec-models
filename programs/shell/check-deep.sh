#!/usr/bin/env bash
# Deep validation lane of PoW Security Models (SD-07, TST-028): runs check-full
# and, for Rust modules, executes mutation testing inside an isolated copy with
# unset CARGO_TARGET_DIR, parent-aligned .mutants-tmp, and isolated test TMPDIR.
# A prior summary is removed before the validation lanes run, and a failure
# there leaves an incomplete receipt instead of the result of an earlier run.
set -euo pipefail

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)

step() {
    printf '==> %s\n' "$1"
}

project_root=$(CDPATH='' cd -- "$script_dir/../.." && pwd)
summary_path="${PROJECT_SCAFFOLDER_MUTANTS_SUMMARY:-$project_root/scratch/mutants-summary.json}"
binding_path="${PROJECT_SCAFFOLDER_MUTANTS_BINDING:-${summary_path%.json}.tree-binding.json}"
allow_dirty="${CHECK_DEEP_ALLOW_DIRTY:-0}"
head_sha=$(git -C "$project_root" rev-parse --verify HEAD 2>/dev/null || printf 'unknown')
head_tree_sha=$(git -C "$project_root" rev-parse --verify 'HEAD^{tree}' 2>/dev/null || printf 'unknown')
dirty_output=$(git -C "$project_root" status --porcelain --untracked-files=normal 2>/dev/null || printf 'unknown')
dirty=false
mutation_started=1
summary_written=0
mutants_rc=0
work_root=""
stage="check-full"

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
        python3 - "$tmp_incomplete" "$summary_path" "$head_sha" "$mutants_rc" "$shell_rc" "$stage" <<'PY' || rm -f "$tmp_incomplete"
import json, os, sys
tmp_path, out_path, head_sha, mrc, src, stage = sys.argv[1:7]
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
    "filters": [],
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

"$script_dir/check-full.sh" < /dev/null
stage="mutants"

step "cargo mutants"
if [ -f "$project_root/programs/rust/rust-toolchain.toml" ]; then
    pinned=$(sed -n 's/^channel = "\(.*\)"$/\1/p' "$project_root/programs/rust/rust-toolchain.toml")
    actual=$(rustc --version 2> /dev/null | cut -d ' ' -f 2 || true)
    if [ -n "$pinned" ] && [ "$actual" != "$pinned" ] && command -v rustup > /dev/null 2>&1; then
        if rustup_rustc=$(rustup which --toolchain "$pinned" rustc 2> /dev/null); then
            PATH="$(dirname "$rustup_rustc"):$PATH"
            export PATH
        fi
    fi
fi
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
    --timeout 300 \
    --build-timeout 300 \
    -j "${CARGO_MUTANTS_JOBS:-4}" \
    -o "$work_root/out" \
    "$@" -- --locked < /dev/null || mutants_rc=$?

analyze_rc=0
python3 - "$work_root/out/mutants.out/outcomes.json" "$summary_path.run.$$" "$head_sha" "$mutants_rc" "$work_root" "$project_root" \
    "$binding_path" "$head_tree_sha" "$tested_tree_sha" "$dirty" "$@" <<'PY' || analyze_rc=$?
import json
import os
import re
import sys

outcomes_file, summary_path, head_sha, mutants_rc_raw, work_root, project_root = sys.argv[1:7]
binding_path, head_tree_sha, tested_tree_sha, dirty, *filters = sys.argv[7:]
mutants_rc = int(mutants_rc_raw)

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
                log_text = open(candidate_path, encoding="utf-8", errors="replace").read()
                failing_tests.update(re.findall(r"(?m)^test (\S+) \.\.\. FAILED\b", log_text))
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

passed = baseline_passed and missed == 0 and timed_out == 0 and tool_error == 0 and caught > 0 and mutants_rc == 0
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
    if caught == 0:
        reasons.append("no viable mutant was caught by tests")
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
