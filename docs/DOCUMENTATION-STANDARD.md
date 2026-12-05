---
title: "Documentation standard"
document_type: "standard"
status: "normative"
version: "2.0.1"
language: "en-US"
author: "Project Scaffolder"
owner: "PoW Security Models"
last_updated: "2026-12-02"
design_authority: "Ingo Giebel"
parent: "README.md"
---
# Documentation standard

This standard states the rules of standard set 2.0.1 for the documents, milestone showcases, file names, and directories of PoW Security Models. It is generated from the rule catalog of Project Scaffolder and never edited by hand: project-specific rules belong in separate extension standards, deviations from a rule belong in waivers, and `project-scaffolder upgrade` replaces this file when a newer standard set is applied.

Each rule has a stable identifier, one statement that uses the keywords MUST, SHOULD, or MAY, a severity, a verification method, and the files it applies to. The command `project-scaffolder check` reports every violation of an automated rule as a finding with the rule identifier and the reason, and it turns every agent-assisted rule into a review task for the invoking agent.

## 1. Frontmatter

These rules fix the metadata block at the start of every Markdown document.

### 1.1 DOC-001 Frontmatter block

Every Markdown document MUST begin on its first line with a YAML frontmatter block that opens and closes with a line `---`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Tools, agents, and Obsidian read title, type, status, and ownership from one predictable place. Sources: `OD-01` and `PS-CNF-05`.

### 1.2 DOC-041 Frontmatter keys and order

The frontmatter MUST contain the ten keys `title`, `document_type`, `status`, `version`, `language`, `author`, `owner`, `last_updated`, `design_authority`, and `parent` in this order, MAY follow them only with the optional keys of its document type in their order, namely `last_verified` and `reference_key` for a `reference-record` and the item keys of the open-item register for an `open-item`, and MUST NOT contain other keys.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. A fixed key set in a fixed order makes every document comparable and every omission visible. Sources: `OD-01`, `PS-STD-07`, `PS-DOC-17`, `PS-CNF-05`, and `SD-25`.

### 1.3 DOC-003 Quoted frontmatter values

Every frontmatter line MUST have the form `key: "value"` with a double-quoted string value.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Quoted values keep dates, versions, and identifiers as text in every YAML parser. Sources: `OD-01` and `PS-CNF-05`.

### 1.4 DOC-042 Document type

The value of `document_type` MUST be one of `readme`, `concept`, `architecture`, `engineering-note`, `operations-guide`, `runbook`, `source-guide`, `standard`, `glossary`, `reference-index`, `reference-record`, `evidence`, `schema-guide`, `changelog`, and `open-item`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. A controlled vocabulary lets tools and readers classify documents across the Diataxis documentation modes (tutorials, how-to guides, reference, and explanation) and ISO/IEC/IEEE 26514:2022 user-information types without guessing. Sources: `OD-01`, `PS-CNF-05`, and `SD-25`.

### 1.5 DOC-005 Status

The value of `status` MUST be one of `draft`, `normative`, `current`, `provisional`, `retained-evidence`, and `superseded`, where `provisional` marks a document that is in force until the design authority accepts it.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. The status states the authority of a document, which readers must know before they rely on it. Sources: `OD-01` and `PS-CNF-05`.

### 1.6 DOC-006 Document version

The value of `version` MUST be a semantic version of the form `MAJOR.MINOR.PATCH`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Semantic versions show whether a change can break readers who rely on the document. Sources: `OD-01` and `PS-CNF-05`.

### 1.7 DOC-007 Document language

The value of `language` MUST be `en-US`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. American English is the project language of every covered project. Sources: `OD-01`, `PS-DOC-15`, and `PS-NFR-06`.

### 1.8 DOC-008 Update date

The value of `last_updated` MUST be an ISO 8601 calendar date of the form `YYYY-MM-DD`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. ISO 8601 dates sort correctly and cannot be misread across locales. Sources: `OD-01`, `PS-DOC-15`, and `PS-CNF-05`.

### 1.9 DOC-009 Owner display name

The value of `owner` MUST equal the project display name recorded in the project manifest.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. The display name identifies the owning project uniformly, while the slug stays in the manifest. Sources: `OD-01` and `PS-IDN-01`.

### 1.10 DOC-010 Parent document

The value of `parent` MUST name an existing document relative to the directory of the document.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. The parent chain lets readers and tools navigate from every document to its index. Sources: `OD-01` and `PS-CNF-05`.

### 1.11 DOC-031 Reference records

