# Document CPAR+ User Workflows And Reference

## Issue Metadata

- **ID:** `T0014`
- **Title:** `Document CPAR+ User Workflows And Reference`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0010`, `T0011`, `T0012`, `examples/cpar`, `tests/devices/cpar`

## Summary

Add source-independent CPAR+ documentation covering supported device identity, pressure stimulation workflows, waveform instruction encoding, state tracking, callbacks, stimulation data, and examples. The result should let a user or agent write basic CPAR+ scripts without reading source code.

## Problem Statement

- **Current behavior:** CPAR+ behavior is mostly discoverable from source, examples, and tests. The public docs site, API policy, and shared core concepts pages from `T0010`-`T0012` are not complete yet.
- **Desired behavior:** CPAR+ package docs explain how to connect, upload waveform programs, start/stop stimulation, handle status/event messages, collect stimulation samples, and use the public waveform helpers.
- **Why this matters:** CPAR+ workflows actuate pressure stimulation hardware and require clear source-independent usage and safety guidance.

## Scope

### In Scope

- Document `CPARplusCentral` device profile: manufacturer, device ID, baudrate, retries, identity check, latest-state fields, callbacks, and background ping.
- Document waveform instruction factories and `InstructionCodec` limits.
- Document waveform program upload, start/stop stimulation, operating mode, clear-programs, status/event messages, and `StimulationData`.
- Link maintained CPAR+ examples.

### Out of Scope

- Do not change CPAR+ packet layouts, waveform encoding, stimulation behavior, examples, or tests.
- Do not add hardware integration tests.
- Do not claim safety certification or regulatory compliance.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `T0010`: blocking predecessor for the docs build skeleton.
  - `T0011`: blocking predecessor for public import and reference policy.
  - `T0012`: blocking predecessor for shared lifecycle and protocol concepts that CPAR+ docs should link to instead of duplicating.
  - `src/labbench_comm/devices/cpar/__init__.py`: public CPAR+ exports.
  - `src/labbench_comm/devices/cpar/cpar_central.py`: baudrate `38400`, retries `3`, message registration, latest state, callbacks, stimulation wait, background ping, compatibility check.
  - `src/labbench_comm/devices/cpar/waveform.py`: `WaveformInstruction` dataclass and factory methods.
  - `src/labbench_comm/devices/cpar/instruction_codec.py`: 6-byte instruction encoding, update rate, pressure and time limits.
  - `src/labbench_comm/devices/cpar/functions`: CPAR+ function classes.
  - `src/labbench_comm/devices/cpar/messages`: CPAR+ message classes.
  - `src/labbench_comm/devices/cpar/stimulation_data.py`: stimulation sample collection helper.
  - `examples/cpar`: maintained hardware workflows.
  - `tests/devices/cpar/test_waveform_instruction.py`: waveform factory, encoding, decoding, and boundary behavior.
- **Relevant existing patterns:**
  - CPAR+ compatibility requires manufacturer `InventorsWay` and device ID `4`.
  - Callback lists are `status_received` and `event_received`.
  - `wait_for_stimulation_complete(enter_timeout)` raises `RuntimeError` if stimulation does not start before the timeout.
  - `start_ping(interval=1.0)` and `stop_ping()` manage the optional background ping loop.
- **Inputs, outputs, and contracts:**
  - `InstructionCodec.INSTRUCTIONS_LENGTH` is 6.
  - `InstructionCodec.UPDATE_RATE` is 100 Hz.
  - `InstructionCodec.MAX_PRESSURE` is 100.0 kPa.
  - `InstructionCodec.MAX_TIME` is 600.0 seconds.
  - `SetWaveformProgram` encodes at most 256 instructions and compares expected versus actual checksum.
- **Known constraints:**
  - Blocked until `T0010`-`T0012` establish the docs site, API policy, and shared runtime concepts.
  - CPAR+ workflows can actuate pressure stimulation; safety warnings must be visible before examples.

## Acceptance Criteria

- [x] CPAR+ docs state the supported device identity, baudrate, and standard connection pattern.
- [x] CPAR+ docs explain latest-state fields and callback lists.
- [x] CPAR+ docs cover waveform instruction creation, encoding limits, upload, start/stop stimulation, operating mode, clear-programs, and stimulation data capture.
- [x] CPAR+ function and message summaries include codes, request/response purpose, limits, units, and error behavior where implemented.
- [x] CPAR+ docs explain the background ping loop and its dead-man role without overclaiming safety guarantees.
- [x] Docs link to maintained CPAR+ examples and include explicit hardware safety warnings.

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

- **Suggested approach:** After `T0010`-`T0012` are in `Review` or `Done`, add a dedicated CPAR+ guide and reference sections. Keep examples small and rely on public imports from `labbench_comm.devices.cpar`.
- **Preferred patterns/APIs:** Use tests as evidence for waveform encoding boundaries.
- **Files likely to change:** `docs/cpar.*`, `docs/api/cpar.*`, `docs/index.*`.
- **Files likely not to change:** `src/labbench_comm/devices/cpar/**`, `examples/cpar/**`.
- **Migration/rollout notes:** None.
- **Testing notes:** Unit tests are sufficient; connected hardware validation is not required for docs.
- **Potential blockers:** Blocked by `T0010`, `T0011`, and `T0012`; unblock when the docs skeleton, API reference policy, and core concepts pages exist.

## Validation Plan

- **Automated checks:**
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html`: validates docs syntax and references.
  - `python -m pytest -m unittest tests/devices/cpar -v`: validates waveform behavior described by docs.
- **Manual checks:**
  - Inspect built CPAR+ page for safety warnings before stimulation sections.
- **Regression checks:**
  - Confirm no CPAR+ source or example behavior changes are included.

## Implementation Agent Notes

Blocked by `T0010`-`T0012` so the CPAR+ guide can link to established docs navigation, public import policy, and shared protocol concepts.

2026-07-02 implementation notes:

- Unblocked because `T0010`, `T0011`, and `T0012` are in `Review` and the docs skeleton, API policy, and core concepts pages exist.
- Replaced the placeholder `docs/cpar.md` with CPAR+ user workflow and reference documentation covering device profile, connection pattern, latest state, callbacks, waveform instruction factories, encoding limits, stimulation workflow, operating mode, clear/stop functions, stimulation data capture, background ping, function/message summaries, and maintained examples.
- Expanded `docs/api/cpar.md` generated reference blocks to include public CPAR+ waveform helpers, functions, and messages in addition to `CPARplusCentral`.
- No runtime behavior changed, so no new automated tests were added. Existing docs build and CPAR+ unit tests validate syntax, links, autodoc imports, and documented waveform behavior.
- Validation results:
  - `python -m sphinx -W --keep-going -b html docs docs/_build/html`: passed.
  - `python -m pytest -m unittest tests/devices/cpar -v`: passed, 19 passed; one pytest cache warning: could not create `.pytest_cache\v\cache\nodeids` because the cache path already exists.
  - `Select-String -Path docs/_build/html/cpar.html -Pattern "CPAR\+ workflows can actuate pressure stimulation hardware|Pressure Stimulation Workflow|Background Ping|SetWaveformProgram|StatusMessage|stimulus_response.py"`: passed; generated page contains the required warning, workflow, background ping, function/message, and example topics.
  - `Select-String -Path docs/_build/html/api/cpar.html -Pattern "SetWaveformProgram|StartStimulation|StatusMessage|EventMessage|InstructionCodec"`: passed; generated API page contains public CPAR+ helper/function/message entries.
- Manual checks:
  - Confirmed the generated CPAR+ page displays the explicit hardware safety warning before the pressure stimulation workflow and examples.
  - Confirmed no `src/labbench_comm/devices/cpar/**` or `examples/cpar/**` behavior files were changed.
- Security, privacy, accessibility, performance, and compatibility implications were considered; this documentation-only change does not alter runtime behavior, data handling, UI behavior, dependencies, hardware actuation behavior, or supported platforms.
- Follow-ups: none.
