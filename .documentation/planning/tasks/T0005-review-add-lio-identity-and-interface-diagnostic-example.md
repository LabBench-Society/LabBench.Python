# Add LIO Identity And Interface Diagnostic Example

## Issue Metadata

- **ID:** `T0005`
- **Title:** `Add LIO Identity And Interface Diagnostic Example`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0004`, `examples/lio/device_overview.py`, `examples/lio/read_inputs.py`

## Summary

Create or extend a LIO diagnostic example that covers device identity, endianness, trigger-interface logic configuration, interface status reads, and explicitly gated reset behavior.

## Problem Statement

- **Current behavior:** `examples/lio/device_overview.py` covers ping and `DeviceIdentification`; `examples/lio/read_inputs.py` covers `GetInterfaceStatus`. No LIO example uses `GetEndianness`, `SetInterfaceLogic`, or `Reset`.
- **Desired behavior:** A human can run one interface-focused example and inspect the request and response diagnostics for `DeviceIdentification`, `GetEndianness`, `SetInterfaceLogic`, `GetInterfaceStatus`, and optional `Reset`.
- **Why this matters:** These functions validate low-level ECP assumptions such as endian marker handling, trigger-interface voltage-level configuration, and reset semantics.

## Scope

### In Scope

- Add a new example under `examples/lio/` or extend `device_overview.py` if that keeps the workflow clearer.
- Use diagnostic execution output for each function request and response.
- Cover `DeviceIdentification`, `GetEndianness`, `SetInterfaceLogic`, and `GetInterfaceStatus`.
- Add `Reset` only behind an explicit opt-in argument such as `--reset-device`, with clear terminal output before executing it.

### Out of Scope

- Do not reset the device by default.
- Do not change library behavior, enums, function packet layouts, or compatibility checks.
- Do not add new dependencies.
- Do not cover response-port sensor indicators or calibration writes; those are separate tasks.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `examples/lio/device_overview.py`: existing identity and ping example.
  - `examples/lio/read_inputs.py`: existing `GetInterfaceStatus` example.
  - `examples/lio/common.py`: shared port, open, callback, and diagnostic helper location.
  - `src/labbench_comm/devices/lio/functions/get_endianness.py`: `GetEndianness` has code `0x03`, request length `0`, response length `2`, and decoded `endian_marker`.
  - `src/labbench_comm/devices/lio/functions/set_interface_logic.py`: `SetInterfaceLogic` has code `0x49`, request fields `low_byte_level`, `high_byte_level`, and `logic`; `VoltageLevel.Invalid` raises `ValueError`.
  - `src/labbench_comm/devices/lio/functions/get_interface_status.py`: `GetInterfaceStatus` has code `0x50`, response fields `low_byte_level`, `high_byte_level`, `valid`, and `logic`.
  - `src/labbench_comm/devices/lio/functions/reset.py`: `Reset` has code `0x48`, no request payload, and no response payload.
- **Relevant existing patterns:**
  - Use `add_port_argument(parser)` and `async with open_lio(args.port) as device`.
  - Use `attach_print_callbacks(device)` when the example benefits from unsolicited status/event output.
- **External or internal references:**
  - `.documentation/documentation/lio/interface-design-description.md`: use as protocol authority when describing reset or interface behavior.
- **Inputs, outputs, and contracts:**
  - CLI options should let the user choose low/high `VoltageLevel` and `Logic` names or safe defaults.
  - Diagnostic output must include both raw packet bytes and decoded fields for request and response where applicable.
- **Environment assumptions:**
  - Requires connected LabBench I/O hardware for live execution.
- **Known constraints:**
  - `Reset` can affect device state and should never execute accidentally.
- **Risks and edge cases:**
  - Invalid enum names from CLI should produce argparse errors rather than uncaught `ValueError` from protocol code.

## Acceptance Criteria

- [x] The example executes and prints diagnostics for `DeviceIdentification`.
- [x] The example executes and prints diagnostics for `GetEndianness`, including the decoded `endian_marker`.
- [x] The example executes and prints diagnostics for `SetInterfaceLogic`, including low level, high level, and logic request values.
- [x] The example executes and prints diagnostics for `GetInterfaceStatus`, including low level, high level, valid flag, and logic response values.
- [x] `Reset` is available only behind an explicit CLI flag and prints diagnostics when used.
- [x] Running the example with `--help` succeeds and documents the opt-in nature of reset.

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

- **Suggested approach:** Add `examples/lio/interface_diagnostics.py` to avoid changing the simpler overview example too much.
- **Preferred patterns/APIs:** Reuse the diagnostic helper from `examples/lio/common.py` if present; if it is not present, add the minimal shared helper needed for this example.
- **Files likely to change:** `examples/lio/interface_diagnostics.py`, `examples/lio/common.py`.
- **Files likely not to change:** `src/labbench_comm/**`.
- **Migration/rollout notes:** Keep existing `device_overview.py` behavior intact unless intentionally extending it.
- **Testing notes:** Hardware behavior is manual; automated validation can compile examples and run help output.
- **Potential blockers:** None.

## Validation Plan

- **Automated checks:**
  - `python -m compileall examples/lio`: validates syntax.
  - `pytest -m unittest`: validates existing behavior.
  - `python examples/lio/interface_diagnostics.py --help`: validates CLI help if a new file is added.
- **Manual checks:**
  - With connected LIO hardware, run the example without reset and confirm diagnostics for identity, endian marker, interface logic request, and interface status response.
  - With connected LIO hardware and deliberate operator approval, run the reset flag and confirm reset diagnostics are printed.
- **Regression checks:**
  - `python examples/lio/device_overview.py --help`: expected argparse output remains available.

## Implementation Agent Notes

- Added `examples/lio/interface_diagnostics.py` with diagnostic execution for `DeviceIdentification`, `GetEndianness`, `SetInterfaceLogic`, `GetInterfaceStatus`, and reset only when `--reset-device` is present.
- Added unit coverage that runs the diagnostic flow against a fake device, verifies reset gating and the 5-second recovery wait, checks `--help`, verifies enum defaults are parsed correctly, and verifies `VoltageLevel.Invalid` is rejected by `argparse` before opening hardware.
- Added the new example to `examples/README.md`.
- Validation results:
  - `python -m compileall examples/lio`: passed.
  - `python examples/lio/interface_diagnostics.py --help`: passed and documents `--reset-device` as opt-in.
  - `python examples/lio/interface_diagnostics.py --low-level Invalid`: produced the expected `argparse` error before opening hardware.
  - `python examples/lio/device_overview.py --help`: passed.
  - `pytest -m unittest tests/examples/test_lio_interface_diagnostics.py`: passed, 5 tests; one pytest cache warning about `.pytest_cache` access/path creation.
  - `pytest -m unittest`: passed, 85 selected, 2 deselected; one pytest cache warning about `.pytest_cache` access/path creation.
  - `git diff --check`: passed; Git reported line-ending normalization warnings for `examples/lio/interface_diagnostics.py` and `tests/examples/test_lio_interface_diagnostics.py`.
- Manual hardware validation was completed on `COM5` after operator approval for the reset path.
  - `python examples/lio/interface_diagnostics.py --port COM5`: passed. Confirmed diagnostics for identity, endian marker, interface logic request, and interface status response. Observed device `LabBench I/O`, manufacturer `Inventors Way ApS`, version `3.0.0.r1`, serial number `2`, endian marker `0x0001`, interface levels `Unconnected`/`Unconnected`, valid `True`, and logic `Positive`.
  - `python examples/lio/interface_diagnostics.py --port COM5 --reset-device`: passed after explicit user approval. Confirmed reset diagnostics with request packet `48 00`, response packet `48 00`, and the example waited `5` seconds for reset recovery before exiting.
- Reset behavior was updated to account for the observed device recovery time by waiting `5` seconds after `Reset`.
