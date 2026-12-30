#!/usr/bin/env bash
# Deep validation lane of PoW Security Models (SD-07, TST-028): runs check-full
# (unless --skip-check-full is explicitly used in --scope mode with a matching
# passed full-summary.json for the same HEAD) and executes cargo-mutants inside
# an isolated copy with unset CARGO_TARGET_DIR, parent-aligned .mutants-tmp,
# and isolated test TMPDIR.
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
# For every non-plan run, any prior summary/binding is invalidated immediately
# before preflight begins, and any failure leaves an incomplete receipt instead
# of the result of an earlier run.
set -euo pipefail

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
project_root=$(CDPATH='' cd -- "$script_dir/../.." && pwd)
rust_root="$project_root/programs/rust"
default_policy_path="$project_root/configuration/mutation-policy.json"
policy_override="${MUTATION_POLICY_PATH:-}"
policy_path="$default_policy_path"
schema_path="$project_root/configuration/mutation-policy.schema.json"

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

head_sha=$(git -C "$project_root" rev-parse --verify HEAD 2>/dev/null || printf 'unknown')
head_tree_sha=$(git -C "$project_root" rev-parse --verify 'HEAD^{tree}' 2>/dev/null || printf 'unknown')
dirty_output=$(git -C "$project_root" status --porcelain --untracked-files=normal 2>/dev/null || printf 'unknown')

summary_path="${PROJECT_SCAFFOLDER_MUTANTS_SUMMARY:-$project_root/scratch/mutants-summary.json}"
binding_path="${PROJECT_SCAFFOLDER_MUTANTS_BINDING:-${summary_path%.json}.tree-binding.json}"
full_summary_path="${PROJECT_SCAFFOLDER_FULL_SUMMARY:-$project_root/scratch/full-summary.json}"
allow_dirty="${CHECK_DEEP_ALLOW_DIRTY:-0}"
dirty=false
mutation_started=0
summary_written=0
mutants_rc=0
work_root=""
plan_tmp=""
stage="arg-validation"
failure_detail=""
declare -a filter_args=()

fail_stage() {
    stage="$1"
    failure_detail="$2"
    printf 'error: %s\n' "$2" >&2
    exit 1
}

cleanup_deep() {
    shell_rc=$?
    if [ -n "${plan_tmp:-}" ]; then
        rm -rf "$plan_tmp" || true
    fi
    if [ -n "${work_root:-}" ] && ! rm -rf "$work_root"; then
        shell_rc=1
        summary_written=0
        stage="cleanup"
        failure_detail="mutation workspace cleanup failed"
    fi
    if [ "${mutation_started:-0}" -eq 1 ] && [ "${summary_written:-0}" -eq 0 ] && [ -n "${summary_path:-}" ]; then
        rm -f "$binding_path" "$summary_path.run.$$" || true
        mkdir -p "$(dirname "$summary_path")" 2>/dev/null || true
        tmp_incomplete="${summary_path}.tmp.$$"
        python3 - "$tmp_incomplete" "$summary_path" "$head_sha" "$mutants_rc" "$shell_rc" "$stage" "$failure_detail" "${filter_args[@]+"${filter_args[@]}"}" <<'PY' || rm -f "$tmp_incomplete"
import json
import os
import sys

tmp_path, out_path, head_sha, mrc, src, stage, detail_override, *filters = sys.argv[1:]
exit_code = int(mrc) if int(mrc) != 0 else (int(src) if int(src) != 0 else 1)
if detail_override:
    detail = detail_override
elif stage == "arg-validation":
    detail = "invalid command-line arguments"
elif stage == "dirty-worktree":
    detail = "working tree has uncommitted or untracked changes; commit candidate first (or set CHECK_DEEP_ALLOW_DIRTY=1 for local pre-commit debugging)"
elif stage == "tree-mismatch":
    detail = "copied mutation inputs do not match the reviewed Git tree"
elif stage == "check-full":
    detail = f"check-full.sh failed with exit code {exit_code} before the mutation run"
elif stage == "policy":
    detail = "mutation policy validation failed before mutation execution"
elif stage == "changed-since":
    detail = "invalid --changed-since reference or ancestry check failed"
elif stage == "skip-check-full":
    detail = "--skip-check-full requires a passing full-summary.json matching HEAD"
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

# Pure side-effect-free pre-scan to classify help-only and conflict-free --plan
# invocations before touching receipts or arming cleanup_deep.
pre_help=0
pre_non_help=0
pre_plan=0
pre_workspace=0
pre_changed_since=0
pre_scope=""
pre_skip_full=0
pre_syntax_ok=1
if [ "$#" -gt 0 ]; then
    orig_args=("$@")
    idx=0
    while [ "$idx" -lt "${#orig_args[@]}" ]; do
        arg="${orig_args[$idx]}"
        case "$arg" in
            -h|--help)
                pre_help=1
                idx=$((idx + 1))
                ;;
            --plan)
                pre_plan=1
                pre_non_help=1
                idx=$((idx + 1))
                ;;
            --workspace)
                pre_workspace=1
                pre_non_help=1
                idx=$((idx + 1))
                ;;
            --skip-check-full)
                pre_skip_full=1
                pre_non_help=1
                idx=$((idx + 1))
                ;;
            --changed-since)
                pre_changed_since=1
                pre_non_help=1
                next_idx=$((idx + 1))
                if [ "$next_idx" -ge "${#orig_args[@]}" ] || [ -z "${orig_args[$next_idx]}" ]; then
                    pre_syntax_ok=0
                    idx=$((idx + 1))
                else
                    idx=$((idx + 2))
                fi
                ;;
            --scope)
                pre_non_help=1
                next_idx=$((idx + 1))
                if [ "$next_idx" -ge "${#orig_args[@]}" ] || [ -z "${orig_args[$next_idx]}" ]; then
                    pre_syntax_ok=0
                    idx=$((idx + 1))
                else
                    pre_scope="${orig_args[$next_idx]}"
                    idx=$((idx + 2))
                fi
                ;;
            *)
                pre_non_help=1
                pre_syntax_ok=0
                idx=$((idx + 1))
                ;;
        esac
    done
fi

if [ "$pre_help" -eq 1 ] && [ "$pre_non_help" -eq 0 ]; then
    usage
    exit 0
fi

pre_plan_conflict=0
if [ "$pre_help" -eq 1 ] && [ "$pre_non_help" -eq 1 ]; then
    pre_plan_conflict=1
fi
if [ "$pre_workspace" -eq 1 ] && { [ "$pre_changed_since" -eq 1 ] || [ -n "$pre_scope" ]; }; then
    pre_plan_conflict=1
fi
if [ "$pre_skip_full" -eq 1 ] && [ -z "$pre_scope" ]; then
    pre_plan_conflict=1
fi
if [ "$pre_skip_full" -eq 1 ] && [ "$pre_workspace" -eq 1 ]; then
    pre_plan_conflict=1
fi

mode_plan=0
if [ "$pre_plan" -eq 1 ] && [ "$pre_syntax_ok" -eq 1 ] && [ "$pre_plan_conflict" -eq 0 ]; then
    mode_plan=1
fi

# For every non-help, non-plan invocation, arm cleanup_deep and immediately
# remove prior summary/binding receipts BEFORE fallible CLI validation.
if [ "$mode_plan" -eq 0 ]; then
    mutation_started=1
    stage="arg-validation"
    trap cleanup_deep EXIT
    rm -f "$summary_path" "$binding_path"
fi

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
                fail_stage "arg-validation" "--changed-since requires a Git revision argument"
            fi
            changed_since_ref="$2"
            changed_since_given=1
            shift 2
            ;;
        --scope)
            if [ "$#" -lt 2 ] || [ -z "${2:-}" ]; then
                fail_stage "arg-validation" "--scope requires a scope_id argument"
            fi
            scope_id="$2"
            shift 2
            ;;
        --skip-check-full)
            skip_check_full=1
            shift
            ;;
        -h|--help)
            fail_stage "arg-validation" "--help cannot be combined with other arguments"
            ;;
        *)
            fail_stage "arg-validation" "unknown argument: $1"
            ;;
    esac
done

if [ "$mode_workspace" -eq 1 ] && { [ "$changed_since_given" -eq 1 ] || [ -n "$scope_id" ]; }; then
    fail_stage "arg-validation" "--workspace cannot be combined with --changed-since or --scope"
fi
if [ "$skip_check_full" -eq 1 ] && [ -z "$scope_id" ]; then
    fail_stage "arg-validation" "--skip-check-full is allowed only together with --scope <scope_id>"
fi
if [ "$skip_check_full" -eq 1 ] && [ "$mode_workspace" -eq 1 ]; then
    fail_stage "arg-validation" "--skip-check-full cannot be combined with --workspace"
fi

stage="policy"

# Enforce policy source binding: external MUTATION_POLICY_PATH is allowed only
# for --plan or CHECK_DEEP_ALLOW_DIRTY=1 (dirty local debug runs).
policy_overridden=0
if [ -n "$policy_override" ]; then
    if ! resolved_pair=$(python3 - "$default_policy_path" "$policy_override" <<'PY'
import os
import sys

print(os.path.realpath(sys.argv[1]))
print(os.path.realpath(sys.argv[2]))
PY
    ); then
        fail_stage "policy" "failed to resolve MUTATION_POLICY_PATH"
    fi
    resolved_default=$(printf '%s\n' "$resolved_pair" | sed -n '1p')
    resolved_override=$(printf '%s\n' "$resolved_pair" | sed -n '2p')
    if [ "$resolved_override" != "$resolved_default" ]; then
        policy_overridden=1
    fi
fi

