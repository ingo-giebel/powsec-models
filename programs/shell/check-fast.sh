#!/usr/bin/env bash
# Fast validation lane of PoW Security Models (SD-07). Paths are resolved
# relative to this script, so the lane works in every checkout.
set -euo pipefail

script_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
project_root=$(CDPATH='' cd -- "$script_dir/../.." && pwd)

step() {
    printf '==> %s\n' "$1"
}

summary_path="${PROJECT_SCAFFOLDER_FAST_SUMMARY:-$project_root/scratch/fast-summary.json}"
head_sha=$(git -C "$project_root" rev-parse --verify HEAD 2>/dev/null || printf 'unknown')
test_tmp=""
candidate="$summary_path.run.$$"
op_snap=""
check_json=""
mkdir -p "$(dirname "$summary_path")"
# Invalidate immediately, including runs interrupted before temporary storage is available.
printf '{"schema_version":1,"lane":"fast","status":"incomplete","reviewed_head":"%s","error_detail":"lane did not finish"}\n' "$head_sha" > "$candidate"
mv -f "$candidate" "$summary_path"
finish_fast() {
    rc=$?
    trap - EXIT
    if [ -n "$test_tmp" ] && ! rm -rf "$test_tmp"; then
        rm -f "$candidate"
        exit 1
    fi
    if ! rm -f "$op_snap" "$check_json"; then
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
trap finish_fast EXIT
tmp_base="${TMPDIR:-/tmp}"
if git -C "$tmp_base" rev-parse --is-inside-work-tree > /dev/null 2>&1; then
    tmp_base="/tmp"
fi
test_tmp=$(mktemp -d "$tmp_base/scaffolder-lane.XXXXXX")
export TMPDIR="$test_tmp"
export GIT_CEILING_DIRECTORIES="${GIT_CEILING_DIRECTORIES:+$GIT_CEILING_DIRECTORIES:}$test_tmp"
op_snap=$(mktemp "${TMPDIR:-/tmp}/powsec-models-op-snap.XXXXXX")

snapshot_operator_state() {
    mode="$1"
    snap_file="$2"
    python3 - "$mode" "$snap_file" "powsec-models" <<'PY'
import hashlib
import json
import os
import stat
import sys

mode, snap_path, slug = sys.argv[1:4]
home = os.environ.get("HOME", "").strip()
roots = []
if home:
    slugs = ["project-scaffolder"]
    if slug not in slugs:
        slugs.append(slug)
    xdg_config = os.environ.get("XDG_CONFIG_HOME", "").strip()
    xdg_state = os.environ.get("XDG_STATE_HOME", "").strip()
    for target_slug in slugs:
        roots.extend([
            (f"default_config:{target_slug}", os.path.join(home, ".config", target_slug)),
            (f"default_state:{target_slug}", os.path.join(home, ".local", "state", target_slug)),
            (f"macos:{target_slug}", os.path.join(home, "Library", "Application Support", target_slug)),
        ])
        if xdg_config:
            roots.append((f"xdg_config:{target_slug}", os.path.join(xdg_config, target_slug)))
        if xdg_state:
            roots.append((f"xdg_state:{target_slug}", os.path.join(xdg_state, target_slug)))

    config_path = os.path.join(home, ".config", "project-scaffolder", "config.json")
    try:
        fd = os.open(config_path, os.O_RDONLY | os.O_NONBLOCK)
        with os.fdopen(fd, encoding="utf-8") as config_file:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                sys.exit("The workstation configuration must be a regular file")
            config = json.load(config_file)
    except FileNotFoundError:
        config = {}
    except (OSError, ValueError) as error:
        raise SystemExit("Cannot read the workstation paths for the operator snapshot") from error
    if not isinstance(config, dict):
        sys.exit("The workstation configuration must be a JSON object")
    for key in ("registry", "receipts_directory"):
        path = config.get(key)
        if path is None:
            continue
        if not isinstance(path, str):
            sys.exit(f"The configured {key} path must be a string")
        if path == "~":
            path = home
        elif path.startswith("~/"):
            path = os.path.join(home, path[2:])
        if not os.path.isabs(path):
            sys.exit(f"The configured {key} path must be absolute or home-relative")
        roots.append((key, path))

def file_digest(path):
    digest = hashlib.sha256()
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            sys.exit("A monitored operator file changed type during capture")
        for chunk in iter(lambda: stream.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()

def unreadable_directory(error):
    sys.exit("Cannot scan a monitored operator directory")

def capture():
    state = {}
    for label, root in roots:
        try:
            root_stat = os.lstat(root)
        except FileNotFoundError:
            state[label] = {"exists": False}
            continue
        root_mode = stat.S_IMODE(root_stat.st_mode)
        record = {"exists": True, "ino": root_stat.st_ino, "mode": root_mode}
        state[label] = record
        if stat.S_ISLNK(root_stat.st_mode):
            record["link_target"] = os.readlink(root)
            try:
                root_stat = os.stat(root)
            except FileNotFoundError:
                record["kind"] = "dangling"
                continue
            record["target_ino"] = root_stat.st_ino
            record["target_mode"] = stat.S_IMODE(root_stat.st_mode)
        if stat.S_ISREG(root_stat.st_mode):
            record.update(kind="file", digest=file_digest(root))
            continue
        if not stat.S_ISDIR(root_stat.st_mode):
            record["kind"] = "other"
            continue
        record["kind"] = "dir"
        entries = {}
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False, onerror=unreadable_directory):
            dirnames.sort()
            filenames.sort()
            for name in dirnames + filenames:
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, root)
                st = os.lstat(full)
                perm = stat.S_IMODE(st.st_mode)
                if stat.S_ISLNK(st.st_mode):
                    entries[rel] = ["symlink", st.st_ino, perm, os.readlink(full)]
                elif stat.S_ISDIR(st.st_mode):
                    entries[rel] = ["dir", st.st_ino, perm]
                elif stat.S_ISREG(st.st_mode):
                    entries[rel] = ["file", st.st_ino, perm, st.st_size, file_digest(full)]
                else:
                    entries[rel] = ["other", st.st_ino, perm]
        record["entries"] = entries
    return state

current = capture()
if mode == "capture":
    with open(snap_path, "w", encoding="utf-8") as fh:
        json.dump(current, fh, sort_keys=True)
elif mode == "verify":
    with open(snap_path, "r", encoding="utf-8") as fh:
        expected = json.load(fh)
    if current != expected:
        print("operator state directory changed during fast validation lane", file=sys.stderr)
        sys.exit(1)
PY
}

