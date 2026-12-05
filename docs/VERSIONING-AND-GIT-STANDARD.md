---
title: "Versioning and Git standard"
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
# Versioning and Git standard

This standard states the rules of standard set 2.0.1 for the versions, commits, branches, tags, releases, forges, mirrors, and continuous integration of PoW Security Models. It is generated from the rule catalog of Project Scaffolder and never edited by hand: project-specific rules belong in separate extension standards, deviations from a rule belong in waivers, and `project-scaffolder upgrade` replaces this file when a newer standard set is applied.

Each rule has a stable identifier, one statement that uses the keywords MUST, SHOULD, or MAY, a severity, a verification method, and the files it applies to. The command `project-scaffolder check` reports every violation of an automated rule as a finding with the rule identifier and the reason, and it turns every agent-assisted rule into a review task for the invoking agent.

## 1. Versions

These rules fix how products, packages, schemas, data, and documents are versioned.

### 1.1 VCS-001 Semantic versions

Every product, package, schema, data set, and document MUST carry a semantic version on its own axis.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Independent axes let each artifact signal its own compatibility. Sources: `SD-04` and `PS-STD-11`.

The review question is: Do the products, packages, schemas, data sets, and documents of the project carry semantic versions on independent axes?

### 1.2 VCS-002 Unstable versions

A version `0.y.z` MUST NOT be described as stable.

The rule has severity `error`, is answered as a review task by the invoking agent, and applies to `README.md` in every topology. Semantic versioning reserves stability promises for versions from 1.0.0 on. Sources: `SD-04`.

The review question is: Does this document avoid describing any `0.y.z` version as stable?

## 2. Commits and integration

These rules fix commit messages, branches, worktrees, integration, and the protection of history.

### 2.1 VCS-003 Commit subjects

Every commit subject MUST follow Conventional Commits as `type(scope): summary` in English and the imperative mood, with at most 72 characters.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Uniform subjects make histories searchable and release notes derivable. Sources: `SD-10` and `PS-STD-11`.

The review question is: Do the commit subjects since the last release tag follow `type(scope): summary` in the imperative mood with at most 72 characters?

### 2.2 VCS-004 Linear integration

Changes MUST reach `main` by fast-forward or rebase and never by a merge commit.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. A linear history keeps bisection and release deltas simple. Sources: `SD-12` and `PS-STD-11`.

The review question is: Did every change since the last release reach `main` without a merge commit?

### 2.3 VCS-005 Work branches

Every work branch MUST be named `<owner>/<topic>`.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. The owner prefix shows who is responsible for unintegrated work. Sources: `SD-12` and `PS-STD-11`.

The review question is: Are all work branches of the repository named `<owner>/<topic>`?

### 2.4 VCS-006 Additional worktrees

Every additional worktree MUST be a sibling of the canonical checkout named `<repository>-issue-<number>`.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Predictable worktree paths let agents find and clean up parallel work. Sources: `PS-WTR-04` and `PS-STD-11`.

The review question is: Are all additional worktrees siblings of the canonical checkout named `<repository>-issue-<number>`?

### 2.5 VCS-007 Integration authority

Integration into `main` MUST be performed only by the design authority or by an agent under a standing rule of the design authority that requires passing lanes and a CHANGELOG entry.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Integration rights follow the authority that answers for the default branch. Sources: `PS-STD-11`.

The review question is: Was every integration into `main` since the last release made by the design authority or under its standing rule?

### 2.6 VCS-008 Protected main

The canonical forge MUST protect `main` against deletion and against force pushes other than the release compaction that the manifest permits.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Protection keeps published history from being lost by mistake. Sources: `SD-12` and `SD-13`.

The review question is: Does the canonical forge protect `main` against deletion and force pushes, with an exception only for permitted release compaction?

### 2.7 VCS-009 History rewrite

A project MUST NOT rewrite published history unless its manifest records `history_compaction`, which permits only compacting the commits between two release tags.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. History stays unchanged by default, while projects with very large data volumes can opt into compaction. Sources: `SD-13` and `OD-14`.

The review question is: Was published history rewritten only by a release compaction that the manifest permits?

### 2.8 VCS-034 Canonical default-branch protection

When the project manifest declares `git.branch_protection` and a forge credential with permission to read branch protections is available, the canonical forge repository (Gitea via priority-ordered pattern matching or GitHub via branch protection readback) MUST enforce an effective branch-protection rule on its declared default branch matching mode, push allowlist, status checks, approvals, stale-approval dismissal, and force-push policy, reporting transport or API decode errors separately from HTTP 401/403 authorization skips.

The rule has severity `error`, is checked automatically, and applies to `project-manifest.json` in the topologies `standalone` and `umbrella`. Reading back the effective canonical branch-protection rule prevents accidental branch deletion or unauthorized history rewrites while keeping unreadable or unauthorized reads distinct from missing or weaker protection. Sources: `PS-CNF-07` and `PS-STD-11`.

