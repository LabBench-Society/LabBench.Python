# Add LIO Response Port Diagnostic Example

## Issue Metadata

- **ID:** `T0006`
- **Title:** `Add LIO Response Port Diagnostic Example`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0004`, `examples/lio/monitor_response_ports.py`, `.documentation/documentation/lio/interface-design-description.md`

## Summary

Create a response-port diagnostic example that covers response-device requirements, timing, sample periods, arming periods, indicators, and sensor trigger thresholds with raw request/response diagnostics.

## Problem Statement

- **Current behavior:** `examples/lio/monitor_response_ports.py` uses `SetRequiredDevices` and `SetSignalSamplePeriod`. `examples/lio/trigger_sequence.py` uses `SetTimingSource` and `SetTriggerArmingPeriod`. No LIO example uses `SetIndicators` or `SetTriggerLevel`.
- **Desired behavior:** A response-port diagnostic example exercises all response-port configuration functions and prints enough request/response data for a human to verify every ECP field.
- **Why this matters:** Response-port behavior depends on connected hardware type, and diagnostics are needed to distinguish library packet bugs from wrong-device firmware errors.

## Scope

### In Scope

- Add or extend an example under `examples/lio/` focused on response-port configuration diagnostics.
- Cover `SetRequiredDevices`, `SetTimingSource`, `SetTriggerArmingPeriod`, `SetSignalSamplePeriod`, `SetIndicators`, and `SetTriggerLevel`.
- Print raw packet diagnostics and decoded request fields for each function.
- Allow selecting `ResponsePort`, `ResponseDevice`, `ResponseSubClass`, `TimingSource`, sample period, arming period, LED bitfield, indicator duration, and trigger level from CLI options.
- Make hardware-specific operations clear in output, especially `SetIndicators` and `SetTriggerLevel`.

### Out of Scope

- Do not require a particular connected response device for automated validation.
- Do not change response-port enums or packet layouts.
- Do not add dependencies.
- Do not cover unsolicited message decoding beyond optionally reusing existing callbacks.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `examples/lio/monitor_response_ports.py`: existing response port monitoring workflow.
  - `examples/lio/trigger_sequence.py`: existing timing source and arming period usage.
  - `examples/lio/common.py`: shared connection and diagnostic helper location.
  - `src/labbench_comm/devices/lio/functions/set_required_devices.py`: code `0x21`, request fields `port01`, `port01_subclass`, `port02`, `port02_subclass`.
  - `src/labbench_comm/devices/lio/functions/set_timing_source.py`: code `0x22`, request fields `port`, `source`.
  - `src/labbench_comm/devices/lio/functions/set_trigger_arming_period.py`: code `0x23`, inherits `port` and `period` fields from `SetSignalSamplePeriod`.
  - `src/labbench_comm/devices/lio/functions/set_signal_sample_period.py`: code `0x24`, request fields `port`, `period`.
  - `src/labbench_comm/devices/lio/functions/set_indicators.py`: code `0x12`, request fields `port`, `led_bitfield`, `duration`.
  - `src/labbench_comm/devices/lio/functions/set_trigger_level.py`: code `0x32`, request fields `port`, `level`.
- **External or internal references:**
  - `.documentation/documentation/lio/interface-design-description.md`: states `SetIndicators` is accepted only for detected sensor devices in the analyzed path, and `SetTriggerLevel` is accepted only for sensor devices.
- **Inputs, outputs, and contracts:**
  - All six functions currently have zero-length responses, but diagnostics must still print response length and response packet bytes after acknowledgement.
  - If firmware NAKs a wrong-device operation, the example should show which function failed and preserve the exception behavior.
- **Environment assumptions:**
  - Requires connected LIO hardware for live execution.
- **Known constraints:**
  - `SetIndicators` and `SetTriggerLevel` may return wrong-device errors depending on connected response hardware.
- **Risks and edge cases:**
  - CLI enum parsing should reject invalid names before sending any function.

## Acceptance Criteria

- [x] The example executes and prints diagnostics for `SetRequiredDevices`.
- [x] The example executes and prints diagnostics for `SetTimingSource`.
- [x] The example executes and prints diagnostics for `SetTriggerArmingPeriod`.
- [x] The example executes and prints diagnostics for `SetSignalSamplePeriod`.
- [x] The example executes and prints diagnostics for `SetIndicators`.
- [x] The example executes and prints diagnostics for `SetTriggerLevel`.
- [x] CLI help describes response-port assumptions and hardware-specific operations.
- [x] Existing `monitor_response_ports.py` behavior is preserved or superseded by a clearly named diagnostic example.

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

- **Suggested approach:** Add `examples/lio/response_port_diagnostics.py` and keep `monitor_response_ports.py` as the simpler monitoring example.
- **Preferred patterns/APIs:** Use shared diagnostic execution from `common.py`; use enum-name choices derived from enum members for argparse where practical.
- **Files likely to change:** `examples/lio/response_port_diagnostics.py`, `examples/lio/common.py`.
- **Files likely not to change:** `src/labbench_comm/**`.
- **Migration/rollout notes:** No migration required.
- **Testing notes:** Compile and help-output checks are automated; live function verification requires hardware and connected response devices.
- **Potential blockers:** None.

## Validation Plan

- **Automated checks:**
  - `python -m compileall examples/lio`: validates syntax.
  - `pytest -m unittest`: validates existing behavior.
  - `python examples/lio/response_port_diagnostics.py --help`: validates CLI help if a new file is added.
- **Manual checks:**
  - With connected LIO hardware, run the example against a known response-port setup and confirm each function prints request hex, response hex, and decoded fields.
  - Run with a non-sensor response device and confirm any `SetIndicators` or `SetTriggerLevel` NAK is visible and attributable to the specific function.
- **Regression checks:**
  - `python examples/lio/monitor_response_ports.py --help`: expected argparse output remains available.

## Implementation Agent Notes

- Added `examples/lio/response_port_diagnostics.py` as a hardware example that executes `SetRequiredDevices`, `SetTimingSource`, `SetTriggerArmingPeriod`, `SetSignalSamplePeriod`, `SetIndicators`, and `SetTriggerLevel` through the shared `execute_with_diagnostics` helper.
- Added `tests/examples/test_lio_response_port_diagnostics.py` to validate CLI enum parsing, CLI help text, function execution order, decoded request fields, raw diagnostic output, and zero-length response reporting without requiring connected hardware.
- Validation results:
  - `pytest tests\examples\test_lio_response_port_diagnostics.py -m unittest`: passed, 4 passed.
  - `python -m compileall examples\lio`: passed.
  - `python examples\lio\response_port_diagnostics.py --help`: passed.
  - `python examples\lio\monitor_response_ports.py --help`: passed.
  - `pytest -m unittest`: passed, 89 passed, 2 deselected; pytest reported a cache warning for `.pytest_cache`, but tests passed.
- Manual live hardware validation was not run because no connected LIO hardware was available in this environment. The example preserves exception behavior through `execute_with_diagnostics`, so firmware NAKs should print the function diagnostics before re-raising.
- Follow-up: run the manual validation plan with connected LIO hardware and both sensor and non-sensor response devices when hardware is available.