Store each active reference record directly in `literature/`. Its `reference_key` MUST match its file name without `.md`, and `last_verified` MUST be an ISO 8601 date of the form `YYYY-MM-DD`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. The verification date shows how current a source record is, and a key equal to the file name lets every citation resolve to exactly one record. Sources: `OD-01` and `PS-DOC-17`.

## 2. Headings, paragraphs, and lists

These rules fix the title, the opening paragraph, the section numbering, and the layout of paragraphs and lists.

### 2.1 DOC-011 Title heading

A document MUST contain exactly one level-one heading, placed on the line directly after the frontmatter and equal to the value of `title`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. One title in one place keeps the document title and its metadata from drifting apart. Sources: `OD-01`, `PS-DOC-02`, and `PS-CNF-05`.

### 2.2 DOC-012 Opening paragraph

The title heading MUST be followed by a prose paragraph before any other heading, list, table, or code block.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Readers learn what a document is for before they meet its details. Sources: `OD-01` and `PS-DOC-02`.

### 2.3 DOC-013 Purpose and scope

The opening paragraph MUST explain why the document exists, what it covers, and how it fits into the project. Give this overview before procedures, inventories, or implementation details.

The rule has severity `warning`, is answered as a review task by the invoking agent, and applies to `**/*.md` in every topology. Software can find the opening paragraph but cannot judge whether it states audience, task scope, and Diataxis mode upfront as recommended by ISO/IEC/IEEE 26514:2022. Sources: `PS-DOC-02` and `PS-CNF-08`.

The review question is: Does the opening paragraph state what the document is for and what it covers?

### 2.4 DOC-014 Blank line after headings

Every heading MUST be followed by a blank line.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Blank lines keep headings visually separate and match common Markdown tooling. Sources: `OD-01` and `PS-CNF-05`.

### 2.5 DOC-015 Numbered sections