if [ "${GITHUB_ACTIONS:-}" = true ]; then
    step "Hosted Linux x86-64 fast-lane scope: omitted checks"
    printf '%s\n' \
        "  1. project-scaffolder offline structure and pin self-check (private binary not distributed to hosted runners);" \
        "  2. Poppler (pdftotext, pdftohtml, pdfinfo) and local XeLaTeX PDF text, bold-index destination, overfull-box, and PDF seal assertions (test_layout_and_public_pages.py and release_seal_gate.rs when those local tools are absent);" \
        "  3. aarch64-apple-darwin reference-target fresh powsec-cli backtest seal and SVG footer byte-identity replay (release_seal_gate.rs and test_reproduction_table.py);" \
        "  4. check-full.sh-only local gates (pytest --cov, osv-scanner, isolated-venv supplementary/build_supplementary.py --verify, cargo deny check, and cargo llvm-cov);" \
        "  5. the deep-lane plan test (m34_backtest_properties.rs), which needs the v2.0.0 tag and cargo-mutants."
fi

step "gitleaks"
gitleaks dir --no-banner --redact --config "$project_root/.gitleaks.toml" "$project_root"

step "typos"
if [ -f "$project_root/.typos.toml" ]; then
    typos --config "$project_root/.typos.toml" "$project_root"