if [ "$policy_overridden" -eq 1 ]; then
    if [ "$mode_plan" -eq 0 ] && [ "$allow_dirty" != 1 ]; then
        fail_stage "policy" "MUTATION_POLICY_PATH override is forbidden on qualifying runs (allowed only with --plan or CHECK_DEEP_ALLOW_DIRTY=1)"
    fi
    policy_path="$policy_override"
    if [ "$mode_plan" -eq 0 ]; then
        dirty=true
    fi
fi

require_head_policy_blob=0
if [ "$mode_plan" -eq 0 ] && [ "$allow_dirty" != 1 ]; then
    policy_path="$default_policy_path"
    require_head_policy_blob=1
fi

if [ ! -f "$policy_path" ]; then
    fail_stage "policy" "missing mutation policy: $policy_path"
fi
if [ ! -f "$schema_path" ]; then
    fail_stage "policy" "missing mutation policy schema: $schema_path"
fi

# Validate policy_path against EVERY constraint in mutation-policy.schema.json,
# verify Git-tracked file/package/target membership, verify test-only exemptions,
# and check complete coverage of tracked Rust files under programs/rust/*/src/.
policy_info=""
policy_err=""
policy_err_file=$(mktemp "${TMPDIR:-/tmp}/powsec-policy-err.XXXXXX")
if ! policy_info=$(python3 - "$project_root" "$policy_path" "$schema_path" "$scope_id" "$require_head_policy_blob" 2>"$policy_err_file" <<'PY'
import hashlib
import json
import pathlib
import re
import subprocess
import sys

project_root = pathlib.Path(sys.argv[1])
policy_path = pathlib.Path(sys.argv[2])
schema_path = pathlib.Path(sys.argv[3])
requested_scope = sys.argv[4]
require_head_policy_blob = sys.argv[5] == "1"

def fail(msg):
    print(msg, file=sys.stderr)
    sys.exit(1)

try:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
except Exception as exc:
    fail(f"failed to parse mutation policy schema: {exc}")

try:
    policy_bytes = policy_path.read_bytes()
    policy_sha256 = hashlib.sha256(policy_bytes).hexdigest()
    policy = json.loads(policy_bytes.decode("utf-8"))
except Exception as exc:
    fail(f"failed to parse mutation policy: {exc}")

if require_head_policy_blob:
    try:
        head_policy_bytes = subprocess.check_output(
            ["git", "-C", str(project_root), "cat-file", "-p", "HEAD:configuration/mutation-policy.json"],
            stderr=subprocess.PIPE,
        )
    except subprocess.CalledProcessError as exc:
        fail(f"failed to read HEAD:configuration/mutation-policy.json from Git: {exc.stderr.decode('utf-8', errors='replace').strip()}")
    head_policy_sha256 = hashlib.sha256(head_policy_bytes).hexdigest()
    if policy_sha256 != head_policy_sha256 or policy_bytes != head_policy_bytes:
        fail(
            f"mutation policy SHA-256 ({policy_sha256}) does not match "
            f"HEAD:configuration/mutation-policy.json ({head_policy_sha256})"
        )

def json_equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(json_equal(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(json_equal(x, y) for x, y in zip(a, b))
    return a == b

def validate_schema(instance, node, path="$"):
    if not isinstance(node, dict):
        return
    if "const" in node and not json_equal(instance, node["const"]):
        fail(f"schema violation at {path}: expected const {node['const']!r}, got {instance!r}")
    if "enum" in node and not any(json_equal(instance, opt) for opt in node["enum"]):
        fail(f"schema violation at {path}: value {instance!r} not in enum {node['enum']!r}")
    if "type" in node:
        t = node["type"]
        ok = (
            (t == "object" and isinstance(instance, dict))
            or (t == "array" and isinstance(instance, list))
            or (t == "string" and isinstance(instance, str))
            or (t == "integer" and type(instance) is int)
            or (t == "number" and type(instance) in (int, float))
            or (t == "boolean" and type(instance) is bool)
            or (t == "null" and instance is None)
        )
        if not ok:
            fail(f"schema violation at {path}: expected type {t}, got {type(instance).__name__}")
    if isinstance(instance, str) and "pattern" in node:
        pat = node["pattern"]
        # Use \Z semantics instead of Python's $ matching before trailing newline.
        py_pat = pat
        if py_pat.endswith("$"):
            py_pat = py_pat[:-1] + r"\Z"
        if not re.search(py_pat, instance):
            fail(f"schema violation at {path}: string {instance!r} does not match pattern {pat!r}")
    if "not" in node:
        sub = node["not"]
        if isinstance(sub, dict) and "pattern" in sub and isinstance(instance, str):
            if re.search(sub["pattern"], instance):
                fail(f"schema violation at {path}: string {instance!r} matched forbidden pattern {sub['pattern']!r}")
        else:
            # Generic not-keyword check.
            try:
                validate_schema(instance, sub, path)
            except SystemExit:
                pass
            else:
                fail(f"schema violation at {path}: value {instance!r} matched forbidden subschema")
    if type(instance) in (int, float):
        if "minimum" in node and instance < node["minimum"]:
            fail(f"schema violation at {path}: {instance} < minimum {node['minimum']}")
        if "maximum" in node and instance > node["maximum"]:
            fail(f"schema violation at {path}: {instance} > maximum {node['maximum']}")
    if isinstance(instance, list):
        if "minItems" in node and len(instance) < node["minItems"]:
            fail(f"schema violation at {path}: length {len(instance)} < minItems {node['minItems']}")
        if node.get("uniqueItems") is True:
            seen_items = set()
            for idx, item in enumerate(instance):
                key = json.dumps(item, sort_keys=True, separators=(",", ":"))
                if key in seen_items:
                    fail(f"schema violation at {path}[{idx}]: duplicate item {item!r}")
                seen_items.add(key)
        if "items" in node:
            for idx, item in enumerate(instance):
                validate_schema(item, node["items"], f"{path}[{idx}]")
    if isinstance(instance, dict):
        props = node.get("properties", {})
        for req in node.get("required", []):
            if req not in instance:
                fail(f"schema violation at {path}: missing required property {req!r}")
        if node.get("additionalProperties") is False:
            unknown = sorted(set(instance.keys()) - set(props.keys()))
            if unknown:
                fail(f"schema violation at {path}: unexpected property(ies): {', '.join(unknown)}")
        for k, v in instance.items():
            if k in props:
                validate_schema(v, props[k], f"{path}.{k}")

validate_schema(policy, schema, "$")

# Fetch all tracked repository files once.
try:
    raw_all_tracked = subprocess.check_output(
        ["git", "-C", str(project_root), "ls-files", "-z"]
    )
except subprocess.CalledProcessError as exc:
    fail(f"git ls-files failed: {exc}")

tracked_files = {
    entry.decode("utf-8")
    for entry in raw_all_tracked.split(b"\0")
    if entry
}

def strip_comments_keep_lines(text):
    out = []
    in_block = 0
    for line in text.splitlines():
        i = 0
        buf = []
        n = len(line)
        in_str = False
        while i < n:
            if in_block > 0:
                if line.startswith("/*", i):
                    in_block += 1
                    i += 2
                elif line.startswith("*/", i):
                    in_block -= 1
                    i += 2
                else:
                    i += 1
                continue
            ch = line[i]
            if in_str:
                buf.append(ch)
                if ch == "\\" and i + 1 < n:
                    buf.append(line[i + 1])
                    i += 2
                    continue
                if ch == '"':
                    in_str = False
                i += 1
                continue
            if line.startswith("//", i):
                break
            if line.startswith("/*", i):
                in_block += 1
                i += 2
                continue
            if ch == '"':
                in_str = True
            buf.append(ch)
            i += 1
        out.append("".join(buf))
    return "\n".join(out)

def has_non_test_pub_item(rs_text):
    cleaned = strip_comments_keep_lines(rs_text)
    lines = cleaned.splitlines()
    pub_re = re.compile(r"^\s*pub(?:\s*\([^)]*\))?\s+(?:async\s+|const\s+|unsafe\s+)*(?:fn|struct|enum|const|static|type|trait|mod|use|extern)\b")
    pending_cfg_test = False
    brace_depth = 0
    cfg_test_depth = None
    for line in lines:
        stripped = line.strip()
        if re.match(r"^#\[\s*cfg\s*\(\s*test\s*\)\s*\]", stripped):
            pending_cfg_test = True
            continue
        if stripped.startswith("#[") and pending_cfg_test:
            continue
        if cfg_test_depth is None:
            if pending_cfg_test:
                if "{" in line:
                    cfg_test_depth = brace_depth
                    pending_cfg_test = False
                elif ";" in line:
                    pending_cfg_test = False
                    brace_depth += line.count("{") - line.count("}")
                    continue
            elif pub_re.match(line):
                return True
        brace_depth += line.count("{") - line.count("}")
        if cfg_test_depth is not None and brace_depth <= cfg_test_depth:
            cfg_test_depth = None
    return False

def has_whole_file_cfg_test(rs_text):
    cleaned = strip_comments_keep_lines(rs_text)
    return bool(re.match(r"^\s*#!\[\s*cfg\s*\(\s*test\s*\)\s*\]", cleaned))

def verify_test_only_parent_guards(rel_path):
    target_path = pathlib.PurePosixPath(rel_path)
    basename = target_path.name
    stem = target_path.stem
    if basename in ("lib.rs", "main.rs"):
        return False, f"test_only_source_files entry {rel_path} is {basename} and lacks leading #![cfg(test)] inner attribute"
    if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", stem):
        return False, f"test_only_source_files entry {rel_path} has non-identifier stem {stem!r} and lacks leading #![cfg(test)] inner attribute"
    crate_match = re.match(r"^programs/rust/([^/]+)/src/", rel_path)
    if not crate_match:
        return False, f"test_only_source_files entry {rel_path} is outside programs/rust/<crate>/src/"
    crate_src_prefix = f"programs/rust/{crate_match.group(1)}/src/"

    def decode_rust_escaped_str(raw_body):
        out = []
        i = 0
        n = len(raw_body)
        while i < n:
            ch = raw_body[i]
            if ch != "\\":
                out.append(ch)
                i += 1
                continue
            i += 1
            if i >= n:
                return None
            esc = raw_body[i]
            if esc in ('"', "\\", "'"):
                out.append(esc)
                i += 1
            elif esc == "n":
                out.append("\n")
                i += 1
            elif esc == "r":
                out.append("\r")
                i += 1
            elif esc == "t":
                out.append("\t")
                i += 1
            elif esc == "0":
                out.append("\0")
                i += 1
            elif esc == "x" and i + 2 < n:
                try:
                    out.append(chr(int(raw_body[i + 1 : i + 3], 16)))
                except ValueError:
                    return None
                i += 3
            elif esc == "u" and i + 1 < n and raw_body[i + 1] == "{":
                close_brace = raw_body.find("}", i + 2)
                if close_brace == -1:
                    return None
                hex_digits = raw_body[i + 2 : close_brace].replace("_", "")
                try:
                    out.append(chr(int(hex_digits, 16)))
                except ValueError:
                    return None
                i = close_brace + 1
            elif esc in ("\n", "\r"):
                i += 1
                while i < n and raw_body[i] in (" ", "\t", "\n", "\r"):
                    i += 1
            else:
                return None
        return "".join(out)

    raw_str_open_re = re.compile(r'(?:br|rb|cr|rc|r)(#*)"')
    std_str_open_re = re.compile(r'[bc]?"')
    byte_char_re = re.compile(r"b'(?:\\x[0-9a-fA-F]{2}|\\.|[^'\\\r\n])'")
    lifetime_re = re.compile(r"'(?:r#)?[^\W0-9]\w*(?!')")
    char_lit_re = re.compile(r"'(?:\\u\{[0-9a-fA-F_]+\}|\\x[0-9a-fA-F]{2}|\\.|[^'\\\r\n])'")
    num_lit_re = re.compile(r"[0-9][0-9A-Za-z_]*")
    ident_re = re.compile(r"(?:r#)?[^\W0-9]\w*")

    def tokenize_rust(src):
        tokens = []
        i = 0
        n = len(src)
        while i < n:
            c = src[i]
            if c.isspace():
                i += 1
                continue
            if src.startswith("//", i):
                nl = src.find("\n", i + 2)
                i = n if nl == -1 else nl + 1
                continue
            if src.startswith("/*", i):
                depth = 1
                i += 2
                while i < n and depth > 0:
                    if src.startswith("/*", i):
                        depth += 1
                        i += 2
                    elif src.startswith("*/", i):
                        depth -= 1
                        i += 2
                    else:
                        i += 1
                if depth != 0:
                    return None
                continue
            m_raw = raw_str_open_re.match(src, i)
            if m_raw:
                hashes = '"' + ("#" * len(m_raw.group(1)))
                body_start = m_raw.end()
                close_pos = src.find(hashes, body_start)
                if close_pos == -1:
                    return None
                tokens.append(("str", src[body_start:close_pos], False))
                i = close_pos + len(hashes)
                continue
            m_std = std_str_open_re.match(src, i)
            if m_std:
                body_start = m_std.end()
                j = body_start
                closed = False
                while j < n:
                    if src[j] == "\\":
                        if j + 1 >= n:
                            return None
                        j += 2
                        continue
                    if src[j] == '"':
                        closed = True
                        break
                    j += 1
                if not closed:
                    return None
                raw_body = src[body_start:j]
                tokens.append(("str", decode_rust_escaped_str(raw_body), "\\" in raw_body))
                i = j + 1
                continue
            if c == "b" and i + 1 < n and src[i + 1] == "'":
                m_bc = byte_char_re.match(src, i)
                if not m_bc:
                    return None
                tokens.append(("char", "", False))
                i = m_bc.end()
                continue
            if c == "'":
                m_lt = lifetime_re.match(src, i)
                if m_lt:
                    tokens.append(("lifetime", m_lt.group(0), False))
                    i = m_lt.end()
                    continue
                m_ch = char_lit_re.match(src, i)
                if not m_ch:
                    return None
                tokens.append(("char", "", False))
                i = m_ch.end()
                continue
            m_num = num_lit_re.match(src, i)
            if m_num:
                tokens.append(("num", m_num.group(0), False))
                i = m_num.end()
                continue
            m_id = ident_re.match(src, i)
            if m_id:
                tokens.append(("ident", m_id.group(0), False))
                i = m_id.end()
                continue
            if src.startswith("!=", i):
                tokens.append(("punct", "!=", False))
                i += 2
                continue
            tokens.append(("punct", c, False))
            i += 1
        return tokens

    def collect_balanced_tokens(toks, open_idx):
        pairs = {"(": ")", "[": "]", "{": "}"}
        opener = toks[open_idx][1]
        closer = pairs[opener]
        depth = 1
        j = open_idx + 1
        n_toks = len(toks)
        while j < n_toks and depth > 0:
            if toks[j][0] == "punct":
                if toks[j][1] == opener:
                    depth += 1
                elif toks[j][1] == closer:
                    depth -= 1
                    if depth == 0:
                        return toks[open_idx + 1 : j], j + 1
            j += 1
        return None, n_toks

    def is_cfg_test_attr(attr_toks):
        return [
            (k, v.removeprefix("r#") if k == "ident" else v)
            for k, v, _ in attr_toks
        ] == [("ident", "cfg"), ("punct", "("), ("ident", "test"), ("punct", ")")]

    def extract_attr_path_literal(attr_toks):
        if len(attr_toks) != 3:
            return None
        k0, v0, _ = attr_toks[0]
        k1, v1, _ = attr_toks[1]
        k2, v2, esc2 = attr_toks[2]
        if (
            k0 == "ident"
            and v0.removeprefix("r#") == "path"
            and k1 == "punct"
            and v1 == "="
            and k2 == "str"
            and not esc2
            and v2 is not None
            and "\n" not in v2
            and "\r" not in v2
        ):
            return v2
        return None

    def attr_mentions_path_ident(attr_toks):
        return any(k == "ident" and v.removeprefix("r#") == "path" for k, v, _ in attr_toks)

    def attr_mentions_basename(attr_toks):
        return any(
            k == "str" and (v is None or basename in v or path_targets_file(v))
            for k, v, _ in attr_toks
        )

    def path_targets_file(attr_val):
        if attr_val is None:
            return False
        norm = attr_val.replace("\\", "/")
        return norm == basename or norm.endswith("/" + basename)

    guarded_refs = 0
    unguarded_refs = []
    include_refs = []

    for candidate in sorted(tracked_files):
        if candidate == rel_path or not candidate.startswith(crate_src_prefix) or not candidate.endswith(".rs"):
            continue
        full = project_root / candidate
        if not full.is_file():
            continue
        tokens = tokenize_rust(full.read_text(encoding="utf-8"))
        if tokens is None:
            unguarded_refs.append(f"{candidate}:lex_error")
            continue

        file_has_bad_include = False
        n_toks = len(tokens)
        for k_idx, (t_kind, t_val, _) in enumerate(tokens):
            if t_kind == "ident" and t_val.removeprefix("r#") in ("include", "include_str", "include_bytes"):
                if k_idx + 1 < n_toks and tokens[k_idx + 1][:2] == ("punct", "!"):
                    if k_idx + 2 >= n_toks or tokens[k_idx + 2][0] != "punct" or tokens[k_idx + 2][1] not in ("(", "[", "{"):
                        include_refs.append(candidate)
                        file_has_bad_include = True
                        break
                    inc_inner, _ = collect_balanced_tokens(tokens, k_idx + 2)
                    if inc_inner is None:
                        include_refs.append(candidate)
                        file_has_bad_include = True
                        break
                    if inc_inner and inc_inner[-1][:2] == ("punct", ","):
                        inc_inner = inc_inner[:-1]
                    if (
                        len(inc_inner) != 1
                        or inc_inner[0][0] != "str"
                        or inc_inner[0][2]
                        or inc_inner[0][1] is None
                        or path_targets_file(inc_inner[0][1])
                        or basename in inc_inner[0][1]
                    ):
                        include_refs.append(candidate)
                        file_has_bad_include = True
                        break
        if file_has_bad_include:
            continue

        decoded_basename_hits = sum(
            1
            for t_kind, t_val, _ in tokens
            if t_kind == "str" and (t_val is None or basename in t_val or path_targets_file(t_val))
        )
        mod_stem_hits = sum(
            1
            for k_idx in range(n_toks - 1)
            if tokens[k_idx][:2] == ("ident", "mod")
            and tokens[k_idx + 1][0] == "ident"
            and tokens[k_idx + 1][1].removeprefix("r#") == stem
        )

        path_guarded_count = 0
        ident_guarded_count = 0
        pending_attrs = []
        idx = 0
        while idx < n_toks:
            # Inner attribute #![...]
            if (
                tokens[idx][:2] == ("punct", "#")
                and idx + 2 < n_toks
                and tokens[idx + 1][:2] == ("punct", "!")
                and tokens[idx + 2][:2] == ("punct", "[")
            ):
                inner_attr, next_idx = collect_balanced_tokens(tokens, idx + 2)
                if inner_attr is None:
                    unguarded_refs.append(f"{candidate}:unclosed_inner_attr")
                    break
                if attr_mentions_path_ident(inner_attr) or attr_mentions_basename(inner_attr):
                    unguarded_refs.append(f"{candidate}:inner_path_attr")
                idx = next_idx
                continue

            # Outer attribute #[...]
            if (
                tokens[idx][:2] == ("punct", "#")
                and idx + 1 < n_toks
                and tokens[idx + 1][:2] == ("punct", "[")
            ):
                outer_attr, next_idx = collect_balanced_tokens(tokens, idx + 1)
                if outer_attr is None:
                    unguarded_refs.append(f"{candidate}:unclosed_attr")
                    break
                pending_attrs.append(outer_attr)
                idx = next_idx
                continue

            # Check optional visibility `pub` or `pub(...)` before `mod <ident>;`
            vis_end = idx
            if tokens[vis_end][:2] == ("ident", "pub"):
                vis_end += 1
                if vis_end < n_toks and tokens[vis_end][:2] == ("punct", "("):
                    vis_inner, after_vis = collect_balanced_tokens(tokens, vis_end)
                    if vis_inner is None:
                        unguarded_refs.append(f"{candidate}:unclosed_vis")
                        break
                    vis_end = after_vis

            is_mod_semi = (
                vis_end + 2 < n_toks
                and tokens[vis_end][:2] == ("ident", "mod")
                and tokens[vis_end + 1][0] == "ident"
                and tokens[vis_end + 2][:2] == ("punct", ";")
            )

            if pending_attrs or is_mod_semi:
                has_cfg_test = any(is_cfg_test_attr(a) for a in pending_attrs)
                extracted_paths = [extract_attr_path_literal(a) for a in pending_attrs]
                ambiguous_path_attr = any(
                    attr_mentions_path_ident(a) and pv is None
                    for a, pv in zip(pending_attrs, extracted_paths)
                )
                any_path_attr = any(pv is not None for pv in extracted_paths) or ambiguous_path_attr
                matching_path_attrs = sum(1 for pv in extracted_paths if path_targets_file(pv))
                targets_by_path = matching_path_attrs > 0
                unrecognized_attr_mention = any(
                    attr_mentions_basename(a) and not path_targets_file(pv)
                    for a, pv in zip(pending_attrs, extracted_paths)
                )

                if ambiguous_path_attr or unrecognized_attr_mention:
                    unguarded_refs.append(f"{candidate}:attr_violation")
                elif is_mod_semi:
                    mod_ident = tokens[vis_end + 1][1].removeprefix("r#")
                    if targets_by_path and matching_path_attrs == 1:
                        if has_cfg_test:
                            guarded_refs += 1
                            path_guarded_count += 1
                            if mod_ident == stem:
                                ident_guarded_count += 1
                        else:
                            unguarded_refs.append(f"{candidate}:unguarded_path_mod")
                    elif not any_path_attr and mod_ident == stem:
                        if has_cfg_test:
                            guarded_refs += 1
                            ident_guarded_count += 1
                        else:
                            unguarded_refs.append(f"{candidate}:unguarded_ident_mod")
                    elif targets_by_path:
                        unguarded_refs.append(f"{candidate}:duplicate_path_attr")
                elif targets_by_path:
                    unguarded_refs.append(f"{candidate}:path_on_non_mod")

                pending_attrs = []
                if is_mod_semi:
                    idx = vis_end + 3
                    continue

            idx += 1

        if any(attr_mentions_basename(a) or attr_mentions_path_ident(a) for a in pending_attrs):
            unguarded_refs.append(f"{candidate}:eof")
        if decoded_basename_hits != path_guarded_count:
            unguarded_refs.append(f"{candidate}:basename_count_mismatch")
        if mod_stem_hits != ident_guarded_count:
            unguarded_refs.append(f"{candidate}:mod_stem_count_mismatch")

    if include_refs:
        return False, f"test_only_source_files entry {rel_path} is referenced via include! in {', '.join(include_refs)}"
    if unguarded_refs:
        return False, f"test_only_source_files entry {rel_path} has unguarded mod/path reference(s): {', '.join(unguarded_refs)}"
    if guarded_refs == 0:
        return False, f"test_only_source_files entry lacks leading #![cfg(test)] or parent #[cfg(test)] mod/path declaration: {rel_path}"
    return True, ""

# Validate test_only_source_files exist, are tracked, and are strictly
# whole-file #![cfg(test)] or exclusively included via parent #[cfg(test)].
test_only_list = policy["test_only_source_files"]
test_only = set(test_only_list)
for rel_path in test_only_list:
    if rel_path not in tracked_files:
        fail(f"test_only_source_files entry is not a tracked Git file: {rel_path}")
    full = project_root / rel_path
    if not full.is_file():
        fail(f"test_only_source_files entry does not exist as a regular file: {rel_path}")
    rs_text = full.read_text(encoding="utf-8")
    if not has_whole_file_cfg_test(rs_text):
        ok, err_msg = verify_test_only_parent_guards(rel_path)
        if not ok:
            fail(err_msg)
        if has_non_test_pub_item(rs_text):
            fail(f"test_only_source_files entry contains non-test pub item(s): {rel_path}")

# Validate scopes for uniqueness, package/path membership, tracked targets, and
# cross-crate constraints.
seen_scopes = {}
file_to_scope = {}
for sc in policy["scopes"]:
    sid = sc["scope_id"]
    pkg = sc["package"]
    if sid in seen_scopes:
        fail(f"duplicate scope_id in mutation policy: {sid!r}")
    seen_scopes[sid] = sc
    expected_prefix = f"programs/rust/{pkg}/src/"
    for rel_path in sc["files"]:
        if not rel_path.startswith(expected_prefix):
            fail(f"scope {sid} (package {pkg}) lists file outside {expected_prefix}: {rel_path}")
        if rel_path not in tracked_files:
            fail(f"scope {sid} file is not a tracked Git file: {rel_path}")
        full = project_root / rel_path
        if not full.is_file():
            fail(f"scope {sid} file does not exist as a regular file: {rel_path}")
        if rel_path in test_only:
            fail(f"file listed in both test_only_source_files and scope {sid}: {rel_path}")
        if rel_path in file_to_scope:
            fail(f"file mapped to multiple scopes ({file_to_scope[rel_path]}, {sid}): {rel_path}")
        file_to_scope[rel_path] = sid
    for tgt in sc["test_targets"]:
        tgt_rel = f"programs/rust/{pkg}/tests/{tgt}.rs"
        if tgt_rel not in tracked_files or not (project_root / tgt_rel).is_file():
            fail(f"scope {sid} test_target {tgt!r} missing tracked file: {tgt_rel}")
    if sc.get("include_workspace_cli_tests", False):
        if pkg != "powsec-core":
            fail(f"scope {sid} sets include_workspace_cli_tests=true but package is {pkg!r} (must be 'powsec-core')")
        cli_tgt_rel = "programs/rust/powsec-cli/tests/cli_integration.rs"
        if cli_tgt_rel not in tracked_files or not (project_root / cli_tgt_rel).is_file():
            fail(f"scope {sid} sets include_workspace_cli_tests=true but missing tracked file: {cli_tgt_rel}")

# Verify complete coverage of all tracked Rust source files under programs/rust/*/src/.
tracked_rs = sorted(
    p
    for p in tracked_files
    if re.match(r"^programs/rust/[^/]+/src/.+\.rs$", p)
)
unmapped = [p for p in tracked_rs if p not in test_only and p not in file_to_scope]
if unmapped:
    fail(
        "unmapped tracked Rust source file(s) under programs/rust/*/src/: "
        + ", ".join(unmapped)
        + ". Add them to configuration/mutation-policy.json."
    )

selected = None
if requested_scope:
    if requested_scope not in seen_scopes:
        fail(f"unknown mutation scope: {requested_scope}")
    selected = seen_scopes[requested_scope]

print(json.dumps({
    "policy_sha256": policy_sha256,
    "previous_release_tag": policy["previous_release_tag"],
    "default_test_tool": policy["default_test_tool"],
    "default_workers": policy["default_workers"],
    "default_build_jobs": policy["default_build_jobs"],
    "default_test_threads": policy["default_test_threads"],
    "build_timeout_seconds": policy["build_timeout_seconds"],
    "test_timeout_seconds": policy["test_timeout_seconds"],
    "test_only_source_files": sorted(test_only),
    "all_production_files": sorted(file_to_scope.keys()),
    "scope": selected,
}))
PY
); then
    policy_err=$(cat "$policy_err_file" 2>/dev/null || true)
    rm -f "$policy_err_file"
    fail_stage "policy" "${policy_err:-mutation policy validation failed}"
fi
rm -f "$policy_err_file"

# Parse validated policy JSON without process substitution so every Python error fails closed.
read_policy_scalar() {
    python3 -c 'import json, sys; d = json.loads(sys.argv[1]); print(d[sys.argv[2]])' "$policy_info" "$1"
}

policy_sha256=$(read_policy_scalar policy_sha256) || fail_stage "policy" "failed to read policy_sha256"
previous_release_tag=$(read_policy_scalar previous_release_tag) || fail_stage "policy" "failed to read previous_release_tag"
default_test_tool=$(read_policy_scalar default_test_tool) || fail_stage "policy" "failed to read default_test_tool"
default_workers=$(read_policy_scalar default_workers) || fail_stage "policy" "failed to read default_workers"
default_build_jobs=$(read_policy_scalar default_build_jobs) || fail_stage "policy" "failed to read default_build_jobs"
default_test_threads=$(read_policy_scalar default_test_threads) || fail_stage "policy" "failed to read default_test_threads"
build_timeout_seconds=$(read_policy_scalar build_timeout_seconds) || fail_stage "policy" "failed to read build_timeout_seconds"
test_timeout_seconds=$(read_policy_scalar test_timeout_seconds) || fail_stage "policy" "failed to read test_timeout_seconds"

qualification_mode="focused"
if [ "$mode_workspace" -eq 1 ]; then
    qualification_mode="workspace"
elif [ "$changed_since_given" -eq 0 ]; then
    changed_since_ref="$previous_release_tag"
fi

base_sha=""
if [ "$mode_workspace" -eq 0 ]; then
    if [ "$head_sha" = "unknown" ]; then
        fail_stage "changed-since" "cannot resolve HEAD commit SHA"
    fi
    if ! base_sha=$(git -C "$project_root" rev-parse --verify "${changed_since_ref}^{commit}" 2>/dev/null); then
        fail_stage "changed-since" "invalid --changed-since commit ref: $changed_since_ref"
    fi
    if [ "$base_sha" = "$head_sha" ]; then
        fail_stage "changed-since" "--changed-since ref resolves to HEAD ($head_sha); strict ancestor required"
    fi
    if ! git -C "$project_root" merge-base --is-ancestor "$base_sha" "$head_sha"; then
        fail_stage "changed-since" "--changed-since ref $changed_since_ref ($base_sha) is not a strict ancestor of HEAD ($head_sha)"
    fi
fi

scope_package=""
scope_test_tool="$default_test_tool"
scope_timeout="$test_timeout_seconds"
scope_include_lib="false"
scope_include_bin="false"
scope_include_workspace_cli_tests="false"
declare -a scope_files=()
declare -a scope_rel_files=()
declare -a scope_test_targets=()

if [ -n "$scope_id" ]; then
    scope_scalars=$(python3 - "$policy_info" <<'PY'
import json
import sys

sc = json.loads(sys.argv[1])["scope"]
print(sc["package"])
print(sc["test_tool"])
print(sc["timeout_seconds"])
print("true" if sc["include_lib_tests"] else "false")
print("true" if sc["include_bin_tests"] else "false")
print("true" if sc.get("include_workspace_cli_tests", False) else "false")
PY
) || fail_stage "policy" "failed to extract scope metadata for $scope_id"
    scope_scalar_lines=()
    while IFS= read -r line; do
        scope_scalar_lines+=("$line")
    done <<< "$scope_scalars"
    if [ "${#scope_scalar_lines[@]}" -ne 6 ]; then
        fail_stage "policy" "unexpected scope metadata line count for $scope_id"
    fi
    scope_package="${scope_scalar_lines[0]}"
    scope_test_tool="${scope_scalar_lines[1]}"
    scope_timeout="${scope_scalar_lines[2]}"
    scope_include_lib="${scope_scalar_lines[3]}"
    scope_include_bin="${scope_scalar_lines[4]}"
    scope_include_workspace_cli_tests="${scope_scalar_lines[5]}"

    scope_files_raw=$(python3 -c 'import json,sys; [print(x) for x in json.loads(sys.argv[1])["scope"]["files"]]' "$policy_info") || fail_stage "policy" "failed to extract scope files for $scope_id"
    while IFS= read -r f; do
        [ -n "$f" ] || continue
        scope_files+=("$f")
        scope_rel_files+=("${f#programs/rust/}")
    done <<< "$scope_files_raw"

    scope_targets_raw=$(python3 -c 'import json,sys; [print(x) for x in json.loads(sys.argv[1])["scope"]["test_targets"]]' "$policy_info") || fail_stage "policy" "failed to extract scope test_targets for $scope_id"
    while IFS= read -r t; do
        [ -n "$t" ] || continue
        scope_test_targets+=("$t")
    done <<< "$scope_targets_raw"
fi

effective_test_tool="$default_test_tool"
if [ -n "$scope_id" ]; then
    effective_test_tool="$scope_test_tool"
fi
effective_workers="${CARGO_MUTANTS_JOBS:-$default_workers}"
effective_build_jobs="${CARGO_BUILD_JOBS:-$default_build_jobs}"
effective_test_threads="${RUST_TEST_THREADS:-$default_test_threads}"
effective_rayon_threads="${RAYON_NUM_THREADS:-$effective_test_threads}"

validate_positive_int() {
    case "$2" in
        ''|*[!0-9]*|0)
            fail_stage "policy" "$1 must be a positive integer, got '$2'"
            ;;
    esac
}
validate_positive_int "workers" "$effective_workers"
validate_positive_int "build_jobs" "$effective_build_jobs"
validate_positive_int "test_threads" "$effective_test_threads"
validate_positive_int "rayon_num_threads" "$effective_rayon_threads"

export CARGO_BUILD_JOBS="$effective_build_jobs"
export RUST_TEST_THREADS="$effective_test_threads"
export RAYON_NUM_THREADS="$effective_rayon_threads"

declare -a all_rel_files=()
if [ "$mode_workspace" -eq 0 ] && [ -z "$scope_id" ]; then
    all_files_raw=$(python3 -c 'import json,sys; [print(x) for x in json.loads(sys.argv[1])["all_production_files"]]' "$policy_info") || fail_stage "policy" "failed to extract production file list"
    while IFS= read -r f; do
        [ -n "$f" ] || continue
        all_rel_files+=("${f#programs/rust/}")
    done <<< "$all_files_raw"
fi

if [ -n "$scope_id" ]; then
    selected_files_json=$(python3 -c 'import json,sys; print(json.dumps(sorted(json.loads(sys.argv[1])["scope"]["files"])))' "$policy_info") || fail_stage "policy" "failed to serialize selected scope files"
else
    selected_files_json=$(python3 -c 'import json,sys; print(json.dumps(sorted(json.loads(sys.argv[1])["all_production_files"])))' "$policy_info") || fail_stage "policy" "failed to serialize selected production files"
fi

# Helper: build nextest filterset expression for cross-crate powsec-core + powsec-cli runs.
build_cross_crate_filterset() {
    local expr=""
    local parts=()
    if [ "$scope_include_lib" = "true" ]; then
        parts+=("kind(lib)")
    fi
    if [ "$scope_include_bin" = "true" ]; then
        parts+=("kind(bin)")
    fi
    for tgt in "${scope_test_targets[@]+"${scope_test_targets[@]}"}"; do
        parts+=("binary($tgt)")
    done
    if [ "${#parts[@]}" -gt 0 ]; then
        local joined=""
        for p in "${parts[@]}"; do
            if [ -z "$joined" ]; then
                joined="$p"
            else
                joined="$joined | $p"
            fi
        done
        expr="package(powsec-core) & ($joined) | package(powsec-cli) & binary(cli_integration)"
    else
        expr="package(powsec-cli) & binary(cli_integration)"
    fi
    printf '%s' "$expr"
}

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
    if [ "$mode_workspace" -eq 1 ]; then
        list_args+=(--workspace)
    else
        patch_file="$plan_tmp/diff.patch"
        if [ -n "$scope_id" ]; then
            git -C "$rust_root" diff --relative --no-ext-diff --no-textconv --no-renames \
                --src-prefix=a/ --dst-prefix=b/ "$base_sha" "$head_sha" -- "${scope_rel_files[@]}" > "$patch_file"
            list_args+=(--package "$scope_package")
            for rf in "${scope_rel_files[@]}"; do
                list_args+=(-f "$rf")
            done
        else
            git -C "$rust_root" diff --relative --no-ext-diff --no-textconv --no-renames \
                --src-prefix=a/ --dst-prefix=b/ "$base_sha" "$head_sha" -- "${all_rel_files[@]}" > "$patch_file"
            for rf in "${all_rel_files[@]}"; do
                list_args+=(-f "$rf")
            done
        fi
        if [ ! -s "$patch_file" ]; then
            printf 'mode=plan qualification_mode=%s changed_since=%s base_sha=%s head_sha=%s' "$qualification_mode" "$changed_since_ref" "$base_sha" "$head_sha"
            if [ -n "$scope_id" ]; then
                printf ' scope=%s test_tool=%s include_workspace_cli_tests=%s' "$scope_id" "$effective_test_tool" "$scope_include_workspace_cli_tests"
            fi
            printf ' workers=%s build_jobs=%s test_threads=%s total_mutants=0 (empty diff)\n' "$effective_workers" "$effective_build_jobs" "$effective_test_threads"
            exit 0
        fi
        list_args+=(--in-diff "$patch_file")
    fi

    "${list_args[@]}" -- --locked > "$plan_tmp/mutants.json"
    python3 - "$plan_tmp/mutants.json" "$qualification_mode" "$changed_since_ref" "$base_sha" "$head_sha" "$scope_id" \
        "$effective_test_tool" "$scope_include_workspace_cli_tests" "$effective_workers" "$effective_build_jobs" "$effective_test_threads" <<'PY'
import collections
import json
import sys

(
    mutants_file,
    qmode,
    ref,
    base_sha,
    head_sha,
    scope_id,
    test_tool,
    include_cli,
    workers,
    build_jobs,
    test_threads,
) = sys.argv[1:12]
try:
    with open(mutants_file, encoding="utf-8") as catalog:
        # A file with no mutation sites can produce no stdout, not even [].
        items = json.loads(catalog.read().strip() or "[]")
except (OSError, ValueError) as exc:
    sys.exit(f"invalid mutant catalog: {exc}")
if not isinstance(items, list) or not all(
    isinstance(item, dict) and isinstance(item.get("file"), str) for item in items
):
    sys.exit("mutant catalog must be a JSON array of objects with file paths")
counts = collections.Counter(item["file"] for item in items)
header = f"mode=plan qualification_mode={qmode}"
if ref:
    header += f" changed_since={ref} base_sha={base_sha}"
header += f" head_sha={head_sha}"
if scope_id:
    header += f" scope={scope_id}"
header += f" test_tool={test_tool} include_workspace_cli_tests={include_cli}"
header += f" workers={workers} build_jobs={build_jobs} test_threads={test_threads}"
header += f" total_mutants={len(items)}"
print(header)
for path in sorted(counts):
    print(f"  {counts[path]:5d}  {path}")
PY
    exit 0
fi

if [ "$mode_workspace" -eq 0 ]; then
    filter_args+=(--changed-since "$base_sha")
    if [ -n "$scope_id" ]; then
        filter_args+=(--scope "$scope_id")
    fi
fi

if [ "$head_sha" = unknown ] || [ "$head_tree_sha" = unknown ] || [ -n "$dirty_output" ]; then
    dirty=true
    if [ "$allow_dirty" != 1 ]; then
        fail_stage "dirty-worktree" "working tree has uncommitted or untracked changes; commit candidate first (or set CHECK_DEEP_ALLOW_DIRTY=1 for local pre-commit debugging)"
    fi
fi

if [ "$skip_check_full" -eq 0 ]; then
    stage="check-full"
    "$script_dir/check-full.sh" < /dev/null
else
    stage="skip-check-full"
    if ! python3 - "$full_summary_path" "$head_sha" <<'PY'
import json
import os
import sys

summary_path, head_sha = sys.argv[1:3]
if not os.path.isfile(summary_path):
    print(f"error: --skip-check-full requires existing {summary_path}", file=sys.stderr)
    sys.exit(1)
try:
    data = json.load(open(summary_path, encoding="utf-8"))
except Exception as exc:
    print(f"error: --skip-check-full could not parse {summary_path}: {exc}", file=sys.stderr)
    sys.exit(1)
if not isinstance(data, dict):
    print(f"error: --skip-check-full summary must be a JSON object: {summary_path}", file=sys.stderr)
    sys.exit(1)
if data.get("lane") != "full" or data.get("status") != "passed":
    print(f"error: --skip-check-full requires lane='full' and status='passed' in {summary_path}", file=sys.stderr)
    sys.exit(1)
if data.get("reviewed_head") != head_sha:
    print(
        f"error: --skip-check-full summary reviewed_head ({data.get('reviewed_head')!r}) does not match HEAD ({head_sha!r})",
        file=sys.stderr,
    )
    sys.exit(1)
PY
    then
        fail_stage "skip-check-full" "--skip-check-full requires a passed full-summary.json matching HEAD ($head_sha) at $full_summary_path"
    fi
    step "skipping check-full.sh (verified passed full receipt for HEAD $head_sha)"
fi
stage="mutants"

step "cargo mutants ($qualification_mode${scope_id:+, scope=$scope_id}, test_tool=$effective_test_tool, workers=$effective_workers, build_jobs=$effective_build_jobs, test_threads=$effective_test_threads)"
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
git -C "$work_root/project" fetch -q --no-tags "$project_root" HEAD \
    "refs/tags/$previous_release_tag:refs/tags/$previous_release_tag"
tested_tree_sha=$(git -C "$work_root/project" rev-parse 'HEAD^{tree}')
if [ "$tested_tree_sha" != "$head_tree_sha" ]; then
    dirty=true
    if [ "$allow_dirty" != 1 ]; then
        fail_stage "tree-mismatch" "copied mutation inputs do not match the reviewed Git tree"
    fi
fi

scope_targets_csv=""
if [ "${#scope_test_targets[@]}" -gt 0 ]; then
    scope_targets_csv=$(IFS=,; printf '%s' "${scope_test_targets[*]}")
fi

# Emit a clean passed receipt when diff-scoped or scoped runs select zero mutants.
emit_zero_mutant_pass() {
    python3 - "$summary_path.run.$$" "$binding_path" "$head_sha" "$head_tree_sha" "$tested_tree_sha" \
        "$dirty" "$work_root" "$qualification_mode" "$scope_id" "$changed_since_ref" "$base_sha" \
        "$scope_package" "$effective_test_tool" "$scope_targets_csv" \
        "$scope_include_workspace_cli_tests" "$effective_workers" "$effective_build_jobs" \
        "$effective_test_threads" "$effective_rayon_threads" \
        "$policy_sha256" "$selected_files_json" \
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
    include_cli,
    workers,
    build_jobs,
    test_threads,
    rayon_threads,
    policy_sha256,
    selected_files_json,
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
    "policy_sha256": policy_sha256,
    "selected_files": json.loads(selected_files_json),
    "filters": filters,
    "qualification_mode": qmode,
    "scope_id": scope_id or None,
    "changed_since_ref": ref or None,
    "changed_since_sha": base_sha or None,
    "skipped_zero_in_diff": True,
    "baseline_executed": False,
    "package": pkg or None,
    "test_tool": test_tool or None,
    "test_targets": [t for t in targets_csv.split(",") if t],
    "include_workspace_cli_tests": include_cli == "true",
    "workers": int(workers),
    "build_jobs": int(build_jobs),
    "test_threads": int(test_threads),
    "rayon_num_threads": int(rayon_threads),
    "expected_mutant_count": 0,
    "observed_mutant_count": 0,
    "catalog_bijection_ok": True,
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
print("cargo-mutants summary: skipped_zero_in_diff=true, baseline_executed=false, total_mutants=0")
PY
    stage="cleanup"
    if rm -rf "$work_root"; then
        work_root=""
        mv -f "$summary_path.run.$$" "$summary_path"
        summary_written=1
    else
        rm -f "$summary_path.run.$$"
        fail_stage "cleanup" "mutation workspace cleanup failed"
    fi
    step "check-deep passed (zero mutants in diff)"
    exit 0
}

patch_file=""
expected_catalog_path="$work_root/expected-catalog.json"
declare -a mutants_cmd_args=()
declare -a mutants_test_args=(--locked)
declare -a list_check_args=(
    cargo mutants --list --json
    --manifest-path "$work_root/project/programs/rust/Cargo.toml"
)

if [ "$effective_test_tool" = "nextest" ]; then
    mutants_test_args+=(--test-threads "$effective_test_threads")
fi

if [ "$mode_workspace" -eq 0 ]; then
    patch_file="$work_root/diff.patch"
    if [ -n "$scope_id" ]; then
        git -C "$rust_root" diff --relative --no-ext-diff --no-textconv --no-renames \
            --src-prefix=a/ --dst-prefix=b/ "$base_sha" "$head_sha" -- "${scope_rel_files[@]}" > "$patch_file"
        if [ ! -s "$patch_file" ]; then
            emit_zero_mutant_pass
        fi
        list_check_args+=(--package "$scope_package")
        mutants_cmd_args+=(--package "$scope_package")
        for rf in "${scope_rel_files[@]}"; do
            mutants_cmd_args+=(-f "$rf")
            list_check_args+=(-f "$rf")
        done
        list_check_args+=(--in-diff "$patch_file")
        mutants_cmd_args+=(
            --test-workspace false
            --test-tool "$effective_test_tool"
            --in-diff "$patch_file"
            --timeout "$scope_timeout"
            --build-timeout "$build_timeout_seconds"
            --jobserver-tasks "$effective_build_jobs"
            -j "$effective_workers"
        )
        if [ "$scope_include_workspace_cli_tests" = "true" ]; then
            mutants_cmd_args+=(--test-package powsec-core --test-package powsec-cli)
            if [ "$effective_test_tool" = "nextest" ]; then
                cli_filterset=$(build_cross_crate_filterset)
                mutants_test_args+=(-E "$cli_filterset")
            fi
            # When test_tool=cargo with multiple --test-package entries, omit --test
            # so cargo test runs tests in both powsec-core and powsec-cli cleanly.
        else
            if [ "$scope_include_lib" = "true" ]; then
                mutants_test_args+=(--lib)
            fi
            if [ "$scope_include_bin" = "true" ]; then
                mutants_test_args+=(--bins)
            fi
            for tgt in "${scope_test_targets[@]+"${scope_test_targets[@]}"}"; do
                mutants_test_args+=(--test "$tgt")
            done
        fi
    else
        git -C "$rust_root" diff --relative --no-ext-diff --no-textconv --no-renames \
            --src-prefix=a/ --dst-prefix=b/ "$base_sha" "$head_sha" -- "${all_rel_files[@]}" > "$patch_file"
        if [ ! -s "$patch_file" ]; then
            emit_zero_mutant_pass
        fi
        for rf in "${all_rel_files[@]}"; do
            mutants_cmd_args+=(-f "$rf")
            list_check_args+=(-f "$rf")
        done
        list_check_args+=(--in-diff "$patch_file")
        mutants_cmd_args+=(
            --test-tool "$effective_test_tool"
            --in-diff "$patch_file"
            --timeout "$test_timeout_seconds"
            --build-timeout "$build_timeout_seconds"
            --jobserver-tasks "$effective_build_jobs"
            -j "$effective_workers"
        )
    fi
else
    list_check_args+=(--workspace)
    mutants_cmd_args+=(
        --workspace
        --test-tool "$effective_test_tool"
        --timeout "$test_timeout_seconds"
        --build-timeout "$build_timeout_seconds"
        --jobserver-tasks "$effective_build_jobs"
        -j "$effective_workers"
    )
fi

# Capture exact expected mutant catalog with the identical selectors before running.
if ! env -u CARGO_TARGET_DIR "${list_check_args[@]}" -- --locked > "$expected_catalog_path"; then
    fail_stage "mutants" "failed to capture expected mutant catalog via cargo mutants --list --json"
fi

selected_count=$(python3 - "$expected_catalog_path" <<'PY'
import json
import sys

try:
    with open(sys.argv[1], encoding="utf-8") as catalog:
        # Match --plan when cargo-mutants reports no mutation sites on stderr.
        items = json.loads(catalog.read().strip() or "[]")
except (OSError, ValueError) as exc:
    sys.exit(f"invalid expected-catalog.json: {exc}")
if not isinstance(items, list) or not all(
    isinstance(item, dict) and isinstance(item.get("file"), str) for item in items
):
    sys.exit("expected-catalog.json must be a JSON array of objects with file paths")
print(len(items))
PY
) || fail_stage "mutants" "expected mutant catalog is invalid JSON"

if [ "$selected_count" -eq 0 ]; then
    if [ "$mode_workspace" -eq 1 ]; then
        fail_stage "mutants" "expected mutant catalog is empty in --workspace mode"
    fi
    emit_zero_mutant_pass
fi

mkdir -p "$work_root/bin" "$work_root/test-tmp" "$work_root/project/.mutants-tmp"
real_cargo=$(command -v cargo)
scoped_nextest_accel=0
scoped_build_args_str=""
scoped_fast_build_args_str=""
scoped_unit_filter=""
scoped_integ_filter=""
scoped_rest_filter=""
if [ "$mode_workspace" -eq 0 ] && [ -n "$scope_id" ] && [ "$scope_include_workspace_cli_tests" != "true" ] && [ "$effective_test_tool" = "nextest" ]; then
    scoped_nextest_accel=1
    declare -a scoped_build_args=(--locked)
    declare -a scoped_fast_build_args=(--locked)
    if [ "$scope_include_lib" = "true" ]; then
        scoped_build_args+=(--lib)
        scoped_fast_build_args+=(--lib)
    fi
    if [ "$scope_include_bin" = "true" ]; then
        scoped_build_args+=(--bins)
        scoped_fast_build_args+=(--bins)
    fi
    for tgt in "${scope_test_targets[@]+"${scope_test_targets[@]}"}"; do
        scoped_build_args+=(--test "$tgt")
    done
    scoped_build_args_str=$(printf '%q ' "${scoped_build_args[@]}")
    if [ "$scope_include_lib" = "true" ]; then
        scoped_fast_build_args_str=$(printf '%q ' "${scoped_fast_build_args[@]}")
    fi
    declare -a unit_terms=()
    if [ "$scope_include_lib" = "true" ]; then
        for rf in "${scope_rel_files[@]}"; do
            stem="${rf##*/}"
            stem="${stem%.rs}"
            if [ "$stem" = "lib" ]; then
                unit_terms+=("test(/^tests::/)")
            elif [ "$stem" != "main" ]; then
                unit_terms+=("test(/^${stem}::/)")
            fi
        done
    fi
    unit_disj=""
    for term in "${unit_terms[@]+"${unit_terms[@]}"}"; do
        if [ -z "$unit_disj" ]; then
            unit_disj="$term"
        else
            unit_disj="$unit_disj | $term"
        fi
    done
    if [ -n "$unit_disj" ]; then
        scoped_unit_filter="kind(lib) & ($unit_disj)"
    fi
    if [ "$scope_include_bin" = "true" ] || [ "${#scope_test_targets[@]}" -gt 0 ]; then
        scoped_integ_filter="kind(test) | kind(bin)"
    fi
    if [ -n "$scoped_unit_filter" ] && [ -n "$scoped_integ_filter" ]; then
        scoped_rest_filter="not (($scoped_unit_filter) | ($scoped_integ_filter))"
    elif [ -n "$scoped_unit_filter" ]; then
        scoped_rest_filter="not ($scoped_unit_filter)"
    elif [ -n "$scoped_integ_filter" ]; then
        scoped_rest_filter="not ($scoped_integ_filter)"
    fi
fi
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
if [ "$scoped_nextest_accel" -eq 1 ] && [ "\${1:-}" = "nextest" ] && [ "\${2:-}" = "run" ]; then
    has_no_run=0
    has_filter_expr=0
    for arg in "\$@"; do
        if [ "\$arg" = "--no-run" ]; then
            has_no_run=1
        elif [ "\$arg" = "-E" ] || [ "\$arg" = "--filter-expr" ]; then
            has_filter_expr=1
        fi
    done
    if [ "\$has_no_run" -eq 1 ] || [ "\$has_filter_expr" -eq 0 ]; then
        eval "extra_build_args=($scoped_build_args_str)"
        eval "fast_build_args=($scoped_fast_build_args_str)"
        declare -a pre_dash_args=()
        declare -a post_dash_args=()
        skip_next=0
        seen_dashdash=0
        for arg in "\$@"; do
            if [ "\$skip_next" -eq 1 ]; then
                skip_next=0
                continue
            fi
            if [ "\$seen_dashdash" -eq 0 ]; then
                if [ "\$arg" = "--" ]; then
                    seen_dashdash=1
                    post_dash_args+=("\$arg")
                    continue
                elif [ "\$arg" = "--locked" ] || [ "\$arg" = "--lib" ] || [ "\$arg" = "--bins" ]; then
                    continue
                elif [ "\$arg" = "--test" ]; then
                    skip_next=1
                    continue
                elif [[ "\$arg" == --test=* ]]; then
                    continue
                fi
                pre_dash_args+=("\$arg")
            else
                post_dash_args+=("\$arg")
            fi
        done
        declare -a full_target_args=("\${pre_dash_args[@]}" "\${extra_build_args[@]}" "\${post_dash_args[@]+"\${post_dash_args[@]}"}")
        declare -a unit_only_args=("\${pre_dash_args[@]}" "\${fast_build_args[@]}" "\${post_dash_args[@]+"\${post_dash_args[@]}"}")
        if [ "\$has_no_run" -eq 1 ]; then
            if [ -f "$work_root/baseline-tested" ] && [ -n "$scoped_unit_filter" ] && [ -n "$scoped_fast_build_args_str" ]; then
                "$real_cargo" "\${unit_only_args[@]}"
                exit \$?
            fi
            "$real_cargo" "\${full_target_args[@]}"
            exit \$?
        elif [ "\$has_filter_expr" -eq 0 ]; then
            if [ ! -f "$work_root/baseline-tested" ]; then
                "$real_cargo" "\${full_target_args[@]}"
                base_rc=\$?
                if [ "\$base_rc" -eq 0 ]; then
                    : > "$work_root/baseline-tested"
                fi
                exit "\$base_rc"
            elif [ -n "$scoped_rest_filter" ]; then
                if [ -n "$scoped_unit_filter" ] && [ -n "$scoped_fast_build_args_str" ]; then
                    "$real_cargo" "\${unit_only_args[@]}" --no-tests=pass -E "$scoped_unit_filter"
                    unit_rc=\$?
                    if [ "\$unit_rc" -ne 0 ]; then
                        exit "\$unit_rc"
                    fi
                fi
                if [ -n "$scoped_integ_filter" ]; then
                    "$real_cargo" "\${full_target_args[@]}" --no-tests=pass -E "$scoped_integ_filter"
                    integ_rc=\$?
                    if [ "\$integ_rc" -ne 0 ]; then
                        exit "\$integ_rc"
                    fi
                fi
                if [ -n "$scoped_fast_build_args_str" ]; then
                    "$real_cargo" "\${unit_only_args[@]}" --no-tests=pass -E "$scoped_rest_filter"
                else
                    "$real_cargo" "\${full_target_args[@]}" --no-tests=pass -E "$scoped_rest_filter"
                fi
                exit \$?
            fi
        fi
    fi
fi
"$real_cargo" "\$@"
EOF
chmod +x "$work_root/bin/cargo"

TMPDIR="$work_root/project/.mutants-tmp" \
CARGO="$work_root/bin/cargo" \
CARGO_BUILD_JOBS="$effective_build_jobs" \
RUST_TEST_THREADS="$effective_test_threads" \
RAYON_NUM_THREADS="$effective_rayon_threads" \
PATH="$work_root/bin:$PATH" \
env -u CARGO_TARGET_DIR -u PROJECT_SCAFFOLDER_FAST_SUMMARY -u PROJECT_SCAFFOLDER_FULL_SUMMARY -u PROJECT_SCAFFOLDER_MUTANTS_SUMMARY \
    cargo mutants \
    --manifest-path "$work_root/project/programs/rust/Cargo.toml" \
    --copy-target true \
    --baseline=run \
    -o "$work_root/out" \
    "${mutants_cmd_args[@]}" -- "${mutants_test_args[@]}" < /dev/null || mutants_rc=$?

analyze_rc=0
python3 - "$work_root/out/mutants.out/outcomes.json" "$expected_catalog_path" "$summary_path.run.$$" "$head_sha" "$mutants_rc" "$work_root" "$project_root" \
    "$binding_path" "$head_tree_sha" "$tested_tree_sha" "$dirty" \
    "$qualification_mode" "$scope_id" "$changed_since_ref" "$base_sha" \
    "$scope_package" "$effective_test_tool" "$scope_targets_csv" \
    "$scope_include_workspace_cli_tests" "$effective_workers" "$effective_build_jobs" \
    "$effective_test_threads" "$effective_rayon_threads" \
    "$policy_sha256" "$selected_files_json" \
    "${filter_args[@]+"${filter_args[@]}"}" <<'PY' || analyze_rc=$?
import collections
import json
import os
import re
import sys

(
    outcomes_file,
    expected_catalog_file,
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
    include_cli,
    workers,
    build_jobs,
    test_threads,
    rayon_threads,
    policy_sha256,
    selected_files_json,
    *filters,
) = sys.argv[1:]
mutants_rc = int(mutants_rc_raw)
ansi_re = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
cargo_fail_re = re.compile(r"^test ([^\s]+) \.\.\. FAILED\b")
nextest_fail_re = re.compile(r"^[ \t]*FAIL \[[^\]\r\n]*\][ \t]+(?:\([ \t]*[0-9]+[ \t]*/[ \t]*[0-9]+[ \t]*\)[ \t]+)?([^\s()]+)[ \t]+([^\s]+)[ \t]*$")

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

def write_incomplete(detail):
    write_atomic({
        "schema_version": 1,
        "lane": "deep",
        "status": "incomplete",
        "reviewed_head": head_sha,
        "mutants_exit": mutants_rc if mutants_rc != 0 else 1,
        "baseline_passed": False,
        "total_mutants": 0,
        "caught": 0,
        "unviable": 0,
        "missed": 0,
        "timeout": 0,
        "tool_error": 1,
        "filters": [scrub(arg) for arg in filters],
        "error_detail": scrub(detail),
        "outcomes": [],
    })
    print(scrub(detail), file=sys.stderr)
    sys.exit(1)

def mutant_identity(mut):
    if not isinstance(mut, dict):
        return None
    span = mut.get("span")
    if not isinstance(span, dict):
        return None
    start = span.get("start")
    end = span.get("end")
    if not isinstance(start, dict) or not isinstance(end, dict):
        return None
    coords = (start.get("line"), start.get("column"), end.get("line"), end.get("column"))
    if any(type(v) is not int or v < 1 for v in coords):
        return None
    fn_obj = mut.get("function")
    fn_name = fn_obj.get("function_name", "") if isinstance(fn_obj, dict) else str(fn_obj or "")
    return (
        str(mut.get("package", "")),
        str(mut.get("file", "")),
        str(fn_name),
        str(mut.get("replacement", "")),
        coords[0],
        coords[1],
        coords[2],
        coords[3],
    )

if not os.path.isfile(expected_catalog_file):
    write_incomplete("missing expected-catalog.json before outcome analysis")

try:
    expected_catalog = json.loads(open(expected_catalog_file, encoding="utf-8").read())
except Exception as exc:
    write_incomplete(f"unreadable expected-catalog.json: {exc}")

if not isinstance(expected_catalog, list):
    write_incomplete("expected-catalog.json must be a JSON array")

expected_counter = collections.Counter()
for idx, exp in enumerate(expected_catalog):
    ident = mutant_identity(exp)
    if ident is None:
        write_incomplete(f"expected-catalog.json item {idx} has missing or non-integer span")
    expected_counter[ident] += 1

if not os.path.isfile(outcomes_file):
    write_incomplete(f"cargo-mutants exited {mutants_rc} without writing outcomes.json")

try:
    data = json.loads(open(outcomes_file, encoding="utf-8").read())
except Exception as exc:
    write_incomplete(f"unreadable outcomes.json after cargo-mutants exit {mutants_rc}: {exc}")

if not isinstance(data, dict) or not isinstance(data.get("outcomes"), list):
    write_incomplete("outcomes.json missing outcomes array")

entries = data["outcomes"]
outcomes_dir = os.path.dirname(outcomes_file)

def is_baseline(item):
    return isinstance(item, dict) and item.get("scenario") == "Baseline"

def is_mutant_entry(item):
    if not isinstance(item, dict):
        return False
    sc = item.get("scenario")
    return isinstance(sc, dict) and set(sc.keys()) == {"Mutant"} and isinstance(sc.get("Mutant"), dict)

baselines = []
mutants = []
unknown_scenario_count = 0
for item in entries:
    if is_baseline(item):
        baselines.append(item)
    elif is_mutant_entry(item):
        mutants.append(item)
    else:
        unknown_scenario_count += 1

baseline_passed = len(baselines) == 1 and baselines[0].get("summary") == "Success"

caught = sum(1 for item in mutants if item.get("summary") == "CaughtMutant")
unviable = sum(1 for item in mutants if item.get("summary") == "Unviable")
missed = sum(1 for item in mutants if item.get("summary") == "MissedMutant")
timed_out = sum(1 for item in mutants if "Timeout" in str(item.get("summary", "")))
tool_error = unknown_scenario_count + sum(
    1
    for item in mutants
    if item.get("summary") not in ("CaughtMutant", "Unviable", "MissedMutant")
    and "Timeout" not in str(item.get("summary", ""))
)

observed_counter = collections.Counter()
invalid_span_count = 0
missing_caught_log_count = 0
missing_failing_test_count = 0
records = []
span_outcomes = []

for item in mutants:
    sc = item.get("scenario")
    mut = sc.get("Mutant", {}) if isinstance(sc, dict) else {}
    ident = mutant_identity(mut)
    if ident is None:
        invalid_span_count += 1
        tool_error += 1
    else:
        observed_counter[ident] += 1

    span = mut.get("span") if isinstance(mut.get("span"), dict) else {}
    start = span.get("start") if isinstance(span.get("start"), dict) else {}
    end = span.get("end") if isinstance(span.get("end"), dict) else {}
    fn_obj = mut.get("function")
    fn_name = fn_obj.get("function_name", "") if isinstance(fn_obj, dict) else str(fn_obj or "")

    failing_tests = set()
    found_nonempty_log = False
    candidates = []
    if item.get("log_path"):
        candidates.append(item["log_path"])
    phase_results = item.get("phase_results") or []
    for phase in phase_results:
        if isinstance(phase, dict) and phase.get("log_path"):
            candidates.append(phase["log_path"])

    for rel_log in candidates:
        for candidate_path in (
            os.path.join(outcomes_dir, str(rel_log)),
            os.path.join(outcomes_dir, "log", os.path.basename(str(rel_log))),
        ):
            if os.path.isfile(candidate_path):
                raw_log = open(candidate_path, encoding="utf-8", errors="replace").read()
                if raw_log.strip():
                    found_nonempty_log = True
                clean_log = ansi_re.sub("", raw_log)
                for log_line in clean_log.splitlines():
                    for m_cargo in cargo_fail_re.findall(log_line):
                        failing_tests.add(m_cargo)
                    m_nx = nextest_fail_re.match(log_line)
                    if m_nx:
                        failing_tests.add(f"{m_nx.group(1)}::{m_nx.group(2)}")
                break

    if item.get("summary") == "CaughtMutant":
        if not found_nonempty_log:
            missing_caught_log_count += 1
            tool_error += 1
        elif not failing_tests:
            missing_failing_test_count += 1
            tool_error += 1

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

catalog_bijection_ok = (
    invalid_span_count == 0
    and len(mutants) == len(expected_catalog)
    and expected_counter == observed_counter
)
if not catalog_bijection_ok:
    missing_count = sum((expected_counter - observed_counter).values())
    extra_count = sum((observed_counter - expected_counter).values())
    tool_error += max(1, missing_count + extra_count)

viable = len(mutants) - unviable
all_unviable_only = len(mutants) > 0 and viable == 0 and missed == 0
passed = (
    baseline_passed
    and unknown_scenario_count == 0
    and catalog_bijection_ok
    and missing_caught_log_count == 0
    and missing_failing_test_count == 0
    and missed == 0
    and timed_out == 0
    and tool_error == 0
    and mutants_rc == 0
    and (all_unviable_only or caught > 0)
)
status = "passed" if passed else (
    "incomplete"
    if (
        unknown_scenario_count > 0
        or not catalog_bijection_ok
        or missing_caught_log_count > 0
        or missing_failing_test_count > 0
        or (not baseline_passed and len(baselines) != 1)
    )
    else "failed"
)

payload = {
    "schema_version": 1,
    "lane": "deep",
    "status": status,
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
    if unknown_scenario_count > 0:
        reasons.append(f"{unknown_scenario_count} outcome(s) had unknown scenario shape (expected 'Baseline' or {{'Mutant': {{...}}}})")
    if len(baselines) != 1:
        reasons.append(f"expected exactly 1 baseline outcome, got {len(baselines)}")
    elif not baseline_passed:
        reasons.append("unmutated baseline failed")
    if not catalog_bijection_ok:
        missing_count = sum((expected_counter - observed_counter).values())
        extra_count = sum((observed_counter - expected_counter).values())
        reasons.append(
            f"outcomes do not match expected mutant catalog (expected={len(expected_catalog)}, observed={len(mutants)}, missing={missing_count}, extra={extra_count}, invalid_spans={invalid_span_count})"
        )
    if missing_caught_log_count > 0:
        reasons.append(f"{missing_caught_log_count} CaughtMutant outcome(s) missing or empty log")
    if missing_failing_test_count > 0:
        reasons.append(f"{missing_failing_test_count} caught mutant missing parsed failing test attribution")
    if viable > 0 and caught == 0:
        reasons.append("no viable mutant was caught by tests")
    if len(mutants) == 0:
        reasons.append("no mutants were evaluated")
    if missed > 0:
        reasons.append(f"{missed} mutant(s) missed")
    if timed_out > 0:
        reasons.append(f"{timed_out} mutant(s) timed out")
    if tool_error > 0 and catalog_bijection_ok and missing_caught_log_count == 0 and missing_failing_test_count == 0 and unknown_scenario_count == 0:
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
    "policy_sha256": policy_sha256,
    "selected_files": json.loads(selected_files_json),
    "filters": payload["filters"],
    "qualification_mode": qmode,
    "scope_id": scope_id or None,
    "changed_since_ref": ref or None,
    "changed_since_sha": base_sha or None,
    "skipped_zero_in_diff": False,
    "baseline_executed": len(baselines) >= 1,
    "package": pkg or None,
    "test_tool": test_tool or None,
    "test_targets": [t for t in targets_csv.split(",") if t],
    "include_workspace_cli_tests": include_cli == "true",
    "workers": int(workers),
    "build_jobs": int(build_jobs),
    "test_threads": int(test_threads),
    "rayon_num_threads": int(rayon_threads),
    "expected_mutant_count": len(expected_catalog),
    "observed_mutant_count": len(mutants),
    "catalog_bijection_ok": catalog_bijection_ok,
    "tracked_rust_and_config_sha256": digests,
    "span_outcomes": span_outcomes,
}, binding_path)
write_atomic(payload)
baseline_label = "passed" if baseline_passed else "failed"
print(
    f"cargo-mutants summary: status={status}, baseline={baseline_label}, expected={len(expected_catalog)}, observed={len(mutants)}, catalog_bijection_ok={str(catalog_bijection_ok).lower()}, caught={caught}, missed={missed}, timeout={timed_out}, unviable={unviable}, tool_error={tool_error}"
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
        fail_stage "cleanup" "mutation workspace cleanup failed"
    fi
fi
if [ "$analyze_rc" -ne 0 ]; then
    exit "$analyze_rc"
fi

step "check-deep passed"