Level-two headings MUST be numbered `N.` from 1 without gaps, and level-three headings MUST be numbered `N.M` within their section; changelogs are exempt because their headings are entry identifiers, `docs/RESOURCES.md` uses `### RES-NN <title>` resource headings under `PS-RES-01`, and documents with `document_type: "glossary"` MAY use unnumbered `### <Term>` headings.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` except `**/CHANGELOG.md` in every topology. Numbered sections can be cited precisely across documents and reviews. Sources: `OD-01`, `PS-CNF-05`, and `PS-RES-01`.

### 2.6 DOC-016 One line per paragraph

Every paragraph and every list item MUST occupy exactly one physical line outside frontmatter, code blocks, and tables.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. A paragraph on one physical line makes every change to the paragraph one changed line, so a diff shows the edited paragraphs and a comment or a review can name a paragraph by its line number, without a reflow of unchanged text. Sources: `OD-01`, `PS-STD-07`, and `PS-CNF-05`.

### 2.7 DOC-017 Introduced lists

Every list MUST be preceded by a sentence that ends with a colon and states what the list enumerates.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. An introducing sentence tells the reader what the items have in common. Sources: `OD-01` and `PS-CNF-05`.

### 2.8 DOC-018 Concise list items

Every list item MUST be a concise single-clause item, and longer content MUST become a subsection; retained evidence keeps the form of its observation date.

The rule has severity `warning`, is answered as a review task by the invoking agent, and applies to `**/*.md` except documents with status `retained-evidence` in every topology. Short list items are easy to scan, while sections keep longer arguments structured. Sources: `OD-01` and `PS-CNF-08`.

The review question is: Are all list items concise single-clause items, or should a long item become a subsection?

### 2.9 DOC-054 Binding requirements

Every project MUST hold BINDING-REQUIREMENTS.md in its root with a `Rationale` column instead of internal chat sources, no internal agent review orderings or chat identifiers, a remedy for every known departure, and a mandatory read instruction in AGENTS.md.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. Design authority decisions must remain visible to the agents that plan, implement, and review a change without leaking internal chat identifiers. Sources: `PS-DOC-24`.

### 2.10 DOC-057 Offline resource inventory

Every project MUST keep a UTF-8 resource inventory in `docs/RESOURCES.md` with valid resource records or an explicit statement that no resources are required, cross-checking declared `software_ref` fields against `docs/SOFTWARE.md`. Checking the inventory MUST NOT execute resource commands.

The rule has severity `error`, is checked automatically, and applies to `docs/RESOURCES.md` in every topology. Machine-readable inventories document operational dependencies without contacting them during conformance checks. Sources: `PS-DOC-20`, `PS-RES-01`, `PS-RES-02`, `PS-RES-03`, and `PS-RES-04`.

### 2.11 DOC-058 Software inventory

Every project MUST keep a UTF-8 software inventory in `docs/SOFTWARE.md` distinguishing `development-tool` and `runtime` roles, optional `version_check` probes, and `resources` references valid against `docs/RESOURCES.md` (or an explicit empty inventory).

The rule has severity `error`, is checked automatically, and applies to `docs/SOFTWARE.md` in every topology. A machine-readable inventory separates development tools and runtime dependencies from recorded software observations and resource instances. Sources: `PS-DOC-13`.

### 2.12 DOC-059 Required software pins

The recorded software observation MUST satisfy the required pin when one is declared, and pins for `rust`, `python`, and `project-scaffolder` MUST agree with `programs/rust/rust-toolchain.toml`, `programs/python/.python-version`, and `project-manifest.json` when present.

The rule has severity `error`, is checked automatically, and applies to `docs/SOFTWARE.md` in every topology. Offline comparison reports recorded versions without running tools and fails only on an unsatisfied required pin. Sources: `PS-DOC-13`.

## 3. Tables

These rules fix how tables are introduced, captioned, and sized.

### 3.1 DOC-019 Table caption

Every table MUST be preceded by a caption paragraph `**Table N.**`, numbered from 1 without gaps, and the text before the caption MUST mention the table as `Table N`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Captions and mentions make tables citable and tell the reader why a table follows. Sources: `OD-01` and `PS-CNF-05`.

### 3.2 DOC-020 Table columns

A table MUST NOT have more than three columns, or five columns in documents of type `concept`, `architecture`, `standard`, `schema-guide`, `evidence`, `operations-guide`, `runbook`, or `engineering-note`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Narrow tables stay readable in Obsidian, forge views, and terminals, while technical specifications may use up to five columns for protocol matrices and error catalogs. Sources: `OD-01`, `PS-CNF-05`, and `PS-STD-07`.

### 3.3 DOC-021 Table row width

A table row MUST NOT exceed 240 visible characters, or 320 visible characters in documents of type `concept`, `architecture`, `standard`, `schema-guide`, `evidence`, `operations-guide`, `runbook`, or `engineering-note`, counting link labels but neither link targets, backticks, nor `<br>` markup.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Bounded rows avoid horizontal scrolling and push long explanations into prose while giving technical specification tables room for structured columns. Sources: `OD-01`, `PS-CNF-05`, and `PS-STD-07`.

## 4. Figures

These rules fix how standalone vector diagrams are embedded and captioned in Markdown documents.

### 4.1 DOC-061 Figure caption

Every Markdown image MUST embed a local relative standalone `.svg` vector diagram (rejecting external URL schemes, absolute paths, and non-`.svg` files) with non-empty alternative text and MUST be accompanied directly above or below (separated by one blank line) by a caption paragraph `**Figure N.**`, numbered from 1 without gaps.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` except documents with status `retained-evidence`, `historical`, and `superseded` in every topology. Standalone SVG diagrams with accessible alt text and sequential figure captions keep architecture and concept documents diffable, portable, and citable. Sources: `OD-01`, `PS-STD-07`, and `PS-CNF-05`.

## 5. Links

These rules fix how documents link to each other.

### 5.1 DOC-022 Resolvable links

Every relative link target MUST resolve to an existing file or directory.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Broken links send readers and agents nowhere and hide moved or deleted documents. Sources: `PS-CNF-05`.

### 5.2 DOC-023 Link labels

In two-column directory index tables of `README.md` (`Entry`, `Document`, `File`, or `Path` paired with `Responsibility`, `Purpose`, `Role`, `Description`, or `Contents`), the label of a link to a Markdown document MUST equal the target base name without directory and without `.md` (or, for `README.md`, `README` or its directory name); in narrative prose and other tables, the label MAY match or contain that base name as whole words case-insensitively with hyphens or underscores written as spaces.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Directory indices stay mechanically uniform while narrative prose can name linked documents naturally without exposing paths. Sources: `OD-01`, `PS-CNF-05`, and `PS-STD-07`.

### 5.3 DOC-060 Resolvable identifiers

Explicit project-local specification, decision, binding-requirement, resource, software, open-item, and manifest-declared `requirement_prefixes` identifiers cited in active documentation MUST resolve to a defined entry in their canonical source document, with custom `requirement_prefixes` resolved strictly against structured definition sites (headings, table column 1, paragraph or list lead-ins, or YAML `id:` lines) in `concept/REQUIREMENTS.md`.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. Resolving cross-document identifiers mechanically enforces ISO/IEC/IEEE 26514:2022 technical accuracy and catches typoed requirement, decision, resource, software, and open-item references outside historical changelogs, reviews, and retained evidence. Sources: `PS-CNF-05`.

## 6. Changelogs

These rules fix the structure and order of changelog entries.

### 6.1 DOC-024 Changelog entries

Every level-two heading of a changelog MUST be an entry identifier `CHG-YYYYMMDD-NNN`, followed by a fenced `yaml` block with the keys `id`, `date`, `author`, `category`, `scope`, and `breaking`, whose `id` equals the heading and whose `date` matches it, and by a prose paragraph.

The rule has severity `error`, is checked automatically, and applies to `**/CHANGELOG.md` in every topology. Structured entries let tools trace every change to its date, author, and scope. Sources: `OD-01` and `PS-CNF-05`.

### 6.2 DOC-025 Changelog order

Changelog entries MUST appear newest first, in strictly descending order of their identifiers.

The rule has severity `error`, is checked automatically, and applies to `**/CHANGELOG.md` in every topology. Newest-first ordering lets readers inspect the latest verified change immediately while preserving ISO/IEC/IEEE 29148:2018 change-history traceability and making duplicate IDs visible. Sources: `OD-01` and `PS-CNF-05`.

## 7. Language and file names

These rules fix the spelling of prose and the characters of file and directory names.

### 7.1 DOC-026 American spellings

Prose MUST use the American spelling of every word that Table 1 lists.

The rule has severity `error`, is checked automatically, and applies to `**/*.md` in every topology. American English is the project language per the Google Developer Documentation Style Guide; the list names the British forms that agents produce most often and pairs with automated `typos` and Vale checks. Sources: `PS-STD-07`, `PS-CNF-05`, and `PS-NFR-06`.

**Table 1.** British forms that the checker reports and the American forms that replace them.

| British form | American form |
| --- | --- |
| `analyse` | analyze |
| `analysed` | analyzed |
| `artefact` | artifact |
| `behaviour` | behavior |
| `cancelled` | canceled |
| `catalogue` | catalog |
| `centre` | center |
| `colour` | color |
| `defence` | defense |
| `favour` | favor |
| `grey` | gray |
| `honour` | honor |
| `initialise` | initialize |
| `labelled` | labeled |
| `licence` | license |
| `modelling` | modeling |
| `optimise` | optimize |
| `organisation` | organization |
| `organise` | organize |
| `programme` | program |
| `realise` | realize |
| `recognise` | recognize |
| `standardise` | standardize |
| `summarise` | summarize |
| `travelling` | traveling |
| `utilise` | utilize |

### 7.2 DOC-027 File names

File and directory names MUST consist only of ASCII letters, digits, hyphens, underscores, and dots.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. Names without spaces or special characters work in every shell, URL, and forge. Sources: `PS-CNF-05`.

## 8. Directory documents

These rules fix the required documents, which directories carry a README and a CHANGELOG, and what a README lists.

### 8.1 DOC-028 README and CHANGELOG pairs

The project root, every directory on the first and second level, and every deeper directory that contains Markdown documents MUST contain `README.md` and `CHANGELOG.md`, except that `reviews/` contains no `CHANGELOG.md`.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. Every documented directory explains itself and records its own changes, while code and data directories stay free of boilerplate. Sources: `OD-06` and `PS-DOC-03`.

### 8.2 DOC-043 README content table

The `README.md` of a directory MUST link to every file and subdirectory of that directory except itself, hidden entries, the plain legal files that their Markdown twins represent, generated dated status report HTML files, and the items of the open-item register, whose overview the command `items` generates. The project README MUST have one directory table with the columns `Entry` and `Responsibility` (or `Purpose`). Give each required entry its own row with a direct link and a description of its role.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. A complete index lets readers and agents find every part of a directory from its README. Sources: `PS-DOC-03` and `SD-25`.

### 8.3 DOC-040 Complete document set

Every project MUST contain every document of the generated document set that applies to its topology, modules, and license, except the files that only new repositories receive.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. A complete document set gives every project the same entry points for readers, agents, and tools. Sources: `PS-DOC-01`, `OD-06`, and `PS-STD-07`.

## 9. Legal files

These rules fix the relation between the plain legal files and their Markdown twins.

### 9.1 DOC-030 Legal twins

`LICENSE.md` and `NOTICE.md` MUST reproduce the complete text of `LICENSE` and `NOTICE` unchanged in one fenced `text` block.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. Obsidian needs Markdown link targets, and the legal text must not diverge from the plain files. Sources: `OD-07`, `PS-DOC-06`, and `PS-DOC-07`.

## 10. Reviews

These rules fix the templates, the names, and the lifecycle of review documents.

### 10.1 DOC-033 Review templates

The directory `reviews/` MUST contain `review-template.md` and `action-plan-template.md`.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. Reviews and their action plans share one structure that agents can fill in and the checker can read. Sources: `OD-01`, `PS-STD-07`, and `SD-02`.

### 10.2 DOC-034 Review names

Every review in `reviews/` MUST be named `review-YYYYMMDD-NN.md`, and its action plan `review-YYYYMMDD-NN-action-plan.md`.

The rule has severity `error`, is checked automatically, and applies to `reviews/**` except `reviews/README.md`, `reviews/CHANGELOG.md`, `reviews/review-template.md`, and `reviews/action-plan-template.md` in every topology. The date and the sequence number order the reviews and pair each action plan with its review. Sources: `OD-01` and `PS-STD-07`.

### 10.3 DOC-035 Unchanged receipt

A received review MUST be committed unchanged before it receives verdicts in its template fields.

The rule has severity `error`, is verified in a manual review, and applies to `reviews/review-*.md` except `reviews/review-template.md` in every topology. The first commit preserves what the reviewer wrote, so every later verdict stays distinguishable from the finding. Sources: `OD-01` and `PS-STD-07`.

The review question is: Does the Git history show that this review was committed unchanged before its verdicts were added?

### 10.4 DOC-036 Review retention

A completed review and its action plan MUST remain in `reviews/` until the next release tag, which removes them.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `reviews/review-*.md` except `reviews/review-template.md` in every topology. Open and recently completed reviews stay visible during the cycle, while releases carry no review history. Sources: `OD-01` and `PS-STD-07`.

The review question is: Is this review still open, or was it completed after the latest release tag, so that it may still remain?

### 10.5 DOC-053 Clean acceptance status

Before a release tag, every finding of every review in `reviews/` MUST have a verdict other than `pending` and be done or deferred to a later milestone or release recorded in the plan and next steps, and every companion action plan (`reviews/review-YYYYMMDD-NN-action-plan.md`) MUST satisfy header, decision, acyclic package-dependency, parent-finding coverage, and completion evidence checks.

The rule has severity `error`, is checked automatically, and applies to `reviews/review-*.md` except `reviews/review-template.md` in every topology. The completed reviews leave the repository before the tag, so every finding must be resolved or carried into the plan, or it is lost. Sources: `PS-STD-15` and `OD-01`.

## 11. Open-item register

These rules fix the register of the decisions, problems, questions, and risks that the concepts and the milestone plan of a project do not answer yet, and its generated overview.

### 11.1 DOC-044 Item files and keys

Every document in `open-items/` other than `README.md` and `CHANGELOG.md` MUST be an item with the document type `open-item`, named `OI-YYYYMMDD-NN-<slug>.md` after its `item_id`, and MUST carry the required item keys with the defined values: `kind` one of `decision`, `problem`, `question`, and `risk`; `state` one of `new`, `triaged`, `in-progress`, `waiting`, `resolved`, and `closed`; `importance` one of `critical`, `high`, `medium`, and `low`; `urgency` one of `immediate`, `soon`, `planned`, and `open`; dates of the form `YYYY-MM-DD`; and `progress` of the form `<done>/<total>`.

The rule has severity `error`, is checked automatically, and applies to `open-items/*.md` except `open-items/README.md`, `open-items/CHANGELOG.md`, and `open-items/OVERVIEW.md` in every topology. Fixed keys and values let agents file, sort, and complete items without interpretation. Sources: `PS-STD-07` and `SD-25`.

### 11.2 DOC-045 Item priority

The `priority` of an item MUST follow from its `importance` and `urgency` by the priority matrix of the register: `P1` for critical with immediate or soon urgency and for high with immediate urgency, `P2` for critical with planned or open urgency, high with soon or planned urgency, and medium with immediate urgency, `P3` for high with open urgency, medium with soon or planned urgency, and low with immediate urgency, and `P4` otherwise.

The rule has severity `error`, is checked automatically, and applies to `open-items/*.md` except `open-items/README.md`, `open-items/CHANGELOG.md`, and `open-items/OVERVIEW.md` in every topology. A derived priority orders every register the same way and cannot drift from the assessment. Sources: `PS-STD-07` and `SD-25`.

### 11.3 DOC-046 Item state and sections

An item MUST have the seven sections `1. Situation` to `7. Incorporation` of the template in order with the actions table of three columns; a decision MUST name its `decider`, a waiting item its `waiting_for`, and a closed item exactly then its `resolution` and `closed` date; a resolved or closed item MUST have no open action, a decided item MUST record its decision, and a closed item MUST state where its result was incorporated.

The rule has severity `error`, is checked automatically, and applies to `open-items/*.md` except `open-items/README.md`, `open-items/CHANGELOG.md`, and `open-items/OVERVIEW.md` in every topology. The state tells every agent what is still missing, and closing requires that the result reached the concepts or the milestone plan. Sources: `PS-STD-07` and `SD-25`.

### 11.4 DOC-047 Item progress

The `progress` of an item SHOULD state the number of done actions and of all actions that are not dropped, as its actions table yields them.

The rule has severity `warning`, is checked automatically, and applies to `open-items/*.md` except `open-items/README.md`, `open-items/CHANGELOG.md`, and `open-items/OVERVIEW.md` in every topology. The overview shows the progress without reading every item. Sources: `PS-STD-07` and `SD-25`.

### 11.5 DOC-048 Item due dates

An item whose due date has passed SHOULD be resolved or closed.

The rule has severity `warning`, is checked automatically, and applies to `open-items/*.md` except `open-items/README.md`, `open-items/CHANGELOG.md`, and `open-items/OVERVIEW.md` in every topology. An overdue item needs attention or a new, recorded due date. Sources: `PS-STD-07` and `SD-25`.

### 11.6 DOC-049 Ignored overview

The generated overview `open-items/OVERVIEW.md` MUST be ignored by Git, because every run of the command `items` replaces it.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. A generated overview in Git would conflict with every change of an item and go stale at once. Sources: `SD-25`.

## 12. Project status and milestone plan

These rules make the project status and the milestone plan show at a glance which milestone is current, what was completed when, and what comes next.

### 12.1 DOC-050 Milestone status table

The project status `docs/PROJECT-STATUS.md` MUST contain a milestone status table whose first two header cells start with `Milestone` and `Status`, with one row for every milestone of the first milestone table of `docs/MILESTONES.md` and for no other, each row starting with a milestone identifier of the form `M` and a number with an optional suffix, such as `M1` or `M1a`, and every status MUST start with `Planned`, `Current`, `Dormant`, `Accepted`, `Released`, or `Withdrawn`.

The rule has severity `error`, is checked automatically, and applies to `docs/PROJECT-STATUS.md` in every topology. One table of every milestone with its status shows at a glance what was completed when and what comes next, and the fixed status words let tools read it. Sources: `PS-DOC-19`.

### 12.2 DOC-051 Current milestone

At most one milestone of the status table MAY have the status `Current`, an `active` project without a `Dormant` milestone MUST have one `Current` milestone while any milestone is `Planned`, a `dormant` or `archived` project MUST NOT mark a milestone `Current` or `in-progress`, every row of the milestone table of `docs/MILESTONES.md` MUST state the same status in parentheses after the milestone title, and every fenced `yaml milestone` `state` MUST agree with `docs/PROJECT-STATUS.md`.

The rule has severity `error`, is checked automatically, and applies to `docs/PROJECT-STATUS.md` in every topology. Readers and agents must see whether work is active or dormant without inventing a fake active milestone for dormant projects, and the plan and the status must not drift apart. Sources: `PS-DOC-19`.

### 12.3 DOC-052 Current project status

The project status MUST state the latest release, the current milestone, the open review cycle with its findings, and the next steps as they stand after the latest change, consistent with the milestone plan.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `docs/PROJECT-STATUS.md` in every topology. A status that lags behind the work misleads the design authority and the agents that plan the next steps. Sources: `PS-DOC-19`.

The review question is: Do the project status and the milestone plan state the latest release, the current milestone, the open reviews with their findings, and the next steps as they stand now?

### 12.4 DOC-055 Offline project vision

Every project MUST keep a self-contained, inert root vision in `VISION.html` with purpose, non-goals, goals, current status, inert inline CSS, safe inline SVG markup (allowing `<defs>`, `<marker>`, `<tspan>`, presentation attributes, and `#id`-only internal marker fragments), and checked repository-relative links.

The rule has severity `error`, is checked automatically, and applies to `VISION.html` in every topology. The project vision is authoritative orientation without relying on remote assets, broken links, or unsafe inline CSS. Sources: `PS-DOC-22`.

### 12.5 DOC-062 Specification transfer completeness

When `project-manifest.json` declares `specification_transfer`, every listed predecessor artifact MUST have a unique non-empty `source_path`, match any declared or present legacy artifact inventory (covering every normative predecessor document and schema and verifying `source_blob` when set), and either transfer to a non-historical `concept/*.md` with exact `target_sections` each containing at least three substantive body lines and structured `covered_requirements` in `concept/REQUIREMENTS.md`, transfer to a compiling `configuration/**/*.schema.json`, or carry an authority-approved `deferred` (bound to a `Dormant` or `Planned` milestone) or `withdrawn` disposition with a non-trivial rationale.

The rule has severity `error`, is checked automatically, and applies to `project-manifest.json` in every topology. Machine-checking predecessor specification mappings prevents project adoption or extraction from silently dropping design content or reducing normative concepts to historical stubs. Sources: `PS-MIG-08` and `PS-CNF-05`.

### 12.6 DOC-063 Substantive vision and glossary

Once a project declares `specification_transfer` or has an `Accepted` or `Released` milestone after its `showcase_baseline`, `VISION.html` SHOULD replace generated template placeholders in visible tokenized text with at least 40 non-whitespace visible characters in each required section (`purpose`, `non-goals`, `goals`, `status`), and `docs/GLOSSARY.md` SHOULD define at least one substantive term (`###` subsection with body prose or populated table row).

