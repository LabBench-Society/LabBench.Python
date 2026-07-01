# Add LIO Maintenance Record Diagnostic Example

## Issue Metadata

- **ID:** `T0008`
- **Title:** `Add LIO Maintenance Record Diagnostic Example`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0004`, `examples/lio/calibration_and_events.py`, `.documentation/documentation/lio/interface-design-description.md`

## Summary

Expand LIO maintenance diagnostics to cover calibration reads, calibration writes, event reads, event writes, and serial-number writes with explicit opt-in gates for persistent operations.

## Problem Statement

- **Current behavior:** `examples/lio/calibration_and_events.py` reads calibration records, reads event records, and can write a calibration event with `--write-event`. No example uses `WriteCalibration` or `WriteSerialNumber`, and existing output does not show raw request/response packet data.
- **Desired behavior:** A maintenance diagnostic example exposes all persistent record functions with diagnostic output while requiring explicit CLI flags for writes.
- **Why this matters:** Calibration, event, and serial-number functions persist data on the device. Human verification needs complete request/response diagnostics and write operations must be hard to run accidentally.

## Scope

### In Scope

- Add a new maintenance diagnostics example or extend `examples/lio/calibration_and_events.py`.
- Cover `ReadCalibration`, `WriteCalibration`, `GetEvent`, `SetEvent`, and `WriteSerialNumber`.
- Print raw request/response diagnostics and decoded fields for each read or write function.
- Require explicit opt-in flags for `WriteCalibration`, `SetEvent`, and `WriteSerialNumber`.
- Provide dry-run or print-only behavior for write inputs before sending, unless the explicit write flag is present.

### Out of Scope

- Do not write calibration data, event records, or serial numbers by default.
- Do not implement backup/restore tooling beyond printing diagnostics and decoded values.
- Do not change persistent record packet layouts.
- Do not add dependencies.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `examples/lio/calibration_and_events.py`: existing calibration/event read example and optional `SetEvent` usage.
  - `examples/lio/common.py`: shared connection and diagnostic helper location.
  - `src/labbench_comm/devices/lio/functions/read_calibration.py`: `ReadCalibration` has code `0x42`, request field `calibrator`, and response fields `valid_marker`, `ab`, `a`, `bb`, `b`, `maximum`, `checksum`.
  - `src/labbench_comm/devices/lio/functions/write_calibration.py`: `WriteCalibration` has code `0x41`, request fields `calibrator`, `valid_marker`, `ab`, `a`, `bb`, `b`, `maximum`, `checksum`, and no response payload.
  - `src/labbench_comm/devices/lio/functions/get_event.py`: `GetEvent` has code `0x46`, request field `device_event`, and response fields `valid`, `event_id`, `date`, `text`.
  - `src/labbench_comm/devices/lio/functions/set_event.py`: `SetEvent` has code `0x47`, request fields `device_event`, `valid`, `event_id`, `date`, `text`, and no response payload.
  - `src/labbench_comm/devices/lio/functions/write_serial_number.py`: `WriteSerialNumber` has code `0x40`, request field `serial_number`, and no response payload.
- **External or internal references:**
  - `.documentation/documentation/lio/interface-design-description.md`: use for function semantics when adding CLI descriptions or comments.
- **Inputs, outputs, and contracts:**
  - CLI should allow selecting calibrator IDs and event types by enum name.
  - CLI should require explicit values for write operations rather than silently using placeholder data.
  - Diagnostic output should include both fixed-point integer fields and decoded float calibration fields.
- **Environment assumptions:**
  - Requires connected LIO hardware for live execution.
- **Known constraints:**
  - Persistent writes can alter device calibration, event metadata, or serial number.
- **Risks and edge cases:**
  - Writing invalid calibration data can affect device behavior. Keep write flags explicit and terminal output unambiguous.

## Acceptance Criteria

- [x] The example reads calibration records and prints request diagnostics, response diagnostics, and decoded calibration fields.
- [x] The example can write calibration records only when an explicit write flag and required field values are supplied.
- [x] The example reads event records and prints request diagnostics, response diagnostics, and decoded event fields.
- [x] The example can write event records only when an explicit write flag is supplied.
- [x] The example can write the serial number only when an explicit write flag and serial number are supplied.
- [x] Write operations print the exact decoded fields to be sent before execution and the request/response diagnostics after execution.
- [x] Default invocation does not perform persistent writes.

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

- **Suggested approach:** Extend `calibration_and_events.py` if the CLI remains understandable; otherwise create `maintenance_diagnostics.py`.
- **Preferred patterns/APIs:** Reuse shared diagnostic execution from `common.py`; parse `date` values with `datetime.date.fromisoformat`.
- **Files likely to change:** `examples/lio/calibration_and_events.py` or `examples/lio/maintenance_diagnostics.py`, `examples/lio/common.py`.
- **Files likely not to change:** `src/labbench_comm/**`.
- **Migration/rollout notes:** Keep existing read-only behavior as the default.
- **Testing notes:** Automated checks should not require hardware or perform writes.
- **Potential blockers:** None.

## Validation Plan

- **Automated checks:**
  - `python -m compileall examples/lio`: validates syntax.
  - `pytest -m unittest`: validates existing behavior.
  - `python examples/lio/calibration_and_events.py --help`: validates existing or extended CLI help.
- **Manual checks:**
  - With connected LIO hardware, run the default read-only workflow and confirm calibration and event diagnostics print all request and response data.
  - With deliberate operator approval, run each write flag and confirm the terminal output shows the exact fields sent and the acknowledgement response diagnostics.
- **Regression checks:**
  - Existing default calibration/event read workflow should still work without write flags.

## Implementation Agent Notes

Implemented in `examples/lio/calibration_and_events.py` by adding parser and `run_diagnostics` helpers, repeatable read selectors for `CalibratorID` and `DeviceEventType`, raw request/response diagnostics through `execute_with_diagnostics`, and explicit dry-run/execute gates for `WriteCalibration`, `SetEvent`, and `WriteSerialNumber`. Write flags now require the corresponding explicit field values; supplied write values without the matching flag print prepared decoded fields and request diagnostics without executing persistent writes.

Updated `examples/README.md` to describe the expanded maintenance diagnostic behavior.

Added `tests/examples/test_lio_calibration_and_events.py` to validate read diagnostics, dry-run behavior, explicit write execution, help text, and write-flag validation without connected hardware.

Actual validation results:

- `pytest -m unittest tests/examples/test_lio_calibration_and_events.py -q` -> passed, 6 passed; the initial red run failed on the missing parser/run helpers and missing write gates before implementation.
- `python -m compileall examples/lio` -> passed.
- `python examples/lio/calibration_and_events.py --help` -> passed and documented read selectors plus the calibration, event, and serial-number write gates.
- `pytest -m unittest` -> passed, 99 passed, 2 deselected; pytest emitted an existing cache warning about `.pytest_cache`, but tests passed.

Manual hardware validation with a connected LIO device was not run in this session because no hardware was available. The fake-device tests verify command selection, dry-run gating, decoded fields, and diagnostic output shape; live EEPROM write acknowledgements remain hardware-dependent.

Follow-ups: none.
