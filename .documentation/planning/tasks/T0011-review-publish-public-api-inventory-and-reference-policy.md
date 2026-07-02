# Publish Public API Inventory And Reference Policy

## Issue Metadata

- **ID:** `T0011`
- **Title:** `Publish Public API Inventory And Reference Policy`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0010`, `src/labbench_comm/__init__.py`, `src/labbench_comm/protocols/__init__.py`, `src/labbench_comm/devices/lio/__init__.py`, `src/labbench_comm/devices/cpar/__init__.py`

## Summary

Document the public API inventory and create the first generated API reference pages. The docs should tell humans and agents which import paths are stable public entry points and which package areas are implementation details.

## Problem Statement

- **Current behavior:** Before this task, public imports were mostly discoverable only by reading `__init__.py` files and tests. `T0010` supplied the Sphinx configuration and API reference entry point needed for this task.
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
  - `T0010` must be implemented before this task can add API pages under the docs site.
  - Avoid documenting `_LIOFunction`, `_LIOMessage`, or other private helpers as public API.
  - Sphinx `autodoc` imports modules; imports must be safe in the docs build environment.

## Acceptance Criteria

- [x] API docs explicitly state that the root package exports only `__version__`.
- [x] API docs identify `PySerialIO`, `AsyncSerialConnection`, `BusCentral`, protocol primitives, LIO, and CPAR+ as public entry points.
- [x] API docs distinguish public modules/imports from implementation details and private helpers.
- [x] Generated reference pages build for serial, protocols, LIO, and CPAR+.
- [x] Reference policy explains what details must be included when later tasks document functions, messages, and devices.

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

2026-07-02 implementation notes:

- Added handwritten API inventory and reference policy in `docs/api/index.md`.
- Filled root, serial, protocols, LIO, and CPAR+ API pages with public import guidance and generated autodoc blocks.
- Used `eval-rst` autodoc blocks for generated object references because direct MyST autodoc fences rendered directive text literally in HTML.
- Did not add automated tests because this is a documentation-only change with no runtime behavior changes.
- Manual validation inspected generated HTML for reachable API navigation entries, structured Python object descriptions for serial/protocol/LIO/CPAR+ references, and absence of literal autodoc directive text.
- Validation: `python -m sphinx -W --keep-going -b html docs docs/_build/html` passed. An intermediate run failed with duplicate LIO/CPAR+ object warnings; duplicate package autodoc blocks were removed and the final run passed.
- Validation: `python -m pytest -m unittest -v` passed with 103 selected tests passed and 2 hardware tests deselected. Pytest emitted one local `.pytest_cache` warning, but no test failed.
- Regression check: no `src/` or `examples/` files were changed.
- Security, privacy, accessibility, performance, and compatibility implications were considered; the change is documentation-only and adds no runtime behavior, data handling, dependency, or hardware actuation change.
- Follow-ups: none.
