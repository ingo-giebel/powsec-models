---
title: "PoW Security Models supplementary material changelog"
document_type: "changelog"
status: "current"
version: "0.6.3"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-29"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models supplementary material changelog

This changelog records intentional changes in `supplementary/` and their consequences.

## CHG-20261229-005

```yaml
id: "CHG-20261229-005"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "supplementary/build_supplementary.py"
breaking: false
```

Allows percentages of simulated paths in Round 20 text while rejecting unsupported settling claims phrased as “is why” or “is the reason.” Adds positive and negative diagnosis checks. The four catalog files and their manifest remain byte-identical.

## CHG-20261229-004

```yaml
id: "CHG-20261229-004"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "supplementary/CHANGELOG.md"
breaking: false
```

Clarifies `CHG-20261228-001` (`4770f56..5402649`): that revision updated the Round 18 `$600,168` matched Ridge figure (`S21`) and Round 20 settling summary (`S23`) in `supplementary/build_supplementary.py` and the regenerated CSV tables, workbook, and manifest, alongside the pre-run plan-hash note in `supplementary/README.md` (`0.3.1`); no coin control row changed.

## CHG-20261229-003

```yaml
id: "CHG-20261229-003"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "supplementary/build_supplementary.py"
breaking: false
```

Derives the `S23` Round 20 catalog diagnosis and verifies Round 20 dollar figures and ranges directly from named fields in `results20.json`, `ablation20.json`, and `controls20.json`, requires the exact approved two-sentence Round 20 settling summary in `verify_round20_settling_diagnosis`, and adds negative `--test` cases for `"Normalization made every run settle."` and `$650.0k` / `$700.0k` passive Bitcoin and `MA200` substitutions without altering any generated catalog byte.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "fix"
scope:
  - "supplementary/build_supplementary.py"
  - "supplementary/all-models-master.csv"
  - "supplementary/executive-summary.csv"
  - "supplementary/model-outcomes-overview.xlsx"
  - "supplementary/supplementary-manifest.json"
breaking: false
```

Replaces the `S23` Round 20 settling summary with the empirical 32-tick settling and saturating-divisive-normalization speed statement, removes `"coupling"` from the required words of `verify_round20_settling_diagnosis` while rejecting diagnoses that credit normalization or out-of-fold coupling for 100% settling across all `ablation20.json` variants (the cause pattern tolerates a period inside a file name or value within a clause, in parity with `test_manuscript_claims.py`), and regenerates the CSV tables, workbook, and manifest.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "supplementary/README.md"
breaking: false
```

Identifies the four plans without a recorded pre-run hash and their 64 main tests, separately from the 12 `S01` comparisons whose simple rules were fixed after the first forecast. The catalog and counts are unchanged.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "fix"
scope:
  - "supplementary"
breaking: false
```

Synchronizes the catalog, workbook, CSV tables and manifest with the corrected coin, Round 18 and Round 20 controls. Updates the generator and regression checks for plan scope and result descriptions.

## CHG-20261227-002

```yaml
id: "CHG-20261227-002"
date: "2026-12-27"
author: "Ingo Giebel"
category: "fix"
scope:
  - "supplementary"
breaking: false
```

Aligns `build_supplementary.py`, all five generated supplementary artifacts, [README](README.md) (`0.3.0`), and [requirements.lock](requirements.lock) for `AP-05` (`F-03`, `F-11`, `F-13`, `F-14`, `F-24`, `F-34`, `F-35` under `D-05` Option A and `D-06` Option A): forces standard-library `xml.etree.ElementTree` serialization (`OPENPYXL_LXML=False`) with SHA-256-locked `openpyxl==3.1.5` and `et-xmlfile==2.0.0`, pairs Forecast Rounds 4 and 5 `raw_p_value` and `holm_corrected_p_value` from the identical round-wide comparison (`family_size_m = 63` and `30`) with `S07` `C3` family Holm `0.025`, adds `rule_origin`, `plan_reference`, and `matched_mechanism_control` columns (`31` master columns), derives all four main-test pass counts (`25/338`, `24/326`, `22/338`, `26/338`), marks `WITH CALENDAR †` look-ahead in `S09`, and runs built-in positive and negative regression unit tests (`--test`).

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "feature"
scope:
  - "supplementary"
breaking: false
```

Extends `build_supplementary.py` and sheet `09_Network_Tests_R15_R20` with stages `S21` (Round 18 multi-horizon forecasting and allocation, `0/6` primaries), `S22` (Round 19 self-organizing and self-modifying networks, `0/7` primaries both registered and post-hoc corrected), and `S23` (Round 20 safe-Rust coupled cyclic dual-NN policies, `0/9` primaries), bringing the deterministic catalog to `23` empirical stages (`S01`–`S23`), `2,487` documented rows, and `338` pre-registered main tests (`25` passed, `7.40%`).

## CHG-20261226-001

```yaml
id: "CHG-20261226-001"
date: "2026-12-26"
author: "Ingo Giebel"
category: "feature"
scope:
  - "supplementary"
breaking: false
```

Adds 20 primary decisions in sheet 09, with the original 2,445 master entries preserved.

## CHG-20261225-001

```yaml
id: "CHG-20261225-001"
date: "2026-12-25"
author: "Ingo Giebel"
category: "feature"
scope:
  - "supplementary"
breaking: false
```

Adds the catalog of all tested models ([README](README.md) `0.1.0`): `17` stages (`S01`–`S17`, through Round 14), `2,445` rows, and `296` main tests, of which `25` (`8.45%`) met the rule of their plan. The program [build_supplementary.py](build_supplementary.py) writes the workbook [model-outcomes-overview.xlsx](model-outcomes-overview.xlsx), three CSV files, and the [manifest](supplementary-manifest.json) from the committed result files and checks them byte for byte with `--verify`.
