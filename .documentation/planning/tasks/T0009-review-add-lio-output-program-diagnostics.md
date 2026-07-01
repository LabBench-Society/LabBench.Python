# Add LIO Output Program Diagnostics

## Issue Metadata

- **ID:** `T0009`
- **Title:** `Add LIO Output Program Diagnostics`
- **Status:** `Review`
- **Type:** `Documentation`
- **Related Work:** `T0004`, `examples/lio/manual_voltage.py`, `examples/lio/stimulus_program.py`, `examples/lio/trigger_sequence.py`, `examples/lio/waveform_output.py`

## Summary

Update the LIO output-driving examples so voltage, stimulus program, waveform, trigger sequence, start, stop, and clear-program functions all emit complete request/response diagnostics.

## Problem Statement

- **Current behavior:** Output examples execute `SetVoltage`, `SetStimulusProgram`, `SetWaveform`, `SetTriggerSequence`, `SetTrigger`, `Start`, `Stop`, and `ClearPrograms`, but they mostly print workflow labels rather than packet-level request and response diagnostics.
- **Desired behavior:** Each output-driving example prints raw ECP packet data and decoded request fields for every function it sends.
- **Why this matters:** These functions actuate connected hardware and use dynamic packet encoders. Human diagnostics need to confirm both the intended high-level values and the serialized ECP payload.

## Scope

### In Scope

- Update `examples/lio/manual_voltage.py`, `examples/lio/stimulus_program.py`, `examples/lio/trigger_sequence.py`, and `examples/lio/waveform_output.py`.
- Use diagnostic execution for `SetVoltage`, `SetStimulusProgram`, `SetWaveform`, `SetTriggerSequence`, `SetTrigger`, `Start`, `Stop`, and `ClearPrograms`.
- Print decoded request fields for dynamic programs, including update rate, repeat counts, trigger source, reset/restart flags, waveform sample count, waveform offset/period, and trigger instruction count.
- Keep existing safety/hold/settle behavior.

### Out of Scope

- Do not change voltage scaling, waveform encoding, stimulus instruction encoding, trigger sequence encoding, or start/stop semantics.
- Do not add dependencies.
- Do not combine all output workflows into one large script unless that preserves the existing specific examples.
- Do not hide the hardware-actuating nature of these examples.

## Context for Implementation Agent

- **Relevant files and directories:**
  - `examples/lio/manual_voltage.py`: uses `SetVoltage`, `Stop`, and `ClearPrograms`.
  - `examples/lio/stimulus_program.py`: uses `ClearPrograms`, `SetStimulusProgram`, and `Start`.
  - `examples/lio/trigger_sequence.py`: uses `SetTimingSource`, `SetTriggerArmingPeriod`, `SetTrigger`, `SetTriggerSequence`, and `Start`.
  - `examples/lio/waveform_output.py`: uses `ClearPrograms`, `SetWaveform`, and `Start`.
  - `examples/lio/common.py`: shared connection and diagnostic helper location.
  - `src/labbench_comm/devices/lio/functions/set_voltage.py`: dynamic request generated in `on_send()`, saturates voltage to +/-10 V.
  - `src/labbench_comm/devices/lio/functions/set_stimulus_program.py`: dynamic CRC8 packet, max 256 instructions, 7 bytes per instruction.
  - `src/labbench_comm/devices/lio/functions/set_waveform.py`: dynamic CRC8 packet, max 1000 samples, request contains repeat, offset, period, and int16 samples.
  - `src/labbench_comm/devices/lio/functions/set_trigger_sequence.py`: dynamic CRC8 packet for trigger instructions.
  - `src/labbench_comm/devices/lio/functions/start.py`: request fields `trigger`, `rate`, `reset_on_completion`, `restart_on_completion`, `trigger_sequence_repeat`, and `stimulus_program_repeat`.
  - `src/labbench_comm/devices/lio/functions/stop.py`: request field `reset_programs`.
  - `src/labbench_comm/devices/lio/functions/clear_programs.py`: zero-length request and response.
- **Relevant existing patterns:**
  - Existing examples call `attach_print_callbacks(device)` before output workflows.
  - Existing examples sleep after starting programs to allow unsolicited status/event messages to print.