The rule has severity `warning`, is checked automatically, and applies to `VISION.html` and `docs/GLOSSARY.md` in every topology. Flagging unedited template boilerplate catches hollow migrations and neglected documentation while leaving newly scaffolded M0 skeletons and mechanical 1.2.0 upgrades clean. Sources: `PS-DOC-22` and `PS-MIG-08`.

### 12.7 DOC-056 Project status report layout

Every project MUST have a root `status-reports/` directory with its README and CHANGELOG.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. The canonical location keeps reporting history recognizable and navigable. Sources: `PS-DOC-23`.

## 13. Obsidian vault

These rules fix how the Obsidian vault of a project is configured and kept out of Git.

### 13.1 DOC-037 Ignored vault

The vault configuration `.obsidian/` MUST be ignored by Git.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology. The vault holds per-user state and downloaded plugins that do not belong in the repository. Sources: `PS-OBS-04` and `SD-14`.

### 13.2 DOC-038 Vault profile

The vault SHOULD use the profile of the standard set: preview as default view, unsupported files shown, the `moonstone` theme with the `Blue Topaz` CSS theme, and the community plugins `vscode-editor` and `codeblock-customizer`.

The rule has severity `warning`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. One profile lets every project open with the same reading view and code-block rendering. Sources: `PS-OBS-02` and `SD-14`.

