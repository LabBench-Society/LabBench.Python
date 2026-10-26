# Document LIO User Workflows And Reference

Historical task context: interface analog APIs/selectors mentioned below were removed
on 2026-10-26 for firmware main compatibility. Current public API is documented in
`docs/lio.md`; do not restore removed interface inputs from this task history.


## Issue Metadata

- **ID:** `T0013`
- **Title:** `Document LIO User Workflows And Reference`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0010`, `T0011`, `T0012`, `.documentation/documentation/lio/interface-design-description.md`, `examples/lio`, `tests/devices/lio`, `tests/examples`

## Summary

Add source-independent LIO documentation covering supported device identity, safe workflows, functions, messages, state tracking, scaling, limits, and examples. The result should let a user or agent write basic LIO scripts without reading source code.

## Problem Statement

- **Current behavior:** LIO behavior is spread across source files, examples, tests, and the internal interface design description. The public docs site, API policy, and shared core concepts pages from `T0010`-`T0012` are not complete yet.
- **Desired behavior:** LIO package docs explain how to connect to a LIO device, read state and inputs, handle messages, drive outputs safely, and use the public function/message classes.
- **Why this matters:** LIO has the broadest public surface and includes hardware-actuating workflows that need clear safety and semantic documentation.

## Scope

### In Scope

- Document `LIOCentral` device profile: manufacturer, device ID, firmware major version, baudrate, retries, identity check, latest-state fields, and callbacks.
- Document LIO read workflows, output-driving workflows, calibration/event workflows, function summary, message summary, units, scaling, limits, and exceptions where implemented.
- Use `.documentation/documentation/lio/interface-design-description.md` as the protocol authority for packet layouts, message fields, function codes, and semantics.
- Link maintained examples under `examples/lio`.

### Out of Scope

- Do not change LIO packet layouts, function codes, scaling behavior, firmware limits, or examples.
- Do not add hardware integration tests.
- Do not claim safety certification or regulatory compliance.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `T0010`: blocking predecessor for the docs build skeleton.
  - `T0011`: blocking predecessor for public import and reference policy.
  - `T0012`: blocking predecessor for shared lifecycle and protocol concepts that LIO docs should link to instead of duplicating.
  - `src/labbench_comm/devices/lio/__init__.py`: public LIO exports.
  - `src/labbench_comm/devices/lio/lio_central.py`: baudrate `57600`, retries `3`, message registration, latest state, callbacks, compatibility check.
  - `src/labbench_comm/devices/lio/functions`: function classes and packet encoders.
  - `src/labbench_comm/devices/lio/messages`: message classes and decoded properties.
  - `src/labbench_comm/devices/lio/definitions.py`: enums, `Instruction`, `TriggerInstruction`, `UpdateRate`, helpers, and error descriptions.
  - `.documentation/documentation/lio/interface-design-description.md`: authoritative LIO ECP reference.
  - `examples/lio`: maintained hardware workflows.
  - `tests/devices/lio/test_lio_central.py`: import, compatibility, function shape, scaling, message decoding, and limits.
- **Relevant existing patterns:**
  - LIO compatibility requires manufacturer `InventorsWay`, device ID `2`, and firmware major version `>= 2`.
  - Callback lists are named `status_received`, `event_received`, `signal_received`, `button_received`, `analog_input_received`, `trigger_received`, and `threshold_received`.
  - Output-driving examples already include diagnostics and safety gates.
- **Inputs, outputs, and contracts:**
  - `SetVoltage` saturates to +/-10 V.
  - `SetStimulusProgram` encodes up to 256 instructions.
  - `SetWaveform` encodes up to 1000 samples and raises `ValueError` above that limit.
  - `SetWaveform` samples are normalized floats clipped to `-1.0..1.0`.
  - Persistent maintenance writes include `WriteCalibration`, `WriteSerialNumber`, and `SetEvent`.
- **Known constraints:**
  - Blocked until `T0010`-`T0012` establish the docs site, API policy, and shared runtime concepts.
  - Output-driving workflows can actuate connected hardware; safety warnings must be visible before examples.
  - The root README is not the LIO protocol authority.

## Acceptance Criteria

- [x] LIO docs state the supported device identity, firmware compatibility, baudrate, and standard connection pattern.
- [x] LIO docs explain latest-state fields and all callback lists.
- [x] LIO docs cover read workflows for identity, ping, analog signals, interface status, status/signal/button/trigger/threshold messages, calibration, and events.
- [x] LIO docs cover output-driving workflows for direct voltage, stimulus programs, waveform output, trigger sequences, start/stop, and clear programs with explicit hardware safety warnings.
- [x] LIO function and message summaries include codes, payload purpose, responses, limits, units/scaling, and persistent-write warnings where applicable.
- [x] The docs link to maintained LIO examples and the LIO IDD authority.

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

- **Suggested approach:** After `T0010`-`T0012` are in `Review` or `Done`, add a dedicated LIO guide and reference sections. Keep code snippets small and use public imports from `labbench_comm.devices.lio`.
- **Preferred patterns/APIs:** Treat IDD-backed facts as authoritative and code/tests as current implementation evidence.
- **Files likely to change:** `docs/lio.*`, `docs/api/lio.*`, `docs/index.*`.
- **Files likely not to change:** `src/labbench_comm/devices/lio/**`, `examples/lio/**`.
- **Migration/rollout notes:** None.
- **Testing notes:** Unit tests are sufficient; connected hardware validation is not required for docs.
- **Potential blockers:** Blocked by `T0010`, `T0011`, and `T0012`; unblock when the docs skeleton, API reference policy, and core concepts pages exist.

## Validation Plan

- **Automated checks:**
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html`: validates docs syntax and references.
  - `python -m pytest -m unittest tests/devices/lio tests/examples -v`: validates LIO behavior and examples described by docs.
- **Manual checks:**
  - Inspect built LIO page for safety warnings before output-driving sections.
- **Regression checks:**
  - Confirm no LIO source or example behavior changes are included.

## Implementation Agent Notes

- `T0010`, `T0011`, and `T0012` were already in `Review`, so this task was unblocked.
- Implemented `docs/lio.md` as a public LIO guide/reference. No source code, packet layouts, examples, or behavior were changed.
- Automated tests were not added because this is documentation-only work; existing docs build, LIO unit tests, and example tests were run instead.
- Validation:
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html` initially failed with two MyST missing-reference warnings for Markdown files outside the docs source tree. The links were changed to `{download}` roles.
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html` passed after the link fix.
  - `python -m pytest -m unittest tests/devices/lio tests/examples -v` passed: 58 passed, 1 `PytestCacheWarning` about `.pytest_cache` path creation.
  - Manual built-page inspection confirmed the output-driving safety warning appears immediately under `Output-Driving Workflows` in `docs/_build/html/lio.html` before the output example links.
- Follow-ups: none.
