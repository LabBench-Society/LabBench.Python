# Add LIO Analog Signal Diagnostic Example

Historical task context: interface analog APIs/selectors mentioned below were removed
on 2026-10-26 for firmware main compatibility. Current public API is documented in
`docs/lio.md`; do not restore removed interface inputs from this task history.


## Issue Metadata

- **ID:** `T0007`
- **Title:** `Add LIO Analog Signal Diagnostic Example`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0004`, `examples/lio/read_inputs.py`

## Summary

Add or extend a LIO analog diagnostics example so every `AnalogChannel` exposed by the library can be queried with raw request and response diagnostics.

## Problem Statement

- **Current behavior:** `examples/lio/read_inputs.py` reads only five selected analog channels: `RES1_RATING`, `RES1_DETECT`, `TRIG_S13`, `TRIG_S25`, and `SUPPLY_VOLTAGE`.
- **Desired behavior:** A diagnostic example can query every `AnalogChannel` enum value, or a caller-selected subset, and print the raw `GetAnalogSignal` request and response plus decoded raw value for each channel.
- **Why this matters:** Full analog-channel coverage helps validate channel IDs, request serialization, and response decoding across the complete LabBench I/O analog surface.

## Scope

### In Scope

- Add a new analog diagnostics example or extend `examples/lio/read_inputs.py`.
- Cover all `AnalogChannel` members by default, or provide an explicit `--all` mode while preserving a safe useful default.
- Allow selecting individual analog channels by enum name from the CLI.
- Use diagnostic output for every `GetAnalogSignal` call.
- Keep or improve the existing optional listening period for unsolicited input messages.

### Out of Scope

- Do not change `AnalogChannel` values.
- Do not convert raw analog values into engineering units beyond values already exposed by `GetAnalogSignal`.
- Do not add hardware assumptions about expected voltages.
- Do not add dependencies.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `examples/lio/read_inputs.py`: existing analog and interface input example.
  - `examples/lio/common.py`: shared connection, callbacks, and diagnostic helper location.
  - `src/labbench_comm/devices/lio/definitions.py`: `AnalogChannel` enum currently includes `RES1_RATING`, `RES2_RATING`, `RES1_DETECT`, `RES2_DETECT`, `RES1_DDF06`, `RES2_DDF06`, `TRIG_S13`, `TRIG_S25`, `TRIG_MISC`, `TRIG_VTL`, `TRIG_VTH`, and `SUPPLY_VOLTAGE`.
  - `src/labbench_comm/devices/lio/functions/get_analog_signal.py`: `GetAnalogSignal` has code `0x25`, request field `channel`, response field `value`, request length `1`, and response length `2`.
- **Relevant existing patterns:**
  - `read_inputs.py` already attaches print callbacks and sleeps for a configurable listen period.
- **Inputs, outputs, and contracts:**
  - For each selected channel, output should include channel name, channel numeric value, request packet bytes, response packet bytes, and decoded `value`.
- **Environment assumptions:**
  - Requires connected LIO hardware for live execution.
- **Known constraints:**
  - Actual raw values depend on connected hardware and should not be asserted in the example.
- **Risks and edge cases:**
  - Unknown channel names from CLI should fail through argparse before opening the device.

## Acceptance Criteria

- [x] The example can query every current `AnalogChannel` member.
- [x] The example can query a caller-selected subset of channels by enum name.
- [x] Every `GetAnalogSignal` call prints request diagnostics and response diagnostics.
- [x] Every `GetAnalogSignal` call prints decoded channel name, channel numeric ID, and raw response value.
- [x] Existing interface status diagnostics in `read_inputs.py` are preserved or moved to a clearly named separate example.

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

- **Suggested approach:** Extend `read_inputs.py` with `--channel` repeatable choices and `--all-channels`, or add `analog_diagnostics.py` and keep `read_inputs.py` as a simpler script.
- **Preferred patterns/APIs:** Reuse shared diagnostic execution from `common.py`; build argparse choices from `lio.AnalogChannel.__members__`.
- **Files likely to change:** `examples/lio/read_inputs.py` or `examples/lio/analog_diagnostics.py`, `examples/lio/common.py`.
- **Files likely not to change:** `src/labbench_comm/**`.
- **Migration/rollout notes:** Existing common usage should remain compatible.
- **Testing notes:** Compile and help checks are appropriate; raw hardware values are manual observations.
- **Potential blockers:** None.

## Validation Plan

- **Automated checks:**
  - `python -m compileall examples/lio`: validates syntax.
  - `pytest -m unittest`: validates existing behavior.
  - `python examples/lio/read_inputs.py --help`: validates existing or extended CLI help.
- **Manual checks:**
  - With connected LIO hardware, run the all-channel mode and confirm each current enum member produces one diagnostic `GetAnalogSignal` execution.
  - Run with one selected channel and confirm only that channel is queried.
- **Regression checks:**
  - Existing `read_inputs.py` invocation without new optional arguments should still perform a useful analog read workflow.

## Implementation Agent Notes

Implemented in `examples/lio/read_inputs.py` by adding repeatable `--channel` selection, `--all-channels`, reusable parser/run helpers, and decoded per-channel diagnostics with channel name, numeric ID, and raw response value. Existing interface status diagnostics and the optional unsolicited-message listening period remain in the same example.

Added `tests/examples/test_lio_read_inputs.py` to validate all-channel selection, caller-selected subsets, diagnostic output, help text, and argparse rejection of unknown channel names before the hardware open path.

Actual validation results:

- `pytest tests/examples/test_lio_read_inputs.py -m unittest` -> passed, 4 passed.
- `python -m compileall examples/lio` -> passed.
- `python examples/lio/read_inputs.py --help` -> passed and documented `--channel` plus `--all-channels`.
- `git diff --check` -> passed; reported only the existing Git LF-to-CRLF warning for `examples/lio/read_inputs.py`.
- `pytest -m unittest` -> passed, 93 passed, 2 deselected; pytest emitted a cache warning about `.pytest_cache`, but tests passed.

Manual hardware validation with a connected LIO device was not run in this session because no hardware was available. The fake-device tests verify command selection and diagnostic output shape; live raw values remain hardware-dependent.

Follow-ups: none.