The review question is: Does the local vault `.obsidian/` of the project use the profile of the standard set?

## 14. Milestone showcases

These rules verify milestone evidence structure, accessibility, size, privacy, or acceptance.

### 14.1 SHW-001 Inert showcase structure

Every showcase MUST match the inert HTML profile with its fixed chapter identifiers.

The rule has severity `error`, is checked automatically, and applies to `docs/showcase/**` in every topology, including content areas. A predictable offline profile prevents active content and makes every evidence chapter addressable. Sources: `PS-SHW-01` and `PS-SHW-03`.

### 14.2 SHW-002 Showcase metadata

Every showcase MUST declare schema-conforming metadata for the milestone named by its file.

The rule has severity `error`, is checked automatically, and applies to `docs/showcase/**` in every topology, including content areas. A typed evidence record distinguishes a draft from accepted work and identifies the reviewed revision. Sources: `PS-SHW-03` and `PS-SHW-06`.

### 14.3 SHW-003 Local showcase references

Every showcase asset reference MUST identify a local fragment or a permitted file contained in `docs/`, with milestone raster assets placed under `docs/showcase/<milestone>/`.

The rule has severity `error`, is checked automatically, and applies to `docs/showcase/**` in every topology, including content areas. Opening a showcase must not fetch from external hosts or read files outside its documentation boundary. Sources: `PS-SHW-03` and `PS-SHW-04`.