## 3. Tags and releases

These rules fix what a release is, how it is tagged, and what it publishes.

### 3.1 VCS-010 Tag names

Every release tag MUST be named `vX.Y.Z` in a repository with one product and `<product>-vX.Y.Z` in a repository with several products or subprojects.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. The prefix tells which product a tag releases when one repository holds several. Sources: `SD-11` and `PS-STD-11`.

The review question is: Do all release tags of this project follow `vX.Y.Z` or, in a repository with several products, `<product>-vX.Y.Z`?

### 3.2 VCS-011 Release gate

Every release tag MUST be annotated and created only after `check-full` passed on the clean tagged revision and the design authority approved the release.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. A release is the approved and verified state of a revision, not merely a name for it. Sources: `SD-04`, `SD-16`, and `PS-STD-13`.

The review question is: Is every release tag annotated and was it created after `check-full` passed on the clean revision and the design authority approved it?

### 3.3 VCS-012 Release notes

Every release tag MUST have a release on the canonical forge whose notes summarize the CHANGELOG entries since the previous release.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. The forge release is where users look for what a version changed. Sources: `SD-16` and `PS-STD-13`.

The review question is: Does every release tag have a forge release whose notes summarize the CHANGELOG entries since the previous release?

### 3.4 VCS-013 Release artifacts

Every release artifact beyond the tagged source tree MUST be attached to the forge release together with its SHA-256 checksum.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Checksums let users verify downloaded artifacts against the release. Sources: `PS-STD-13`.

The review question is: Does every attached release artifact come with its SHA-256 checksum?

## 4. Forges, remotes, and mirrors

These rules fix the remotes of a repository and the publication to mirrors.

### 4.1 VCS-014 Credential-free remotes

Remote URLs MUST NOT contain user names, passwords, or tokens.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Credentials in URLs leak through configuration files, process listings, and logs. Sources: `PS-REM-07`.

The review question is: Are all remote URLs of the checkout free of user names, passwords, and tokens?

### 4.2 VCS-015 No mirror push URLs

Mirror targets MUST NOT be added as push URLs of `origin`.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Mirroring belongs to the canonical forge or to an explicit publication command, never to every push. Sources: `PS-REM-05`.

The review question is: Does `origin` have only its canonical push URL?

### 4.3 VCS-016 Disabled mirror

A mirror MUST be created as a private repository and configured on the canonical forge as a disabled push mirror until the design authority activates it.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. The mirror is ready for publication while nothing leaves the canonical forge without a decision. Sources: `SD-16` and `PS-FRG-03`.

The review question is: Is every mirror of the project private and disabled unless the design authority activated it?

### 4.4 VCS-017 Mirror publication

An activated mirror MUST receive only what the mirror mode of the project allows: every push for a continuous mirror and only release tags for release-only publication.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. The mirror mode decides what becomes public, so nothing else may reach the mirror. Sources: `PS-STD-13` and `PS-FRG-03`.

The review question is: Did the mirror receive only what the mirror mode of the project allows?

### 4.5 VCS-023 Default branch

The checkout MUST hold the default branch that the manifest records, and `origin/HEAD`, where it exists, MUST point to that branch.

The rule has severity `error`, is checked automatically, and applies to `project-manifest.json` in every topology. Agents, lanes, and mirrors rely on one default branch, so a disagreement sends work to the wrong branch. Sources: `PS-BRN-03` and `PS-CNF-06`.

### 4.6 VCS-024 Canonical default branch

The default branch SHOULD be `main`.

The rule has severity `warning`, is checked automatically, and applies to `project-manifest.json` in every topology. A deviation, such as `trunk`, is confirmed at creation but stays visible until the project adopts `main`. Sources: `PS-BRN-02` and `OD-03`.

### 4.7 VCS-025 Recorded object format

The manifest MUST record the object format that the repository uses.

The rule has severity `error`, is checked automatically, and applies to `project-manifest.json` in every topology. The object format decides which forges and mirrors can hold the repository, so the manifest must not misstate it. Sources: `PS-OBJ-01` and `PS-CNF-06`.

### 4.8 VCS-026 No user information in remote URLs

Remote URLs and push URLs of the checkout MUST NOT contain a password, a token, or a user name other than the SSH service user `git`.

The rule has severity `error`, is checked automatically, and applies to `project-manifest.json` in every topology. Credentials in Git configuration leak through logs, copies, and support requests, while the SSH service user names no person. Sources: `PS-REM-02` and `PS-CNF-06`.

### 4.9 VCS-028 Forge default branch

When a forge credential is available, the default branch of the canonical forge repository MUST equal the default branch that the manifest records.

