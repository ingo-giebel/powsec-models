---
title: "PoW Security Models live forecasts changelog"
document_type: "changelog"
status: "current"
version: "0.15.2"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-30"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# PoW Security Models live forecasts changelog

This changelog records intentional changes to the live forecasts of PoW Security Models and their consequences. Scheduled daily forecast files under `forecasts/live/` and automated score updates in `forecasts/scores.json` are not listed individually.

## CHG-20261230-001

```yaml
id: "CHG-20261230-001"
date: "2026-12-30"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts/README.md"
breaking: false
```

Records the historical rates and outcome wording for the unchanged June 2027 evaluation, with a second and final test date in December 2029.

## CHG-20261229-002

```yaml
id: "CHG-20261229-002"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "forecasts/CHANGELOG.md"
breaking: false
```

Clarifies the scope note to state explicitly that automated score updates in `forecasts/scores.json` (such as `827b58a` after the `2026-12-28` daily run), alongside scheduled daily forecast files under `forecasts/live/`, are excluded from individual changelog entries.

## CHG-20261229-001

```yaml
id: "CHG-20261229-001"
date: "2026-12-29"
author: "Ingo Giebel"
category: "docs"
scope:
  - "forecasts/README.md"
breaking: false
```

Clarifies that all five December 22–26 forecast files contain `input_sha256`, but only the December 23–26 files contain `volume_sha256`. No forecast file changed.

## CHG-20261228-001

```yaml
id: "CHG-20261228-001"
date: "2026-12-28"
author: "Ingo Giebel"
category: "docs"
scope:
  - "forecasts/README.md"
breaking: false
```

Includes `forecasts/live/2026-12-22.json` in the list of early daily forecast files (`December 22–26, 2026`) that predate `input_tail` archival. No published forecast changed.

## CHG-20261227-001

```yaml
id: "CHG-20261227-001"
date: "2026-12-27"
author: "Ingo Giebel"
category: "docs"
scope:
  - "forecasts/README.md"
breaking: false
```

Explains why revised source data prevent reproducing historical full-series hashes and how to verify the archived input rows offline for forecasts issued from December 28, 2026. No published forecast changed.

## CHG-20261224-006

```yaml
id: "CHG-20261224-006"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "forecasts"
breaking: false
```

`README.md` no longer calls the second implementation independent. No model, rule or forecast changed.

## CHG-20261224-005

```yaml
id: "CHG-20261224-005"
date: "2026-12-24"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts"
breaking: false
```

`README.md` states twelve signals for the direction of the price instead of eight and the present end date of the register. No model, rule or forecast changed.

## CHG-20261224-004

```yaml
id: "CHG-20261224-004"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "forecasts"
breaking: false
```

`README.md` states the result of the fourth round of tests and the new number of planned tests. No model, rule or forecast changed.

## CHG-20261224-003

```yaml
id: "CHG-20261224-003"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "forecasts/README.md"
breaking: false
```

Links the programs and the register behind the tests, which are now in the directory `research`. No forecast or result changed.

## CHG-20261224-002

```yaml
id: "CHG-20261224-002"
date: "2026-12-24"
author: "Ingo Giebel"
category: "feature"
scope:
  - "forecasts/README.md"
  - "forecasts/evaluation.json"
breaking: false
```

Version 1.2.0 adds three daily forecasts with 90% ranges: the trading volume on Coinbase for the next day and the next seven days, and the span between tomorrow's highest and lowest price. The first eight forecasts and all their results are unchanged. States that the new forecasts are too high for Saturdays, that the range for tomorrow's volume held only 85% of outcomes since 2023, and that the span model ranked second in development. The three get their own evaluation on June 30, 2027.

## CHG-20261224-001

```yaml
id: "CHG-20261224-001"
date: "2026-12-24"
author: "Ingo Giebel"
category: "docs"
scope:
  - "forecasts/README.md"
breaking: false
```

Adds the average misses in plain units for the main test and since 2023, the weak years of the seven-day fee forecast and the effect of one correction for all planned tests. The main evaluation will also report the average miss of the one-day swing in percentage points; this was added before the first daily forecast that counts. Models, program and scores are unchanged.

## CHG-20261223-010

```yaml
id: "CHG-20261223-010"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts/README.md"
breaking: false
```

Makes the rules of the live test more precise before the first daily forecast that counts: when a forecast is made, which outcomes the main evaluation covers, and that it is reported with prices of both exchanges. Corrects the account of the $0.06 price of April 15, 2017, which was a real trade. Models, program and scores are unchanged.

## CHG-20261223-009

```yaml
id: "CHG-20261223-009"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "forecasts/README.md"
breaking: false
```

Reports later tests: the direction of the price could not be predicted, four of eight unchanged models passed on six other cryptocurrencies, and trading volume and the daily span are candidates for later versions. The daily forecasts are unchanged.

## CHG-20261223-008

```yaml
id: "CHG-20261223-008"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts/README.md"
  - "forecasts/evaluation.json"
breaking: false
```

Adds the period since 2023 to the evaluation, so that the stated gains against the one-year rules can be recalculated; all earlier numbers are unchanged. States which values of the last day come from mempool.space and that the newest fee error is provisional.

## CHG-20261223-007

```yaml
id: "CHG-20261223-007"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts/README.md"
breaking: false
```

Adds a missing limitation: the tests on past data use all series as published today, and we did not check when each value first appeared or whether it was revised later. No number and no verdict changes.

## CHG-20261223-006

```yaml
id: "CHG-20261223-006"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts"
breaking: false
```

Version 1.1.2 of the program adds simple rules that look back one year as stricter opponents. The models are unchanged, and no daily forecast had counted before. Against these rules, the forecast of a 4% move has had no advantage since 2023. Corrects the account of the first and second test.

## CHG-20261223-005

```yaml
id: "CHG-20261223-005"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts/README.md"
breaking: false
```

Discloses a second faulty price record, from November 25, 2011, that the plan of the second test required us to check. Repeating the test with a corrected value changes no verdict. Names two further years without which the difficulty forecast and the seven-day swing are borderline or miss. Models and rules of the live test are unchanged.

## CHG-20261223-004

```yaml
id: "CHG-20261223-004"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts/README.md"
breaking: false
```

States that the first five forecasts missed the first criterion on 2025 and 2026, and how the independent check came to the same results. Models, rules of the live test and results are unchanged.

## CHG-20261223-003

```yaml
id: "CHG-20261223-003"
date: "2026-12-23"
author: "Ingo Giebel"
category: "fix"
scope:
  - "forecasts"
  - "programs/python"
breaking: false
```

Repairs the program for days on which the difficulty is adjusted; it would have published nothing on such a day. Difficulty forecasts made after an adjustment no longer count, and each adjustment counts once. The rules now state what an independent check found: which four models passed every stress test, which four did not, and that the 90% range for difficulty is too narrow. The models are unchanged.

## CHG-20261223-002

```yaml
id: "CHG-20261223-002"
date: "2026-12-23"
author: "Ingo Giebel"
category: "feature"
scope:
  - "forecasts"
breaking: false
```

Adds forecasts of fees for one and seven days and of the risk of a 10% fall within seven days (model version `1.1.0`), with their evaluation. The first five models are unchanged.

## CHG-20261223-001

```yaml
id: "CHG-20261223-001"
date: "2026-12-23"
author: "Ingo Giebel"
category: "content"
scope:
  - "forecasts"
breaking: false
```

Starts the live test with five fixed models, their rules and the evaluation on earlier years.
