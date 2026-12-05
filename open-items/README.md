---
title: "PoW Security Models open-item register"
document_type: "readme"
status: "current"
version: "0.1.0"
language: "en-US"
author: "Ingo Giebel"
owner: "PoW Security Models"
last_updated: "2026-12-05"
design_authority: "Ingo Giebel"
parent: "../README.md"
---
# PoW Security Models open-item register

This directory holds the open items of PoW Security Models: the decisions, problems, questions, and risks that its concepts and its milestone plan do not answer yet, one document per item. A closed item stays here, and its last section names the concept, milestone plan, standard, or changelog entry that took up its result.

## 1. Contents

Table 1 maps each entry of this directory to its responsibility; it lists no item, because the command `project-scaffolder items` generates the sorted overview of all items on demand.

**Table 1.** Directory contents. `Entry` links the file, and `Responsibility` states what it holds.

| Entry | Responsibility |
|---|---|
| [CHANGELOG](CHANGELOG.md) | Structured record of changes of the register rules |

The command `project-scaffolder items` streams the overview as Markdown to the standard output, `--format json` serves agents, and `--output open-items/OVERVIEW.md` writes it to a file that Git ignores and every run replaces.

## 2. Item files and keys

Every item is a document `OI-YYYYMMDD-NN-<slug>.md` with the document type `open-item`, where the date is the day of the report and `NN` counts the items of that day. Its frontmatter carries the item keys of Table 2 after the ten required keys and in this order; a key that does not apply is omitted, and every value is quoted.

**Table 2.** Item keys. `Key` names the frontmatter key, `Values` states what it holds, and `Use` states when it is required.

| Key | Values | Use |
|---|---|---|
| `item_id` | `OI-YYYYMMDD-NN`, equal to the start of the file name | Required |
| `kind` | `decision`, `problem`, `question`, or `risk` | Required |
| `state` | `new`, `triaged`, `in-progress`, `waiting`, `resolved`, or `closed` | Required |
| `resolution` | `done`, `decided`, `rejected`, `duplicate`, or `withdrawn` | Only and always when closed |
| `importance` | `critical`, `high`, `medium`, or `low`, the damage if nothing happens | Required |
| `urgency` | `immediate` within a day, `soon` within a week, `planned` within the milestone, or `open` | Required |
| `priority` | `P1` to `P4` as Table 3 derives it | Required |
| `reporter` | Who reported the item, an agent or a person | Required |
| `source` | Where the report came from, such as a message with its date and time | Optional |
| `reported` | Date of the report | Required |
| `responsible` | Who is accountable for completing the item | Required |
| `decider` | Who decides, for most decisions the design authority | Required for a decision |
| `due` | Date by which the item must be resolved | Optional |
| `waiting_for` | What or whom the item waits for | Required while waiting |
| `progress` | `<done>/<total>` actions, where dropped actions do not count | Required |
| `closed` | Date of closing | Only and always when closed |
| `forge_issue` | Address of a forge issue that carries a discussion | Optional |

## 3. Priority

The priority follows from importance and urgency as Table 3 states, and the checker verifies it.

**Table 3.** Priority matrix. `Importance` and `Urgency` name the assessed levels, and `Priority` gives the resulting priority.

| Importance | Urgency | Priority |
|---|---|---|
| `critical` | `immediate` or `soon` | `P1` |
| `critical` | `planned` or `open` | `P2` |
| `high` | `immediate` | `P1` |
| `high` | `soon` or `planned` | `P2` |
| `high` | `open` | `P3` |
| `medium` | `immediate` | `P2` |
| `medium` | `soon` or `planned` | `P3` |
| `medium` | `open` | `P4` |
| `low` | `immediate` | `P3` |
| `low` | `soon`, `planned`, or `open` | `P4` |

## 4. Lifecycle

An item passes through the following steps:

1. The reporter or the responsible agent files the item in the state `new`, one item per problem or decision, and links a duplicate instead of filing it again.
2. The responsible agent assesses importance and urgency, names who is responsible and by when, and sets the state `triaged`.
3. The responsible agent works on the item or delegates its actions, sets the state `in-progress`, and appends every step to the log.
4. An item that needs a decision or an outside answer gets the state `waiting` with `waiting_for`, and a decision states its options and a recommendation for the decider.
5. The item becomes `resolved` when every action is done or dropped and a decision is recorded in the decider's words.
6. The item becomes `closed` with `resolution` and `closed` once its result is incorporated where its last section names.

## 5. Item template

Every item copies the following template, replaces the placeholders in angle brackets, and keeps the seven sections in order; `Pending.` marks a section without content yet:

```markdown
---
title: "<Short title>"
document_type: "open-item"
status: "current"
version: "0.1.0"
language: "en-US"
author: "<Who filed the item>"
owner: "PoW Security Models"
last_updated: "<YYYY-MM-DD>"
design_authority: "Ingo Giebel"
parent: "README.md"
item_id: "OI-<YYYYMMDD>-<NN>"
kind: "<decision, problem, question, or risk>"
state: "new"
importance: "<critical, high, medium, or low>"
urgency: "<immediate, soon, planned, or open>"
priority: "<P1 to P4 from the priority matrix>"
reporter: "<Who reported it>"
source: "<Where the report came from>"
reported: "<YYYY-MM-DD>"
responsible: "<Who completes it>"
decider: "<Who decides, for a decision>"
due: "<YYYY-MM-DD>"
progress: "0/1"
---
# <Short title>

<One sentence that states the item and why it matters.>

## 1. Situation

<What happened or what must be decided, with the essence of the report.>

## 2. Assessment

<Why the importance and the urgency apply, and what happens if nothing is done.>

## 3. Options and recommendation

<The options with their advantages and drawbacks, and the recommended option with its reason.>

## 4. Decision

Pending.

## 5. Actions

Table 1 lists the actions of this item.

**Table 1.** Actions. `Action` states the step and its evidence, `Assignee and due` names who carries it out and by when, and `State` is `open`, `in-progress`, `done`, or `dropped`.

| Action | Assignee and due | State |
|---|---|---|
| <First step> | <Assignee>, <YYYY-MM-DD> | open |

## 6. Log

The log records every step in order:

- <YYYY-MM-DD> <Who>: filed the item.

## 7. Incorporation

Pending.
```