The rule has severity `error`, is checked automatically, and applies to `project-manifest.json` in the topologies `standalone` and `umbrella`. A forge that offers another default branch sends clones, pull requests, and mirrors to the wrong branch. Sources: `PS-CNF-07` and `PS-BRN-03`.

### 4.10 VCS-029 Forge object format

When a forge credential is available, the canonical forge repository MUST use the object format that the manifest records.

The rule has severity `error`, is checked automatically, and applies to `project-manifest.json` in the topologies `standalone` and `umbrella`. Git cannot push between object formats, so a forge repository in another format can never receive the history. Sources: `PS-CNF-07` and `PS-OBJ-01`.

### 4.11 VCS-030 Recorded push mirrors

When a forge credential is available, the push mirrors of the canonical repository SHOULD match the mirrors of the manifest: a `release-only` mirror with the interval `0s` and without synchronization on push, a `continuous` mirror with either enabled, and no further mirror.

The rule has severity `warning`, is checked automatically, and applies to `project-manifest.json` in the topologies `standalone` and `umbrella`. A push mirror that synchronizes on its own publishes work that a release-only project withholds, and an unrecorded mirror escapes every review. Sources: `PS-CNF-07`, `PS-FRG-03`, and `SD-16`.

### 4.12 VCS-031 Forge visibility

When a forge credential is available, the report SHOULD name the visibility of the canonical forge repository, so that the design authority can confirm it.

The rule has severity `info`, is checked automatically, and applies to `project-manifest.json` in the topologies `standalone` and `umbrella`. Visibility is a decision of the design authority that the manifest does not record, so the checker reports it instead of judging it. Sources: `PS-CNF-07` and `PS-FRG-02`.

## 5. Continuous integration

These rules fix which lanes continuous integration runs, where, and what it retains.

### 5.1 VCS-018 Lanes in continuous integration

Continuous integration MUST run `check-fast` for every push to `main` and for every pull request.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Every integrated change is then verified on a clean machine, not only on the author's. Sources: `SD-17` and `PS-STD-14`.

The review question is: Does continuous integration run `check-fast` for every push to `main` and every pull request?

### 5.2 VCS-032 Configured runner labels

Every local CI validation job MUST declare runner labels. The generated fast-lane job MUST use the labels recorded for the repository.

The rule has severity `error`, is checked automatically, and applies to `.gitea/workflows/*.yml`, `.gitea/workflows/*.yaml`, `.forgejo/workflows/*.yml`, `.forgejo/workflows/*.yaml`, `.github/workflows/*.yml`, and `.github/workflows/*.yaml` in the topologies `standalone` and `umbrella`. Project-configured labels select runners with the required tools without assuming a particular installation. Sources: `PS-GEN-01`, `PS-STD-14`, and `PS-CNF-14`.

### 5.3 VCS-033 Runner identity

CI validation jobs MUST use a configured runner identity with only the access needed to check the project and upload its report.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in the topologies `standalone` and `umbrella`. A limited identity separates validation from operational and release credentials. Sources: `PS-GEN-01`, `PS-STD-14`, and `PS-CNF-14`.

The review question is: Does the configured runner use a limited identity without credentials for project writes or releases?

### 5.4 VCS-021 Report retention

Every continuous-integration run MUST keep the JSON check report as a run artifact for at least 14 days.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Retained reports let reviewers inspect findings of past runs. Sources: `PS-STD-14` and `PS-CNF-14`.

The review question is: Does every continuous-integration run keep its JSON check report for at least 14 days?

## 6. Waivers

These rules fix how a project records a deviation from a core rule.

### 6.1 VCS-022 Waiver form

Every deviation from a core rule MUST be recorded as a waiver in the project manifest with the rule identifier, the scope, the rationale, the approver, and the review date.

The rule has severity `error`, is verified in a manual review, and applies to the whole project, with its review task anchored at `project-manifest.json`, in every topology. Recorded waivers keep deviations visible, approved, and due for review instead of hidden in local habits. Sources: `PS-CNF-10` and `PS-STD-11`.

The review question is: Is every known deviation of the project from a core rule recorded as a waiver in the manifest?

### 6.2 VCS-027 Current waivers

Every waiver SHOULD carry a review date that has not passed.

The rule has severity `warning`, is checked automatically, and applies to `project-manifest.json` in every topology. A waiver is a temporary decision, so its review date makes sure that someone decides again. Sources: `PS-CNF-10`.

## 7. Changes in standard set 2.0.1

Review-20261202-01 hardening and ergonomic standard-set refinements: action-plan verification, anti-hollowing inventory and section-span checks, YAML-vs-table milestone parity, strict local SVG images, commit ancestry proofs, priority-based branch-protection readback, schema fixture verification, and expanded technical table/glossary/prose-link ergonomics. For this standard, the release changes `VCS-034`.