else
    typos "$project_root"
fi

step "shellcheck"
shellcheck "$script_dir"/*.sh

step "snapshot operator state"
snapshot_operator_state capture "$op_snap"

step "taplo fmt --check"
git -C "$project_root" ls-files -z --cached --others --exclude-standard -- '*.toml' |
    (cd "$project_root" && RUST_LOG=warn xargs -0 taplo fmt --check)

step "Python figure checks"
(
    cd "$project_root/programs/python"
    export UV_PROJECT_ENVIRONMENT="$test_tmp/figures-venv" MPLCONFIGDIR="$test_tmp/mpl"
    export PYTHONDONTWRITEBYTECODE=1 RUFF_CACHE_DIR="$test_tmp/ruff"
    uv run --locked ruff format --check .
    uv run --locked ruff check .
    step "research/strategy-live/test_live.py"
    uv run --locked python -B -m unittest discover -s "$project_root/research/strategy-live" -p "test_live.py"
    step "research/checks/share-matched-null.py --test"
    uv run --locked python -B "$project_root/research/checks/share-matched-null.py" --test
    step "supplementary/build_supplementary.py --test"
    uv run --no-project --python "$UV_PROJECT_ENVIRONMENT/bin/python" \
        --with-requirements "$project_root/supplementary/requirements.lock" \
        python -B "$project_root/supplementary/build_supplementary.py" --test
    step "pytest"
    uv run --locked pytest
    step "research/run.py verify"
    uv run --locked python -B "$project_root/research/run.py" verify
)

step "rustc --version against rust-toolchain.toml"
rust_root="$project_root/programs/rust"
pinned=$(sed -n 's/^channel = "\(.*\)"$/\1/p' "$rust_root/rust-toolchain.toml")
actual=$(cd "$rust_root" && rustc --version 2> /dev/null | cut -d ' ' -f 2 || true)
if [ "$actual" != "$pinned" ] && command -v rustup > /dev/null 2>&1; then
    if rustup_rustc=$(cd "$rust_root" && rustup which --toolchain "$pinned" rustc 2> /dev/null); then
        PATH="$(dirname "$rustup_rustc"):$PATH"
        export PATH
        actual=$(cd "$rust_root" && rustc --version | cut -d ' ' -f 2)
    fi
fi
if [ "$actual" != "$pinned" ]; then
    printf 'rustc %s does not match the pinned version %s\n' "${actual:-missing}" "$pinned" >&2
    exit 1
fi

step "Rust formatting, lints, Rustdoc, and tests"
(
    cd "$rust_root"
    meta_json=$(cargo metadata --no-deps --format-version 1)
    workspace_members=$(printf '%s' "$meta_json" | python3 -c '
import fnmatch, json, os, sys, tomllib
from pathlib import Path
meta = json.load(sys.stdin)
root = Path(meta["workspace_root"])
target = Path(meta["target_directory"])
members = set(meta["workspace_members"])
registered = {Path(p["manifest_path"]) for p in meta["packages"] if p["id"] in members}
with (root / "Cargo.toml").open("rb") as manifest:
    excluded = tomllib.load(manifest).get("workspace", {}).get("exclude", [])
def fail(err):
    raise err
missing = []
for path, dirs, files in os.walk(root, onerror=fail):
    directory = Path(path)
    rel = directory.relative_to(root).as_posix()
    manifest = directory / "Cargo.toml"
    if directory != root and any(fnmatch.fnmatchcase(rel, rule.rstrip("/")) for rule in excluded):
        dirs.clear()
        continue
    if "Cargo.toml" in files and directory != root and manifest not in registered:
        missing.append(str(manifest.relative_to(root)))
    if directory == target and (directory / "CACHEDIR.TAG").is_file():
        dirs.clear()
if missing:
    sys.exit("Package manifests exist below programs/rust that the workspace does not list as members: " + ", ".join(sorted(missing)) + ". Add them to workspace.members or declare workspace.exclude and qualify them separately.")
print(len(members))')
    if [ "$workspace_members" -eq 0 ]; then
        printf 'No Rust workspace members declared yet (members = []); no package manifest exists below programs/rust; skipping cargo fmt, clippy, doc, and test gates.\n'
    else
        cargo fmt --all -- --check
        cargo clippy --locked --all-targets -- -D warnings
        RUSTDOCFLAGS="-D warnings" cargo doc --locked --no-deps --quiet
        cargo test --locked < /dev/null
    fi
)

step "project-scaffolder check"
# The private checker has no hosted distribution. Never turn a local lookup
# failure or a failure of an installed checker into a passing summary.
if [ "${GITHUB_ACTIONS:-}" = true ] && ! command -v "${PROJECT_SCAFFOLDER:-project-scaffolder}" > /dev/null 2>&1; then
    step "project-scaffolder: skipped_hosted_unavailable (not installed on the hosted runner)"
    step "verify operator state snapshot"
    snapshot_operator_state verify "$op_snap"
    printf '{"schema_version":1,"lane":"fast","status":"passed","reviewed_head":"%s","project-scaffolder":"skipped_hosted_unavailable"}\n' "$head_sha" > "$candidate"
    step "check-fast passed"
    exit 0
fi
# The generic tool/launcher interface selects and enforces the project pin,
# and the fast lane stays offline (TST-008, OD-09).
check_json=$(mktemp "${TMPDIR:-/tmp}/project-scaffolder-check.XXXXXX")
check_rc=0
PROJECT_SCAFFOLDER_PROJECT_DIR="$project_root" "${PROJECT_SCAFFOLDER:-project-scaffolder}" check --require-pin --offline "$project_root" --format json > "$check_json" || check_rc=$?
step "verify operator state snapshot"
snapshot_operator_state verify "$op_snap"
if [ "$check_rc" -ne 0 ]; then completed_failure=1; fi
python3 - "$check_json" "$candidate" "$head_sha" "$check_rc" <<'PY'
import json
import os
import sys

source, out_path, head_sha, rc_raw = sys.argv[1:5]
rc = int(rc_raw)
try:
    with open(source, encoding="utf-8") as fh:
        report = json.load(fh)
    summary = report["summary"]
except Exception as exc:
    print(f"the self-check produced no report: {exc}", file=sys.stderr)
    sys.exit(rc if rc != 0 else 3)

print(
    "Checked {} files against {} rules of standard set {}: {} errors, {} warnings, {} infos, {} review tasks.".format(
        summary["files"], summary["rules"], report["standard_set_version"],
        summary["errors"], summary["warnings"], summary["infos"], summary["review_tasks"],
    )
)
for finding in report.get("findings", []):
    if finding.get("severity") in ("error", "warning"):
        where = finding.get("path") or "."
        if finding.get("line"):
            where = f"{where}:{finding['line']}"
        print(f"{where}: {finding['severity']} {finding.get('rule', '')}: {finding.get('observed', '')}")

payload = {
    "schema_version": 1,
    "lane": "fast",
    "status": "passed" if rc == 0 and summary["errors"] == 0 else "failed",
    "reviewed_head": head_sha,
    "check_summary": {
        "files": summary["files"],
        "rules": summary["rules"],
        "errors": summary["errors"],
        "warnings": summary["warnings"],
        "review_tasks": summary["review_tasks"],
    },
}
parent = os.path.dirname(out_path)
if parent:
    os.makedirs(parent, exist_ok=True)
tmp_path = f"{out_path}.tmp.{os.getpid()}"
with open(tmp_path, "w", encoding="utf-8") as fh:
    json.dump(payload, fh, indent=2)
    fh.write("\n")
os.replace(tmp_path, out_path)
sys.exit(rc)
PY


step "check-fast passed"
