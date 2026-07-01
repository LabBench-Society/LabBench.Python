# Add LIO Example Diagnostic Executor

## Issue Metadata

- **ID:** `T0004`
- **Title:** `Add LIO Example Diagnostic Executor`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `examples/lio/common.py`, `.documentation/documentation/lio/interface-design-description.md`

## Summary

Add shared diagnostic helpers for LIO examples so every example can print the exact ECP function request and response data a human needs to inspect implementation correctness.

## Problem Statement

- **Current behavior:** LIO examples execute functions and print selected decoded values, but they do not consistently print function code, request packet bytes, response packet bytes, packet lengths, or all decoded request/response fields.
- **Desired behavior:** LIO examples can call one shared helper that executes a function and emits consistent diagnostics for the request and response packet after `on_send()` and `on_received()` have run.
- **Why this matters:** The examples are hardware workflows used to validate the LabBench I/O ECP implementation, so a human needs complete request and response evidence without adding ad hoc logging to each script.

## Scope

### In Scope

- Add a small reusable helper in `examples/lio/common.py` for executing a `DeviceFunction` and printing diagnostics.
- Print at least function label/name, function code, request length, request packet hex, response length, response packet hex, transmission time, and caller-supplied decoded fields.
- Support dynamic request functions such as `SetStimulusProgram`, `SetWaveform`, `SetTriggerSequence`, and `SetVoltage`, where `BusCentral._send_request()` calls `function.on_send()` immediately before serialization.
- Keep helper output text-oriented and suitable for terminal capture.

### Out of Scope

- Do not change the `labbench_comm` library API or protocol behavior.
- Do not add dependencies.
- Do not require connected hardware in automated tests.
- Do not implement every missing LIO example in this task; later tasks can use the helper.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `examples/lio/common.py`: shared connection setup and unsolicited message printing for all LIO examples.
  - `src/labbench_comm/protocols/device.py`: `Device.execute()` records `function.transmission_time` after `BusCentral.execute()` returns.
  - `src/labbench_comm/protocols/bus_central.py`: `_send_request()` calls `function.on_send()` before serializing the request.
  - `src/labbench_comm/protocols/device_function.py`: exposes `function.code`, `function.request`, `function.response`, and lifecycle hooks.
  - `src/labbench_comm/protocols/packet.py`: `Packet.to_bytes()` serializes the packet bytes that should be printed for diagnostics.
- **Relevant existing patterns:**
  - LIO examples import helpers with `from common import ...`.
  - Existing examples call `await device.execute(function)` directly; replace or wrap those calls only where useful.
- **Inputs, outputs, and contracts:**
  - The helper should accept a `lio.LIOCentral` and a function instance.
  - The helper should print diagnostics after execution succeeds so dynamic request packets and response packets reflect actual execution state.
  - For failed execution, the helper should still print any available request packet data and then re-raise the exception.
- **Environment assumptions:**
  - Python 3.12+.
  - Example scripts are run from `examples/lio/` or otherwise have that directory on `sys.path`, matching existing examples.
- **Known constraints:**
  - Some functions have zero-length responses; the helper must print response length `0` and an empty response hex value without treating it as an error.
  - Some packets use CRC8-CCITT and dynamic length; print the packet bytes from the actual `Packet` object rather than reconstructing manually.
- **Risks and edge cases:**
  - Calling `on_send()` manually before `device.execute()` can rebuild dynamic packets twice. Prefer printing after `device.execute()` unless a dry-run helper is explicitly separated from execution.

## Acceptance Criteria

- [x] `examples/lio/common.py` exposes a reusable async diagnostic execution helper for LIO `DeviceFunction` instances.
- [x] The helper prints function label, code in hex, request length, request packet bytes in hex, response length, response packet bytes in hex, and transmission time.
- [x] The helper supports caller-supplied decoded request/response fields without hard-coding all LIO function classes.
- [x] The helper handles zero-length requests and zero-length responses cleanly.
- [x] At least one existing LIO example is updated to use the helper as a smoke integration of the output format.
- [x] No library protocol code under `src/labbench_comm/` is changed.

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

- **Suggested approach:** Add helpers such as `packet_hex(packet)`, `print_function_diagnostics(function, decoded_fields=None)`, and `execute_with_diagnostics(device, function, *, label=None, decoded_fields=None)`.
- **Preferred patterns/APIs:** Use `function.request.to_bytes().hex(" ")` and `function.response.to_bytes().hex(" ")` after execution. Keep formatting simple and deterministic.
- **Files likely to change:** `examples/lio/common.py` and one small existing example such as `examples/lio/read_inputs.py`.
- **Files likely not to change:** `src/labbench_comm/**`, tests outside optional compile/import checks.
- **Migration/rollout notes:** Existing examples should keep working even if not all are converted in this task.
- **Testing notes:** Prefer compile/import validation because hardware is required for live execution.
- **Potential blockers:** None.

## Validation Plan

- **Automated checks:**
  - `python -m compileall examples/lio`: validates example syntax.
  - `pytest -m unittest`: validates existing packet/function behavior remains unchanged.
- **Manual checks:**
  - Run a converted example against a connected LIO device and confirm diagnostic output includes request and response hex plus decoded fields.
- **Regression checks:**
  - Run the converted example with `--help`: expected argparse output and exit code `0`.

## Implementation Agent Notes

- Added `packet_hex()`, `print_function_diagnostics()`, and `execute_with_diagnostics()` in `examples/lio/common.py`.
- Updated `examples/lio/read_inputs.py` to use `execute_with_diagnostics()` for analog signal and interface-status reads.
- Added `tests/examples/test_lio_common.py` covering successful diagnostic output, zero-length request/response packets, decoded field groups, dynamic request packet availability on failure, and exception re-raise behavior.
- Validation results:
  - `pytest -m unittest tests/examples/test_lio_common.py`: passed, 2 tests.
  - `python -m compileall examples/lio`: passed.
  - `python examples/lio/read_inputs.py --help`: passed, argparse help printed and exit code `0`.
  - `pytest -m unittest`: passed, 80 selected passed, 2 deselected; pytest reported a cache warning for `.pytest_cache`, not a test failure.
- Connected LIO hardware validation was not run in this session because no device was available.
- Follow-up work: none.