### 14.4 SHW-004 Reproducible showcase header

The generated showcase section MUST reproduce byte for byte from its recorded reviewed revision.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `docs/showcase/*.html` in every topology, including content areas. Regeneration from the reviewed commit, not the wall clock or working tree, detects altered generated evidence. Sources: `PS-SHW-05`.

The review question is: With the recorded commit available locally, does `project-scaffolder showcase M<id> --check` reproduce the generated section byte for byte?

### 14.5 SHW-005 Accessible showcase HTML

Every showcase MUST satisfy the offline accessibility profile for language, title, headings, images, tables, and print.

The rule has severity `error`, is checked automatically, and applies to `docs/showcase/**` in every topology, including content areas. Evidence needs to remain readable with assistive technology and on paper. Sources: `PS-SHW-03`.

### 14.6 SHW-006 Accepted showcase evidence

Every accepted or released milestone after the showcase baseline MUST bind an accepted showcase to a real Git commit object that is an ancestor of `HEAD` and matches the recorded design authority acceptance, and `README.md` and `docs/PROJECT-STATUS.md` MUST link the latest milestone showcase.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology, including content areas. A draft or a mismatched revision is not acceptance evidence. Sources: `PS-SHW-06`.

### 14.7 SHW-007 Showcase secret scanning