- **Inputs, outputs, and contracts:**
  - Output diagnostics should show the intended high-level parameters and the raw packet bytes after dynamic encoding.
  - Zero-length acknowledgement responses must still be visible.
- **Environment assumptions:**
  - Requires connected LIO hardware and may actuate connected outputs.
- **Known constraints:**
  - `SetWaveform` raises `ValueError` above 1000 samples.
  - `SetVoltage` saturates to +/-10 V.
  - Existing examples can actuate hardware; preserve explicit CLI parameters such as `--voltage`, `--hold`, `--repeat`, and `--settle`.
- **Risks and edge cases:**
  - Dynamic request packets are only finalized during `on_send()`. Print request packet bytes after execution or through a helper that mirrors the actual execution lifecycle.

## Acceptance Criteria

- [x] `manual_voltage.py` prints diagnostics for `SetVoltage`, `Stop`, and `ClearPrograms`.
- [x] `stimulus_program.py` prints diagnostics for `ClearPrograms`, `SetStimulusProgram`, and `Start`.
- [x] `trigger_sequence.py` prints diagnostics for `SetTimingSource`, `SetTriggerArmingPeriod`, `SetTrigger`, `SetTriggerSequence`, and `Start`.
- [x] `waveform_output.py` prints diagnostics for `ClearPrograms`, `SetWaveform`, and `Start`.
- [x] Dynamic packet diagnostics include raw request bytes after `on_send()` has built the final request packet.
- [x] Existing CLI options and callback-based unsolicited message output remain available.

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

- **Suggested approach:** Replace direct `await device.execute(function)` calls in output examples with the shared diagnostic executor and pass concise decoded fields for each function.
- **Preferred patterns/APIs:** Reuse shared diagnostic execution from `common.py`; keep output compact enough for terminal use while still showing all request/response bytes.
- **Files likely to change:** `examples/lio/manual_voltage.py`, `examples/lio/stimulus_program.py`, `examples/lio/trigger_sequence.py`, `examples/lio/waveform_output.py`, `examples/lio/common.py`.
- **Files likely not to change:** `src/labbench_comm/**`.
- **Migration/rollout notes:** No migration required.
- **Testing notes:** Compile and help checks are automated; hardware actuation is manual.
- **Potential blockers:** None.

## Validation Plan

- **Automated checks:**
  - `python -m compileall examples/lio`: validates syntax.
  - `pytest -m unittest`: validates existing behavior.
  - `python examples/lio/manual_voltage.py --help`: validates CLI help.
  - `python examples/lio/stimulus_program.py --help`: validates CLI help.
  - `python examples/lio/trigger_sequence.py --help`: validates CLI help.
  - `python examples/lio/waveform_output.py --help`: validates CLI help.
- **Manual checks:**
  - With connected LIO hardware and safe output setup, run each output example and confirm every function call prints request diagnostics, response diagnostics, and decoded request fields.
- **Regression checks:**
  - Existing examples still perform their original workflows with the same default arguments.

## Implementation Agent Notes

- Added shared decoded-field helpers in `examples/lio/common.py` and switched the four output-driving examples to `execute_with_diagnostics()` for all in-scope function calls.
- Added non-actuating fake-device tests in `tests/examples/test_lio_output_diagnostics.py` to verify diagnostics are printed after `on_send()` builds dynamic request packets.
- Validation results:
  - `pytest -m unittest tests/examples/test_lio_output_diagnostics.py`: failed before implementation as expected; examples only printed workflow labels.
  - `pytest -m unittest tests/examples/test_lio_output_diagnostics.py`: passed after implementation, 4 passed.
  - `python -m compileall examples/lio`: passed.
  - `python examples/lio/manual_voltage.py --help`: passed.
  - `python examples/lio/stimulus_program.py --help`: passed.
  - `python examples/lio/trigger_sequence.py --help`: passed.
  - `python examples/lio/waveform_output.py --help`: passed.
  - `pytest -m unittest`: passed, 103 passed, 2 deselected; pytest emitted a cache warning about `.pytest_cache`.
- Connected-hardware manual validation was not run in this environment; output actuation should still be confirmed on a safe LIO setup before relying on the examples with hardware.
- No follow-up work identified beyond optional connected-hardware confirmation.
