# Add Documentation Build To CI And Maintenance Guidance

## Issue Metadata

- **ID:** `T0016`
- **Title:** `Add Documentation Build To CI And Maintenance Guidance`
- **Status:** `Blocked`
- **Type:** `Documentation`
- **Related Work:** `T0010`, `T0011`, `T0012`, `T0013`, `T0014`, `T0015`, `.github/workflows/ci.yml`, `README.md`, `.documentation/documentation/README.md`

## Summary

Wire the completed documentation site into CI and add concise maintenance guidance. The result should prevent broken docs references from merging and tell contributors when to update source-independent package docs.

## Problem Statement

- **Current behavior:** CI does not build documentation because no docs site exists yet. The full docs site and agent-facing map from `T0010`-`T0015` are not complete.
- **Desired behavior:** CI installs docs dependencies, builds docs with warnings as errors, and repository docs explain how to keep package docs current.
- **Why this matters:** Source-independent docs must stay synchronized with public API, examples, packet semantics, and hardware behavior.

## Scope

### In Scope

- Update CI to install `.[dev,docs]` and run the Sphinx build command.
- Update README with docs entry points and local docs build command.
- Update internal documentation guidance to distinguish public package docs under `docs/` from internal evidence under `.documentation/`.
- Add concise maintenance guidance for updating docs when public API, packet semantics, examples, hardware workflows, or safety notes change.

### Out of Scope

- Do not publish docs to GitHub Pages or another host.
- Do not add deployment secrets, release automation, or PR workflows.
- Do not change package runtime behavior.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `T0010`: blocking predecessor for docs dependencies and the Sphinx build command.
  - `T0011`: blocking predecessor for API reference content.
  - `T0012`: blocking predecessor for core concept docs.
  - `T0013`: blocking predecessor for LIO docs.
  - `T0014`: blocking predecessor for CPAR+ docs.
  - `T0015`: blocking predecessor for `llms.txt` and agent guide links.
  - `.github/workflows/ci.yml`: currently installs the package, runs unit tests, builds distributions, and checks metadata.
  - `README.md`: project orientation, quick start, examples, and development setup.
  - `.documentation/documentation/README.md`: internal docs directory description.
  - `docs/`: docs site created by earlier tasks.
  - `llms.txt`: agent-facing docs map created by `T0015`.
- **Relevant existing patterns:**
  - CI uses `python -m pip install -e .[dev]` and `python -m ...` commands.
  - Repo instructions say the LIO IDD is the protocol authority for LIO packet layouts, message fields, function codes, or semantics.
- **Inputs, outputs, and contracts:**
  - CI docs command should be the same command documented for local validation.
  - Warnings should fail CI with `-W --keep-going`.
- **Known constraints:**
  - Blocked until `T0010`-`T0015` are implemented; otherwise CI may fail on intentionally missing docs pages or links.
  - Avoid generated docs artifacts in Git.
  - Keep README concise; do not duplicate full docs content there.

## Acceptance Criteria

- [ ] CI installs `.[dev,docs]`.
- [ ] CI runs `python -m sphinx -W --keep-going -b html docs docs/_build/html`.
- [ ] README links to the package docs, API reference, and `llms.txt` or agent guide.
- [ ] README documents the local docs build command.
- [ ] Internal documentation guidance states `docs/` is for source-independent public package docs and `.documentation/` is for internal evidence, requirements, verification, planning, and protocol analysis.
- [ ] Maintenance guidance tells contributors to update docs when public API, examples, packet semantics, safety behavior, or device workflows change.

## Definition of Done

- [ ] All acceptance criteria pass.
- [ ] The implementation follows existing repository patterns and keeps the change scoped to this issue.
- [ ] Automated tests are added or updated for changed behavior, or a clear reason is documented for why tests are not appropriate.
- [ ] Relevant manual validation is completed and documented in this issue.
- [ ] Build, lint, type-check, formatting, and test commands relevant to the touched code pass.
- [ ] User-facing text, docs, configuration, examples, or migration notes are updated when behavior changes.
- [ ] Security, privacy, accessibility, performance, and compatibility implications were considered for the changed surface.
- [ ] No unrelated files, generated artifacts, or user changes are reverted or modified.
- [ ] Any follow-up work is explicitly listed with rationale.

## Implementation Notes

- **Suggested approach:** After `T0010`-`T0015` are in `Review` or `Done`, add the docs build after unit tests in CI so failures are easy to attribute. Keep README docs section short.
- **Preferred patterns/APIs:** Use exact commands, not prose-only instructions.
- **Files likely to change:** `.github/workflows/ci.yml`, `README.md`, `.documentation/documentation/README.md`, possibly `CONTRIBUTING.md`.
- **Files likely not to change:** `src/**`, tests, examples.
- **Migration/rollout notes:** Docs CI may initially require fixing warnings introduced by prior tasks before this task can pass.
- **Testing notes:** Run the same commands as CI locally.
- **Potential blockers:** Blocked by `T0010`-`T0015`; unblock when the documentation site and agent-facing docs map exist and build locally.

## Validation Plan

- **Automated checks:**
  - `python -m pip install -e .[dev,docs]`: validates the dependency set CI will install.
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html`: validates docs build.
  - `python -m pytest -m unittest -v`: validates existing tests.
  - `python -m build`: validates package build.
- **Manual checks:**
  - Inspect README and internal docs guidance for concise navigation and no duplicated long-form docs.
- **Regression checks:**
  - Confirm CI still runs unit tests, package build, and metadata check.

## Implementation Agent Notes

Blocked by `T0010`-`T0015` because CI should build the completed docs site rather than fail on intentionally missing predecessor content.