Showcase text and decoded payloads MUST pass the secret scan.

The rule has severity `error`, is checked automatically, and applies to `docs/showcase/**` in every topology, including content areas. Showcases are committed and may be mirrored; findings never include the detected value. Sources: `PS-SHW-07` and `PS-SHW-08`.

### 14.8 SHW-008 Showcase byte budget

Showcase evidence MUST stay within the HTML, individual image, and combined byte limits.

The rule has severity `error`, is checked automatically, and applies to `docs/showcase/**` in every topology, including content areas. The 1 MiB HTML, 500 KiB image, and 5 MiB combined limits protect offline use and repository growth. Sources: `PS-SHW-04` and `PS-SHW-08`.

### 14.9 SHW-009 Showcase size advisory

Showcase HTML SHOULD not exceed 512 KiB.

The rule has severity `warning`, is checked automatically, and applies to `docs/showcase/**` in every topology, including content areas. The advisory gives maintainers a chance to reduce the HTML before the hard limit. Sources: `PS-SHW-04`.

### 14.10 SHW-010 Raster review record

Every showcase raster asset MUST match a recorded image digest, reviewer, and date.

The rule has severity `error`, is checked automatically, and applies to `docs/showcase/**` in every topology, including content areas. The mechanical match detects stale or missing review records; it does not inspect the pixels. Sources: `PS-SHW-07` and `PS-SHW-08`.

