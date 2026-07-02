# Publish Public API Inventory And Reference Policy

## Issue Metadata

- **ID:** `T0011`
- **Title:** `Publish Public API Inventory And Reference Policy`
- **Status:** `Blocked`
- **Type:** `Documentation`
- **Related Work:** `T0010`, `src/labbench_comm/__init__.py`, `src/labbench_comm/protocols/__init__.py`, `src/labbench_comm/devices/lio/__init__.py`, `src/labbench_comm/devices/cpar/__init__.py`

## Summary

Document the public API inventory and create the first generated API reference pages. The docs should tell humans and agents which import paths are stable public entry points and which package areas are implementation details.

## Problem Statement

- **Current behavior:** Public imports are mostly discoverable only by reading `__init__.py` files and tests. The current repo does not yet have the Sphinx configuration and index from `T0010`, so there is no stable docs site location for generated API pages.
- **Desired behavior:** The docs identify public import paths, generated reference pages, and a clear policy for what belongs in package reference documentation.
- **Why this matters:** Users and agents need a source-independent way to know what to import and how to interpret generated API pages.

## Scope

### In Scope

- Add or fill API reference pages under the docs site created by `T0010`.
- Document public imports for root package, protocols, serial connection classes, LIO, and CPAR+.
- Document a reference policy covering import path, purpose, constructor arguments, key properties, methods, units, defaults, side effects, errors, and related examples.

### Out of Scope

- Do not rewrite device-specific workflow guides; those are covered by later tasks.
- Do not change `__all__`, public imports, code organization, or docstrings unless a broken docs import requires a narrowly scoped fix.
- Do not document private helpers as public API.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `T0010`: blocking predecessor; this task should move back to `Ready` only after `T0010` creates a buildable Sphinx docs site with an API reference entry point.
  - `src/labbench_comm/__init__.py`: exports only `__version__`.
  - `src/labbench_comm/protocols/__init__.py`: exports frame, destuffer, packet, base protocol types, dispatchers, protocol exceptions, and error code.
  - `src/labbench_comm/devices/lio/__init__.py`: exports `LIOCentral`, LIO definitions, functions, messages, and helpers.
  - `src/labbench_comm/devices/cpar/__init__.py`: exports `CPARplusCentral`, CPAR+ definitions, waveform helpers, functions, and messages.
  - `src/labbench_comm/serial/connection.py`: defines `PySerialIO`.
  - `src/labbench_comm/serial/async_serial_connection.py`: defines `AsyncSerialConnection`.
- **Relevant existing patterns:**
  - Tests import from `labbench_comm.devices.lio` and `labbench_comm.devices.cpar` as public package surfaces.
  - The README quick start imports direct module paths for the transport stack.
- **Inputs, outputs, and contracts:**
  - API docs should not require source links to understand signatures and member names.
  - Generated autodoc pages may supplement but not replace the public import inventory.
- **Known constraints:**
  - This task is blocked until `T0010` is implemented and the repo has `docs/conf.py`, a docs index, and a build command that works locally.
  - Avoid documenting `_LIOFunction`, `_LIOMessage`, or other private helpers as public API.
  - Sphinx `autodoc` imports modules; imports must be safe in the docs build environment.

## Acceptance Criteria

- [ ] API docs explicitly state that the root package exports only `__version__`.
- [ ] API docs identify `PySerialIO`, `AsyncSerialConnection`, `BusCentral`, protocol primitives, LIO, and CPAR+ as public entry points.
- [ ] API docs distinguish public modules/imports from implementation details and private helpers.
- [ ] Generated reference pages build for serial, protocols, LIO, and CPAR+.
- [ ] Reference policy explains what details must be included when later tasks document functions, messages, and devices.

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

- **Suggested approach:** After `T0010` is in `Review` or `Done`, use a combination of handwritten API overview pages and Sphinx `automodule` pages for concrete modules. Prefer documenting package-level public imports manually where autodoc output is ambiguous.
- **Preferred patterns/APIs:** Build with `python -m sphinx -W --keep-going -b html docs docs/_build/html`.
- **Files likely to change:** `docs/api/**`, possibly `docs/index.*`.
- **Files likely not to change:** `src/labbench_comm/**` unless a docs import failure reveals a narrow, necessary fix.
- **Migration/rollout notes:** No runtime migration.
- **Testing notes:** Inspect generated pages for duplicate or private API clutter.
- **Potential blockers:** Blocked by `T0010`; unblock when the Sphinx docs site and API navigation entry point exist.

## Validation Plan

- **Automated checks:**
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html`: validates generated reference pages.
  - `python -m pytest -m unittest -v`: validates public imports still behave as tested.
- **Manual checks:**
  - Inspect built API navigation and confirm LIO, CPAR+, protocol, and serial entries are reachable.
- **Regression checks:**
  - Confirm no source or example behavior changes are included.

## Implementation Agent Notes

Blocked by `T0010` because the API reference pages need the docs toolchain and navigation entry point created there.
