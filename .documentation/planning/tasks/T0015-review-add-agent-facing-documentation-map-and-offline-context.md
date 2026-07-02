# Add Agent-Facing Documentation Map And Offline Context

## Issue Metadata

- **ID:** `T0015`
- **Title:** `Add Agent-Facing Documentation Map And Offline Context`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0010`, `T0011`, `T0012`, `T0013`, `T0014`, `AGENTS.md`

## Summary

Add root-level agent-facing documentation entry points that summarize where agents should start and how to use the package without reading source code. Include a concise `llms.txt` map and an offline context artifact or a documented generation path.

## Problem Statement

- **Current behavior:** Agents have repository instructions and internal docs, but no source-independent documentation map for package usage. The public docs pages this map should reference are not complete until `T0010`-`T0014` are implemented.
- **Desired behavior:** Agents can start from a root documentation map, discover public docs, understand safety boundaries, and find the right reference pages.
- **Why this matters:** The user explicitly wants docs that let agents use the package without access to source code.

## Scope

### In Scope

- Add root `llms.txt` as a concise map to docs, examples, safety notes, and API reference.
- Add an agent guide page inside the docs site.
- Add either a maintained `llms-full.txt` source-independent context artifact or a documented generation command/process if a generated artifact is preferable.
- State that `llms.txt` is an orientation aid, not access control, a policy mechanism, or a compliance claim.

### Out of Scope

- Do not expose secrets, local-only paths, unpublished internal plans, or private data.
- Do not create crawler policy or claim any LLM provider will honor `llms.txt`.
- Do not duplicate the entire source tree.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `T0010`: blocking predecessor for the docs site home and navigation.
  - `T0011`: blocking predecessor for API reference links and public import policy.
  - `T0012`: blocking predecessor for core concepts links.
  - `T0013`: blocking predecessor for LIO guide links and safety notes.
  - `T0014`: blocking predecessor for CPAR+ guide links and safety notes.
  - `AGENTS.md`: repository instructions and package architecture summary.
  - `docs/`: documentation site created and populated by earlier tasks.
  - `examples/README.md` and `examples/lio/README.md`: maintained example maps.
  - `.documentation/documentation/lio/interface-design-description.md`: LIO protocol authority.
- **External references:**
  - `https://llmstxt.org/`: proposes `/llms.txt` as Markdown with background, guidance, and links to detailed Markdown files for LLM use at inference time.
- **Relevant existing patterns:**
  - `.agents/skills/documentation-writer/SKILL.md` lists `llms.txt` as the home for a concise AI-readable documentation map if the repo uses one.
- **Inputs, outputs, and contracts:**
  - `llms.txt` should be readable as plain Markdown and useful from the repository root.
  - Agent docs should prioritize public imports, safety warnings, validation commands, and source-of-truth order.
- **Known constraints:**
  - Blocked until the docs pages listed in the acceptance criteria exist.
  - Avoid including internal planning material except as links where it is the relevant protocol authority.

## Acceptance Criteria

- [x] Root `llms.txt` exists and links to the docs home, getting started, core concepts, LIO guide, CPAR+ guide, API reference, agent guide, examples, and LIO IDD.
- [x] Agent-facing docs identify public imports and discourage private helper usage.
- [x] Agent-facing docs include safety warnings for LIO output-driving functions, CPAR+ stimulation functions, and persistent LIO maintenance writes.
- [x] `llms.txt` states it is not access control, policy enforcement, or a compliance claim.
- [x] An offline context artifact exists, or the docs include an exact command/process for producing one.

## Definition of Done

- [x] All acceptance criteria pass.
- [x] The implementation follows existing repository patterns and keeps the change scoped to this issue.
- [x] Automated tests are added or updated for changed behavior, or a clear reason is documented for why tests are not appropriate.
- [x] Relevant manual validation is completed and documented in this issue.
- [x] Build, lint, type-check, formatting, and test commands relevant to the touched code pass.
- [x] User-facing text, docs, configuration, examples, or migration notes are updated when behavior changes.
- [x] Security, privacy, accessibility, performance, and compatibility implications were considered for the changed surface.
- [x] No unrelated files, generated artifacts, or user changes are reverted or modified.
- [x] Any follow-up work is explicitly listed with rationale.

## Implementation Notes

- **Suggested approach:** After `T0010`-`T0014` are in `Review` or `Done`, keep `llms.txt` short and link-oriented. Put fuller agent guidance in the docs site or `llms-full.txt`.
- **Preferred patterns/APIs:** Use Markdown only for root agent files.
- **Files likely to change:** `llms.txt`, optional `llms-full.txt`, `docs/agent-guide.*`, `docs/index.*`.
- **Files likely not to change:** `src/**`, tests, examples.
- **Migration/rollout notes:** None.
- **Testing notes:** Validate links by building docs and manually inspecting root files.
- **Potential blockers:** Blocked by `T0010`-`T0014`; unblock when the docs site, API reference, core concepts, LIO guide, and CPAR+ guide exist.

## Validation Plan

- **Automated checks:**
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html`: validates linked docs pages.
- **Manual checks:**
  - Inspect `llms.txt` and any offline context artifact for stale links, secrets, unsupported claims, and clear safety boundaries.
- **Regression checks:**
  - Confirm no runtime files changed.

## Implementation Agent Notes

`T0010`-`T0014` were in `Review`, and the needed docs pages existed, so this task was unblocked.

Validation results:

- `python -m sphinx -W --keep-going -b html docs docs/_build/html` failed once because Markdown links from `docs/agents.md` to example README files outside the docs source were treated as missing source documents.
- Updated those example README references to Sphinx download links.
- `python -m sphinx -W --keep-going -b html docs docs/_build/html` passed after the link fix.
- Manual inspection confirmed `llms.txt` links to required docs, examples, and LIO IDD; states it is not access control, policy enforcement, or a compliance claim; and does not include secrets, private data, unpublished plans, or source-tree duplication.
- Manual inspection confirmed `docs/agents.md` documents public imports, discourages private helper usage, includes required LIO/CPAR+/maintenance safety warnings, and documents an exact PowerShell process for generating `llms-full.txt`.
- No runtime files changed. No automated code tests were added because this was documentation-only and did not change executable behavior.
- Follow-ups: none.