### 14.11 SHW-011 Recorded showcase baseline

A declared showcase baseline MUST name an accepted or released milestone in the project plan and status.

The rule has severity `error`, is checked automatically, and applies to `**` in every topology, including content areas. The recorded baseline defines which milestones need a showcase. Sources: `PS-SHW-02`.

### 14.12 SHW-012 Database evidence provenance

Showcase database sample data MUST be synthetic or explicitly approved, never production rows.

The rule has severity `error`, is verified in a manual review, and applies to `docs/showcase/*.html` in every topology, including content areas. An automated check cannot establish the origin or approval of a sample from its bytes alone. Sources: `PS-SHW-07`.

The review question is: Can the reviewer verify that every database sample is synthetic or explicitly approved and contains no production rows?

### 14.13 SHW-013 Raster evidence privacy

Every showcase raster asset MUST be inspected for private information before publication.

The rule has severity `error`, is verified in a manual review, and applies to `docs/showcase/*.html` in every topology, including content areas. A recorded digest and a text scan cannot inspect the image itself. Sources: `PS-SHW-07`.

The review question is: Did the named reviewer inspect the actual raster assets for sensitive information?

### 14.14 SHW-014 Showcase evidence coverage

Showcase chapters MUST accurately cover the milestone's results, including justified not-applicable declarations.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `docs/showcase/*.html` in every topology, including content areas. Valid markup cannot establish that the examples work, the limits are honest, or omissions are justified. Sources: `PS-SHW-01` and `PS-SHW-05`.

The review question is: Do the working output, interface walkthroughs, and not-applicable reasons agree with the reviewed revision, manifest, and resource inventory?

## 15. Changes in standard set 2.0.1

Review-20261202-01 hardening and ergonomic standard-set refinements: action-plan verification, anti-hollowing inventory and section-span checks, YAML-vs-table milestone parity, strict local SVG images, commit ancestry proofs, priority-based branch-protection readback, schema fixture verification, and expanded technical table/glossary/prose-link ergonomics. For this standard, the release changes `DOC-015`, `DOC-020`, `DOC-021`, `DOC-023`, `DOC-051`, `DOC-053`, `DOC-060`, `DOC-061`, `DOC-062`, `DOC-063`, and `SHW-006`.
