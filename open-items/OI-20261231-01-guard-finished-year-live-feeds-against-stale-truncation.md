---
title: "Guard finished-year live feeds against stale upstream truncation"
document_type: "open-item"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-31"
design_authority: "Ingo Giebel"
parent: "README.md"
item_id: "OI-20261231-01"
kind: "problem"
state: "triaged"
importance: "medium"
urgency: "soon"
priority: "P3"
reporter: "Ingo Giebel"
source: "v2.2.0 release-candidate exact-revision architectural review, 2026-12-31"
reported: "2026-12-31"
responsible: "Ingo Giebel"
due: "2027-01-05"
progress: "0/2"
---
# Guard finished-year live feeds against stale upstream truncation

Finished calendar-year Treasury and reverse-repurchase feed snapshots in `research/strategy-live/fetch_live.py` inherit the default `small=0.98` byte-floor check and could be overwritten by a slightly shorter stale response after a year boundary unless prior-year files enforce `small=1.0` at the next `research/provenance.csv` seal update.

## 1. Situation

In `research/strategy-live/fetch_live.py`, `put(path, url, check, limit=60, small=0.98)` rejects an incoming download only when `len(b) < small * path.stat().st_size` (`lines 36–44`). Both year-partitioned loops — US Treasury yield and real-yield curves (`lines 176–182`, `treasury/{k}_{yr}.csv`) and New York Fed reverse-repurchase operations (`lines 214–220`, `rrp/{yr}.json`) — iterate over `for yr in range(2026, y + 1):` using the default `small=0.98`. During the current calendar year (`2026`) no completed prior-year file exists yet, and modifying `research/strategy-live/fetch_live.py` inside the `2.2.0` release candidate would alter a hashed script in `research/provenance.csv`. Once `y >= 2027`, however, a synthetic `250`-row completed `2026` file can be replaced by a stale upstream response missing `1` to `5` trailing rows whose byte length still exceeds `98%` of the completed file.

## 2. Assessment

The importance is `medium` and the urgency is `soon` (`P3`). No `2026` decision line or `2.2.0` artifact is affected on December 31, 2026, because `yr == y == 2026` for every run in `2026`. After January 1, 2027, an upstream cache regression returning a nearly complete `2026` table could drop late-December rows (such as December 31, 2026) from the local prior-year mirror until the next clean refresh.

## 3. Options and recommendation

Two options exist:

1. **Option A (not recommended inside the `2.2.0` release candidate):** Modify `research/strategy-live/fetch_live.py` and `research/strategy-live/test_live.py` before tagging `v2.2.0`, regenerating `research/provenance.csv` across the `852` sealed research files.
2. **Option B (recommended):** Keep the `852`-file `research/provenance.csv` seal untouched for `v2.2.0`, track the hardening here, and pass `small=1.0` whenever `yr < y` in both year loops of `research/strategy-live/fetch_live.py` (with a synthetic prior-year truncation regression test in `research/strategy-live/test_live.py` and atomic runtime mirror sync) at the next post-`v2.2.0` `research/provenance.csv` update.

Option B preserves the verified `2.2.0` research provenance seals while closing the year-boundary truncation window at the first post-`v2.2.0` provenance update.

## 4. Decision

Pending.

## 5. Actions

Table 1 lists the actions of this item.

**Table 1.** Actions. `Action` states the step and its evidence, `Assignee and due` names who carries it out and by when, and `State` is `open`, `in-progress`, `done`, or `dropped`.

| Action | Assignee and due | State |
|---|---|---|
| Pass `small=1.0` for `yr < y` in the Treasury (`treasury/{k}_{yr}.csv`) and NY Fed RRP (`rrp/{yr}.json`) loops of `research/strategy-live/fetch_live.py`, update `research/provenance.csv`, and sync the runtime copy | Ingo Giebel, 2027-01-05 | open |
| Add a synthetic `250`-row finished-year truncation test (`1`–`5` missing rows rejected when `yr < y`) in `research/strategy-live/test_live.py` | Ingo Giebel, 2027-01-05 | open |

## 6. Log

The log records every step in order:

- 2026-12-31 Ingo Giebel: filed and triaged the finished-year feed truncation follow-up from the `2.2.0` release-candidate exact-revision architectural review so that `research/provenance.csv` stays unchanged for `v2.2.0` and `small=1.0` (`yr < y`) lands at the next seal extension.

## 7. Incorporation

Pending.
